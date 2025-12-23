import requests
import re
import csv
import os
import threading
from urllib.parse import urljoin
from termcolor import colored
from tqdm import tqdm
from bs4 import BeautifulSoup
from utils.variants import generate_variants
import time
import argparse

WAYBACK_API = "http://archive.org/wayback/available?url="

results = []
lock = threading.Lock()


def fetch_robots_txt(base_url):
    if not base_url.startswith("http"):
        base_url = "http://" + base_url
    robots_url = urljoin(base_url, "/robots.txt")
    try:
        response = requests.get(robots_url, timeout=5)
        if response.status_code == 200:
            return response.text
        else:
            print(colored("[!] Failed to retrieve robots.txt", "red"))
            return None
    except Exception as e:
        print(e)
        print(colored(f"[!] Error fetching robots.txt: {e}", "red"))
        return None


def parse_robots(content):
    disallow = re.findall(r"(?i)Disallow:\s*(\/\S*)", content)
    allow = re.findall(r"(?i)Allow:\s*(\/\S*)", content)
    return sorted(set(disallow)), sorted(set(allow))


def check_directory_listing(response_text):
    return "Index of" in response_text


def check_wayback(path_url):
    try:
        res = requests.get(WAYBACK_API + path_url, timeout=5).json()
        return res.get("archived_snapshots", {}).get("closest", {}).get("url")
    except:
        return None


def brute_force_paths(base_url, disallowed_paths, wordlist):
    brute_paths = []
    try:
        with open(wordlist, "r") as f:
            words = [line.strip() for line in f if line.strip()]
        for d in disallowed_paths:
            for w in words:
                base_path = d.rstrip("/") + "/" + w
                variants = generate_variants(base_path)
                for v in variants:
                    brute_paths.append(urljoin(base_url, v))
    except FileNotFoundError:
        print(colored("[!] Wordlist not found.", "red"))
    return brute_paths


def scan_path(base_url, path):
    full_url = urljoin(base_url, path)
    try:
        r = requests.get(full_url, timeout=5)
        status = r.status_code
        listing = check_directory_listing(r.text)
        wayback = check_wayback(full_url)

        with lock:
            results.append({
                "Path": path,
                "Status": status,
                "Directory Listing": "Yes" if listing else "No",
                "Wayback": wayback or "Not Found"
            })

        if status == 200:
            print(colored(f"[200 OK] => {path}", "green"))
        elif status == 403:
            print(colored(f"[403 Forbidden] => {path}", "red"))
        elif status == 401:
            print(colored(f"[401 Unauthorized] => {path}", "blue"))
        elif status == 404:
            print(colored(f"[404 Not Found] => {path}", "yellow"))
        else:
            print(colored(f"[{status}] => {path}", "white"))

    except Exception as e:
        print(colored(f"[ERROR] Could not access {full_url}", "red"))


def export_to_csv(output_path="output/scan_results.csv"):
    os.makedirs("output", exist_ok=True)
    with open(output_path, "w", newline='') as csvfile:
        fieldnames = ["Path", "Status", "Directory Listing", "Wayback"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    print(colored(f"\n[+] Exported results to {output_path}", "cyan"))


def start_scan(target):
    print(colored(f"\n[+] Target: {target}", "cyan"))
    robots_txt = fetch_robots_txt(target)
    if not robots_txt:
        return

    disallowed, allowed = parse_robots(robots_txt)

    print(colored(f"\n[*] Disallowed paths: {len(disallowed)}", "yellow"))
    print(colored(f"[*] Allowed paths: {len(allowed)}\n", "yellow"))

    # Detect conflicts
    conflicts = [a for a in allowed if any(a.startswith(d) for d in disallowed)]
    if conflicts:
        print(colored("[!] Conflicts found between Allow and Disallow:", "magenta"))
        for c in conflicts:
            print(colored(f"    -> {c}", "magenta"))

    all_paths = sorted(set(disallowed + allowed))

    print(colored(f"\n[*] Starting multithreaded path scanning...\n", "cyan"))

    threads = []
    for path in all_paths:
        t = threading.Thread(target=scan_path, args=(target, path))
        t.start()
        threads.append(t)

    # Optional brute-force
    brute_paths = brute_force_paths(target, disallowed, "wordlists/common.txt")
    for bpath in brute_paths:
        rel_path = "/" + "/".join(bpath.split("/")[3:])
        t = threading.Thread(target=scan_path, args=(target, rel_path))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    export_to_csv()


def scan_and_save_urls(domain, wordlist_path, output_csv, allowed_status_codes, use_https=True, retries=3,
                       retry_delay=2):
    scheme = "https" if use_https else "http"
    results = []

    with open(wordlist_path, 'r') as file:
        paths = [line.strip() for line in file if line.strip()]

    for path in paths:
        url = f"{scheme}://{domain}/{path}"
        attempt = 0
        while attempt <= retries:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code in allowed_status_codes:
                    print(f"[+] Found {response.status_code}: {url}")
                    results.append((url, response.status_code))
                else:
                    print(f"[-] Ignored {response.status_code}: {url}")
                break  # Exit retry loop on success or known response
            except requests.RequestException as e:
                attempt += 1
                print(f"[!] Request failed for {url} (attempt {attempt}/{retries}): {e}")
                if attempt > retries:
                    print(f"[!] Giving up on {url}")
                else:
                    time.sleep(retry_delay)

    # Write results to CSV
    with open(output_csv, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["URL", "Status Code"])
        writer.writerows(results)

    print(f"\n[+] Scan complete. Results saved to {output_csv}")


def main():
    parser = argparse.ArgumentParser(description="robotXplorer - Status code filtering scan")
    parser.add_argument("domain", help="Domain to scan (e.g. example.com)")
    parser.add_argument("-w", "--wordlist", default="wordlists/common.txt", help="Path to wordlist file")
    parser.add_argument("-o", "--output", default="output/filtered_scan_results.csv", help="Output CSV file path")
    parser.add_argument("-s", "--status-codes", default="200,301,302,403",
                        help="Comma-separated allowed HTTP status codes (default: 200,301,302,403)")
    parser.add_argument("--http", action="store_true", help="Use HTTP instead of HTTPS")
    parser.add_argument("-r", "--retries", type=int, default=3,
                        help="Number of retries for failed requests (default: 3)")
    parser.add_argument("--retry-delay", type=int, default=2, help="Delay (seconds) between retries (default: 2)")

    args = parser.parse_args()

    allowed_codes = set()
    for code in args.status_codes.split(","):
        try:
            allowed_codes.add(int(code.strip()))
        except ValueError:
            print(f"[!] Invalid status code ignored: {code}")

    scan_and_save_urls(
        domain=args.domain,
        wordlist_path=args.wordlist,
        output_csv=args.output,
        allowed_status_codes=allowed_codes,
        use_https=not args.http,
        retries=args.retries,
        retry_delay=args.retry_delay
    )


if __name__ == "__main__":
    main()

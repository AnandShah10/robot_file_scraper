# 🤖 robotXplorer

**robotXplorer** is a dual-purpose CLI and web-based tool for security researchers, bug bounty hunters, and developers. It automates analyzing a site's `robots.txt`, brute-forces hidden paths, and allows exporting results to CSV.

---

## 🚀 Features

- Fetch and parse `robots.txt` from target domains  
- Generate path variants for brute forcing  
- Brute-force disallowed and sensitive paths  
- Flask web interface with result downloads  
- Export scan results to CSV  

---

## 📦 Installation

### Install from source (for CLI use)

```bash
git clone https://github.com/yourusername/robotxplorer.git
cd robotxplorer
pip install .
````

Run the CLI tool:

```bash
robotxplorer example.com
```

---

## 🖥️ CLI Usage

Run:

```bash
robotxplorer example.com
```

This will:

* Parse the domain's `robots.txt`
* Brute-force hidden paths using `wordlists/common.txt`
* Save results to `output/scan_results.csv`

---

## 🌐 Web Interface

Start the Flask web server:

```bash
python webapp.py
```

Open your browser and visit:

```
http://localhost:5000
```

* Enter the target domain
* Click **Scan**
* Download the CSV report

---

## 📂 Project Structure

```
robotxplorer/
├── robotxplorer/                 # Main package
│   ├── robotXplorer.py           # CLI logic
│   └── utils/
│       └── variants.py           # Path variants generator
├── webapp.py                    # Flask web app
├── templates/
│   └── index.html               # Web UI form
├── wordlists/
│   └── common.txt               # Wordlist for brute forcing
├── output/
│   └── scan_results.csv         # Scan output CSV
├── setup.py
├── requirements.txt
└── README.md
```

---

## 🛠 Requirements

* Python 3.8+
* Flask
* requests
* beautifulsoup4
* termcolor
* tqdm

---

## ⚠️ Disclaimer

This tool is intended for **educational and authorized security testing only**. Unauthorized scanning of systems you do not own or have permission to test is illegal.

---

## 🔗 License

MIT License

---

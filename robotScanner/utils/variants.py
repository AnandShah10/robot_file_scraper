# utils/variants.py

def generate_variants(base_path):
    """
    Generate common path variants for brute forcing.
    """
    extensions = ["", "/", ".php", ".html", ".json", ".js", ".txt", ".bak", ".zip", ".old", ".backup"]
    subpaths = ["", "/login", "/config", "/dashboard", "/panel", "/setup"]

    variants = []
    for ext in extensions:
        for sub in subpaths:
            variant = f"{base_path}{ext}{sub}".replace("//", "/")
            if not variant.startswith("/"):
                variant = "/" + variant
            variants.append(variant)
    return variants

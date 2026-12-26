import json, os, sys
from bs4 import BeautifulSoup

root = r"C:\Users\qures\Downloads\omni-tools-live-repo"
tools = [
    "qr-code-generator", "image-compressor", "css-glassmorphism-generator",
    "compound-interest-calculator", "json-formatter", "svg-blob-generator",
    "color-palette-generator", "password-generator", "base64-encoder-decoder",
    "meta-tag-generator", "inflation-calculator", "jwt-decoder",
    "markdown-editor", "regex-tester", "sql-formatter",
    "css-box-shadow", "word-counter", "lorem-ipsum",
    "uuid-generator", "url-encoder", "image-resizer",
    "pdf-merge", "unit-converter", "diff-checker",
    "unix-timestamp-converter", "hash-generator", "json-to-csv",
]

failures = []

for slug in tools:
    fp = os.path.join(root, slug, "index.html")
    s = open(fp, encoding="utf-8").read()
    soup = BeautifulSoup(s, "html.parser")
    visible_text = soup.get_text(" ", strip=True)

    for sc in soup.find_all("script", attrs={"type": "application/ld+json"}):
        try:
            data = json.loads(sc.string or "")
        except Exception:
            continue
        objs = data.get("@graph", [data]) if isinstance(data, dict) else (data if isinstance(data, list) else [])
        for obj in objs:
            if not isinstance(obj, dict):
                continue
            if obj.get("@type") in ("HowTo", "HowToStep"):
                failures.append(f"{slug}: HowTo/HowToStep JSON-LD still present")
            if obj.get("@type") == "FAQPage":
                for q in obj.get("mainEntity", []):
                    qname = q.get("name", "")
                    if qname and qname not in visible_text:
                        failures.append(f"{slug}: FAQ question not visible: {qname}")

for rel, phrase in [
    ("about/index.html", "engineering team"),
    ("index.html", "completely offline"),
    ("contact/index.html", "completely offline"),
    ("about/index.html", "completely offline"),
    ("blog/json-formatting-guide/index.html", "completely offline"),
    ("compound-interest-calculator/index.html", "semi-annual"),
    ("diff-checker/index.html", "in-depth guide"),
]:
    fp = os.path.join(root, rel)
    if os.path.exists(fp):
        s = open(fp, encoding="utf-8").read().lower()
        if phrase in s:
            failures.append(f"{rel}: forbidden phrase '{phrase}' still present")

print(f"Content check complete. Failures: {len(failures)}")
for f in failures:
    print("FAIL:", f)
sys.exit(1 if failures else 0)

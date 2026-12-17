"""Save a text: python3 fetch.py <id> <url>

PDFs go through pdftotext, other pages are stripped of markup. Every attempt is logged in search/fetch_log.csv
(id, url, date, method, http code, words, characters). Pages that refuse curl are saved by hand from a Keenable
fetch or from headless Chrome and logged with that method.
"""
import csv, html, os, re, subprocess, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
LOG = os.path.join(HERE, "search", "fetch_log.csv")
UA = "Mozilla/5.0 (Macintosh) research-fetch"


def html_to_text(h):
    h = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)<(br|/p|/li|/h\d|/blockquote|/div|/tr|/td)[^>]*>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"[ \t\r\f\v\xa0]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def log(row):
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["id", "url", "date", "method", "code", "words", "chars"])
        w.writerow(row)


def fetch(cid, url, method=None):
    os.makedirs(RAW, exist_ok=True)
    out = os.path.join(RAW, cid)
    if method == "chrome":
        chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        r = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--virtual-time-budget=25000", "--dump-dom", url],
                           capture_output=True, text=True, timeout=180)
        open(out, "w").write(r.stdout)
        code = "200" if len(r.stdout) > 2000 else "-"
    else:
        method = "curl"
        r = subprocess.run(["curl", "-sSL", "--compressed", "--max-time", "90", "-A", UA, "-o", out, "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        code = r.stdout.strip()
    txt = ""
    if code == "200" and os.path.exists(out) and os.path.getsize(out):
        if open(out, "rb").read(5) == b"%PDF-":
            method += "+pdftotext"
            subprocess.run(["pdftotext", "-layout", out, out + ".txt"], capture_output=True)
            txt = open(out + ".txt", encoding="utf-8", errors="replace").read()
        else:
            txt = html_to_text(open(out, encoding="utf-8", errors="replace").read())
    n = len(txt.split())
    if n:
        open(os.path.join(HERE, "texts", cid + ".txt"), "w").write(url + "\n\n" + txt + "\n")
    log([cid, url, date.today().isoformat(), method, code, n, len(txt)])
    print(cid, method, code, n)
    return n


if __name__ == "__main__":
    fetch(*sys.argv[1:4])

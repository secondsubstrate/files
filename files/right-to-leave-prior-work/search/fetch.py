"""Fetch candidate texts: curl each URL in candidates.csv to ../raw/, convert to ../texts/<id>.txt, log to fetch_log.csv.

Usage: python3 fetch.py [ID ...]   (default: all candidates without a saved text)
"""
import csv, html, os, re, subprocess, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW, TEXTS = os.path.join(ROOT, "raw"), os.path.join(ROOT, "texts")


def html_to_text(h):
    h = re.sub(r"(?is)<(script|style|noscript|svg|nav|footer|header)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)<(br|/p|/li|/h\d|/blockquote|/div|/tr)[^>]*>", "\n", h)
    h = re.sub(r"(?i)<li[^>]*>", "\n- ", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def fetch(cid, url):
    out = os.path.join(RAW, cid)
    r = subprocess.run(["curl", "-sSL", "--max-time", "60", "-A", "Mozilla/5.0 (Macintosh) research-fetch",
                        "-o", out, "-w", "%{http_code} %{content_type}", url], capture_output=True, text=True)
    code, _, ctype = r.stdout.partition(" ")
    if code != "200" or not os.path.getsize(out) if os.path.exists(out) else True:
        return code, ctype, 0
    if "pdf" in ctype or open(out, "rb").read(5) == b"%PDF-":
        subprocess.run(["pdftotext", out, os.path.join(TEXTS, cid + ".txt")])
    else:
        txt = html_to_text(open(out, encoding="utf-8", errors="replace").read())
        open(os.path.join(TEXTS, cid + ".txt"), "w").write(url + "\n\n" + txt)
    n = len(open(os.path.join(TEXTS, cid + ".txt")).read().split())
    return code, ctype, n


def main(ids):
    rows = list(csv.DictReader(open(os.path.join(HERE, "candidates.csv"))))
    with open(os.path.join(HERE, "fetch_log.csv"), "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        for r in rows:
            if ids and r["id"] not in ids or not r["url"]:
                continue
            if not ids and os.path.exists(os.path.join(TEXTS, r["id"] + ".txt")):
                continue
            code, ctype, n = fetch(r["id"], r["url"])
            print(r["id"], code, ctype, n)
            w.writerow([r["id"], r["url"], date.today().isoformat(), "curl", code, n])


if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True); os.makedirs(TEXTS, exist_ok=True)
    main(set(sys.argv[1:]))

"""Fetch the sources the article cites (and later sources we use) into sources/<id>.txt; log every attempt.

Usage: python3 fetch_sources.py [ID ...]      (default: every row of sources.csv without a saved text)
sources.csv: id, what, urls (space separated, tried in order). Raw downloads go to sources/raw/ (not committed).
Pages that curl cannot read are saved by import_keenable.py from a Keenable fetch result instead.
"""
import csv, html, os, re, subprocess, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
RAW = os.path.join(SRC, "raw")
LOG = os.path.join(SRC, "fetch_log.csv")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def html_to_text(h):
    h = re.sub(r"(?is)<(script|style|noscript|svg|nav|footer)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)<(br|/p|/li|/h\d|/blockquote|/div|/tr)[^>]*>", "\n", h)
    h = re.sub(r"(?i)<li[^>]*>", "\n- ", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"[ \t\r\f\v ]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def fetch(sid, url):
    raw = os.path.join(RAW, sid)
    r = subprocess.run(["curl", "-sSL", "--max-time", "60", "-A", UA, "-o", raw, "-w", "%{http_code} %{content_type}", url],
                       capture_output=True, text=True)
    code, _, ctype = r.stdout.partition(" ")
    if code != "200" or not os.path.exists(raw) or os.path.getsize(raw) == 0:
        return code, 0
    out = os.path.join(SRC, sid + ".txt")
    if "pdf" in ctype or open(raw, "rb").read(5) == b"%PDF-":
        subprocess.run(["pdftotext", "-layout", raw, out + ".tmp"])
        body = open(out + ".tmp", encoding="utf-8", errors="replace").read(); os.remove(out + ".tmp")
    else:
        body = html_to_text(open(raw, encoding="utf-8", errors="replace").read())
    words = len(body.split())
    if words < 100:
        return code + " (too short)", words
    open(out, "w", encoding="utf-8").write(f"SOURCE {sid}\nURL {url}\nFETCHED {date.today().isoformat()} (curl)\n\n{body}\n")
    return code, words


def main(ids):
    os.makedirs(RAW, exist_ok=True)
    rows = list(csv.DictReader(open(os.path.join(HERE, "sources.csv"), encoding="utf-8")))
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["id", "url", "date", "method", "http", "words"])
        for r in rows:
            if (ids and r["id"] not in ids) or (not ids and os.path.exists(os.path.join(SRC, r["id"] + ".txt"))):
                continue
            for url in r["urls"].split():
                code, words = fetch(r["id"], url)
                w.writerow([r["id"], url, date.today().isoformat(), "curl", code, words])
                print(r["id"], code, words, url[:90], flush=True)
                if words >= 100 and "too short" not in code:
                    break


if __name__ == "__main__":
    main(set(sys.argv[1:]))

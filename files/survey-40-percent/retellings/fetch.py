"""Fetch candidate texts (PROTOCOL.md section 3) and save plain text to texts/<id>.txt.

Usage: python3 fetch.py [ID ...]   (default: every row of candidates.csv without a saved text)
Tries the live page, then the Internet Archive. Records what was used in fetch_log.csv.
Saved texts are the evidence for quotes; once saved they are not re-fetched.
"""
import csv
import html
import os
import re
import subprocess
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTS = os.path.join(HERE, "texts")
LOG = os.path.join(HERE, "fetch_log.csv")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"


def curl(url):
    r = subprocess.run(["curl", "-sL", "--max-time", "40", "-A", UA, "-w", "\n%{http_code}", url],
                       capture_output=True)
    body, _, code = r.stdout.rpartition(b"\n")
    return int(code or 0), body


def to_text(raw):
    t = raw.decode("utf-8", "replace")
    t = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</h\d>|</li>|</div>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\r\f\v ]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n\n", t)
    return t.strip()


def usable(code, text):
    return code == 200 and len(text) > 1500 and "Just a moment" not in text[:500]


def fetch(cid, url):
    code, body = curl(url)
    text = to_text(body)
    if usable(code, text):
        return url, "live", text
    arch = f"https://web.archive.org/web/2026id_/{url}"
    code2, body2 = curl(arch)
    text2 = to_text(body2)
    if usable(code2, text2):
        return arch, "archive", text2
    return url, f"failed live={code} archive={code2}", ""


def main(ids):
    os.makedirs(TEXTS, exist_ok=True)
    rows = list(csv.DictReader(open(os.path.join(HERE, "candidates.csv"))))
    log_exists = os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if not log_exists:
            w.writerow(["id", "fetched_on", "method", "used_url", "chars"])
        for r in rows:
            path = os.path.join(TEXTS, r["id"] + ".txt")
            if (ids and r["id"] not in ids) or (not ids and os.path.exists(path)):
                continue
            used, method, text = fetch(r["id"], r["url"])
            if text:
                with open(path, "w", encoding="utf-8") as g:
                    g.write(text + "\n")
            w.writerow([r["id"], date.today().isoformat(), method, used, len(text)])
            print(r["id"], method, len(text))


if __name__ == "__main__":
    main(set(sys.argv[1:]))

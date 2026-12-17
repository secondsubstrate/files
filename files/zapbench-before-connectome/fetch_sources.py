#!/usr/bin/env python3
"""Fetch the primary sources of the Q-031 census and save their text.

Reads sources.csv (id, url, note). PDFs are converted with `pdftotext -layout`; other files are saved as
received. The text goes to sources/<id>.txt (kept in our private repository, not published: other people's
texts), the original download to data/sources/ (not committed). Each fetch appends a row to
sources/fetch_log.csv. arXiv metadata (first version date, authors) is read from the arXiv API into
raw/arxiv_meta.json.

Usage: python3 fetch_sources.py [id ...]   (no ids: everything not yet in sources/)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
import subprocess
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"
RAWDL = HERE / "data" / "sources"
LOG = SRC / "fetch_log.csv"
UA = {"User-Agent": "Mozilla/5.0 (research census; python-urllib)"}


def http_get(url: str) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.read()


def to_text(raw: bytes, dest_raw: Path) -> tuple[str, str]:
    """Return (text, method)."""
    dest_raw.write_bytes(raw)
    if raw[:5] == b"%PDF-":
        out = subprocess.run(["pdftotext", "-layout", str(dest_raw), "-"], capture_output=True, check=True)
        return out.stdout.decode("utf-8", "replace"), "curl+pdftotext -layout"
    return raw.decode("utf-8", "replace"), "curl"


def arxiv_meta(ids: list[str]) -> dict:
    url = "https://export.arxiv.org/api/query?max_results=100&id_list=" + ",".join(ids)
    _, raw = http_get(url)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out = {}
    for e in ET.fromstring(raw).findall("a:entry", ns):
        full = e.find("a:id", ns).text.rsplit("/", 1)[-1]
        out[re.sub(r"v\d+$", "", full)] = {
            "latest_version": full,
            "published": e.find("a:published", ns).text,
            "updated": e.find("a:updated", ns).text,
            "title": " ".join(e.find("a:title", ns).text.split()),
            "authors": [a.find("a:name", ns).text for a in e.findall("a:author", ns)],
        }
    return out


def main() -> int:
    SRC.mkdir(exist_ok=True)
    RAWDL.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader((HERE / "sources.csv").open()))
    want = set(sys.argv[1:])
    new_log = not LOG.exists()
    with LOG.open("a", newline="") as f:
        w = csv.writer(f)
        if new_log:
            w.writerow(["id", "url", "date", "method", "http", "words"])
        for r in rows:
            dest = SRC / f"{r['id']}.txt"
            if (want and r["id"] not in want) or (not want and dest.exists()):
                continue
            try:
                status, raw = http_get(r["url"])
            except Exception as e:  # noqa: BLE001
                print(r["id"], "FAILED", e)
                w.writerow([r["id"], r["url"], dt.date.today().isoformat(), "curl", "error", 0])
                continue
            text, method = to_text(raw, RAWDL / r["id"])
            dest.write_text(text)
            w.writerow([r["id"], r["url"], dt.date.today().isoformat(), method, status, len(text.split())])
            print(r["id"], status, len(text.split()), "words")
            time.sleep(1)
    ids = sorted({m.group(1) for r in rows if (m := re.search(r"arxiv\.org/(?:pdf|abs)/(\d{4}\.\d{5})", r["url"]))})
    if ids:
        (HERE / "raw").mkdir(exist_ok=True)
        for attempt in range(5):
            try:
                meta = arxiv_meta(ids)
                break
            except Exception as e:  # noqa: BLE001 - the arXiv API rate-limits; wait and retry
                print("arXiv API:", e)
                time.sleep(20 * (attempt + 1))
        else:
            return 1
        (HERE / "raw" / "arxiv_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

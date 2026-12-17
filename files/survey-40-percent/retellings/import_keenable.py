"""Save page texts returned by the Keenable fetch tool (JSON: {"results": [{url, title, content, ...}]})
as texts/<id>.txt, matching candidates.csv by URL. Used for pages that block curl and the Internet Archive.

Usage: python3 import_keenable.py <keenable_result.json> [--force]
"""
import csv
import json
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))


# Keenable sometimes reports the final URL after a redirect; map it to the candidate.
ALIASES = {
    "cryonicssociety.org/futurenews": "C33",
    "mdpi.com/2673-6756/5/2/16": "C38",
    "mdpi.com/1422-0067/27/13/6090": "C40",
    "psyarxiv.org/preprint/keq7w/v1": "C01",
    "arxiv.org/pdf/2510.15745": "C19",
    "arxiv.org/pdf/2507.17274": "C36",
    "mdpi.com/2673-6756/5/2/16/pdf?version=1744887187": "C38",
    "web.archive.org/web/20260813053519/https://cryonicssociety.org/futurenews": "C33",
}


def norm(u):
    u = u.split("://", 1)[-1].rstrip("/")
    return u[4:] if u.startswith("www.") else u


def main(path, force=False):
    by_url = {norm(r["url"]): r["id"] for r in csv.DictReader(open(os.path.join(HERE, "candidates.csv")))}
    by_url.update(ALIASES)
    data = json.load(open(path))
    with open(os.path.join(HERE, "fetch_log.csv"), "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        for res in data["results"]:
            cid = by_url.get(norm(res.get("url", "")))
            content = res.get("content") or ""
            if res.get("truncated") or content.rstrip().endswith(("...", "…")):
                print(cid, "CUT SHORT by the reader's character limit: not saved; fetch again with a larger max_chars")
                continue
            if not cid:
                print("no candidate for", res.get("url"))
                continue
            out = os.path.join(HERE, "texts", cid + ".txt")
            if len(content) < 800:
                print(cid, "too short", len(content), res.get("error"))
                continue
            if os.path.exists(out) and not force:
                print(cid, "exists, skipped")
                continue
            with open(out, "w", encoding="utf-8") as g:
                g.write(f"{res.get('title', '')}\n\n{content}\n")
            w.writerow([cid, date.today().isoformat(), "keenable", res["url"], len(content)])
            print(cid, "saved", len(content))


if __name__ == "__main__":
    main(sys.argv[1], "--force" in sys.argv)

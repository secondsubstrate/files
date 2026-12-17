"""Save page texts returned by the Keenable fetch tool (JSON {"results": [{url, title, content}]}) as ../texts/<id>.txt.

Usage: python3 import_keenable.py <keenable_result.json> URL=ID [URL=ID ...]
Pages shorter than 800 characters are skipped (abstract pages, errors). Each save is logged in fetch_log.csv.
"""
import csv, json, os, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTS = os.path.join(os.path.dirname(HERE), "texts")


def main(path, pairs):
    ids = dict(p.rsplit("=", 1) for p in pairs)
    data = json.load(open(path))
    with open(os.path.join(HERE, "fetch_log.csv"), "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        for r in data["results"]:
            cid = ids.get(r.get("url", ""))
            content = r.get("content") or ""
            if r.get("truncated") or content.rstrip().endswith(("...", "…")):
                print("CUT SHORT by the reader's character limit, not saved:", r.get("url"))
                continue
            if not cid:
                continue
            if len(content) < 800:
                print(cid, "too short", len(content), (r.get("error") or {}).get("status"))
                continue
            open(os.path.join(TEXTS, cid + ".txt"), "w").write(r["url"] + "\n" + (r.get("title") or "") + "\n\n" + content)
            w.writerow([cid, r["url"], date.today().isoformat(), "keenable", 200, len(content.split())])
            print(cid, "saved", len(content.split()), "words")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])

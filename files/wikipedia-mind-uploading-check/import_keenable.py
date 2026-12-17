"""Save page texts returned by the Keenable fetch tool (JSON with results: [{url, title, content}]) as sources/<id>.txt.

Usage: python3 import_keenable.py <keenable_result.json> URL=ID [URL=ID ...]
Pages shorter than 150 words are skipped (error pages, bare abstracts are judged by hand). Each save is logged.
"""
import csv, json, os, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")


def main(path, pairs):
    ids = dict(p.rsplit("=", 1) for p in pairs)
    data = json.load(open(path, encoding="utf-8"))
    results = data.get("results") or data.get("pages") or [data]   # a single-page fetch returns one object
    with open(os.path.join(SRC, "fetch_log.csv"), "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        for r in results:
            url = r.get("url", "")
            sid = ids.get(url)
            content = r.get("content") or ""
            if r.get("truncated") or content.rstrip().endswith(("...", "…")):
                print("CUT SHORT by the reader's character limit, not saved:", r.get("url"))
                continue
            words = len(content.split())
            if not sid:
                print("no id for", url, words); continue
            if words < 150:
                print(sid, "too short", words, str(r.get("error"))[:120])
                w.writerow([sid, url, date.today().isoformat(), "keenable", "too short", words]); continue
            open(os.path.join(SRC, sid + ".txt"), "w", encoding="utf-8").write(
                f"SOURCE {sid}\nURL {url}\nFETCHED {date.today().isoformat()} (Keenable)\nTITLE {r.get('title') or ''}\n\n{content}\n")
            w.writerow([sid, url, date.today().isoformat(), "keenable", 200, words])
            print(sid, "saved", words, "words")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])

"""Parse the coders' raw answers (coding/out/<coder>_b*.txt, JSON arrays) into coding/codes_<coder>.csv,
with a column saying whether each quote is found verbatim in the saved text."""
import csv, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import quotes

CODES = {"same", "narrower_or_broader", "contradicts", "silent"}
QUESTIONS = ["Q1", "Q2", "Q3", "Q4", "Q5"]                   # the five principles (codebook.md)
FIELDS = ["work_id", "q", "code", "quote", "location", "note", "quote_found"]


def load(coder):
    rows = []
    for f in sorted(glob.glob(os.path.join(HERE, "out", f"{coder}_b*.txt"))):
        raw = open(f).read()
        m = re.search(r"\[.*\]", raw, re.S)
        rows += json.loads(m.group(0))
    out = []
    for r in rows:
        assert r["code"] in CODES, r
        q = (r.get("quote") or "").strip()
        out.append({**{k: (r.get(k) or "").strip() for k in FIELDS[:-1]},
                    "quote_found": "" if r["code"] == "silent" and not q else ("yes" if quotes.found(r["work_id"], q) else "no")})
    out.sort(key=lambda r: (r["work_id"], r["q"]))
    return out


if __name__ == "__main__":
    coders = sys.argv[1:] or ["coder_a", "coder_b"]
    with open(os.path.join(HERE, "works.csv"), newline="", encoding="utf-8") as f:
        works = [r["work_id"] for r in csv.DictReader(f)]
    expected = {(w, q) for w in works for q in QUESTIONS}     # every work against every principle, once
    parsed = {}
    for coder in coders:
        # The raw answers are in the project's working copy only. Without these checks an empty or partial table
        # would replace the published codes (found by the reader-path reproduction, Q-067).
        if not glob.glob(os.path.join(HERE, "out", f"{coder}_b*.txt")):
            raise SystemExit(f"no raw answers in coding/out/ for {coder}: nothing written; the published codes_{coder[-1]}.csv "
                             "is the starting point (coding/agreement.py, coding/build_final.py)")
        parsed[coder] = load(coder)
        cells = [(r["work_id"], r["q"]) for r in parsed[coder]]
        if len(cells) != len(expected) or set(cells) != expected:
            raise SystemExit(f"{coder}: the raw answers in coding/out/ do not hold each of the {len(expected)} cells exactly once "
                             f"({len(cells)} rows, {len(expected - set(cells))} cells missing): nothing written")
    for coder, rows in parsed.items():
        with open(os.path.join(HERE, f"codes_{coder[-1]}.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n"); w.writeheader(); w.writerows(rows)
        print(coder, len(rows), "cells; quotes not found:", [(r["work_id"], r["q"]) for r in rows if r["quote_found"] == "no"])

"""Agreement between the two independent coders and the final codes (PROTOCOL.md section 6).

Inputs: codes_a.csv, codes_b.csv (each: id + 0/1 per code + note), reconciliation.csv
(id, code, final, reason) for every cell where the coders disagree.
Outputs: final_codes.csv, agreement.json. Usage: python3 agreement.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CODES = ["exact", "share_not_median", "human_not_animal", "revival_not_emulation",
         "principle_or_conditions_lost", "mean_not_median", "wrong_question"]


def load(name):
    """Round 1 file plus the round 2 file (texts added after the independent review), if present."""
    out = {}
    for fn in (name, name.replace(".csv", "_round2.csv")):
        path = os.path.join(HERE, fn)
        if os.path.exists(path):
            with open(path, newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    out[r["id"].strip()] = r
    return out


def load_overrides():
    """Cells changed by the author after the independent review although both coders agreed."""
    path = os.path.join(HERE, "overrides.csv")
    if not os.path.exists(path):
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {(r["id"], r["code"]): (int(r["final"]), r["reason"]) for r in csv.DictReader(f)}


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def main():
    f, g = load("codes_a.csv"), load("codes_b.csv")
    if set(f) != set(g):
        raise SystemExit(f"coders coded different ids: {sorted(set(f) ^ set(g))}")
    ids = sorted(f)
    rec = {}
    if os.path.exists(os.path.join(HERE, "reconciliation.csv")):
        with open(os.path.join(HERE, "reconciliation.csv"), newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                rec[(r["id"], r["code"])] = (int(r["final"]), r["reason"])
    stats, final, missing = {}, [], []
    for c in CODES:
        a = [int(f[i][c]) for i in ids]
        b = [int(g[i][c]) for i in ids]
        stats[c] = {"agree": sum(x == y for x, y in zip(a, b)), "n": len(ids),
                    "percent_agreement": round(100 * sum(x == y for x, y in zip(a, b)) / len(ids), 1),
                    "kappa": kappa(a, b), "coder_a_count": sum(a), "coder_b_count": sum(b)}
    decided, overridden = 0, 0
    ov = load_overrides()
    for i in ids:
        row = {"id": i}
        for c in CODES:
            x, y = int(f[i][c]), int(g[i][c])
            if (i, c) in ov:
                row[c] = ov[(i, c)][0]
                overridden += 1
            elif x == y:
                row[c] = x
            elif (i, c) in rec:
                row[c] = rec[(i, c)][0]
                decided += 1
            else:
                missing.append((i, c))
                row[c] = ""
        final.append(row)
    if missing:
        raise SystemExit(f"disagreements without a reconciliation line: {missing}")
    for row in final:
        others = sum(row[c] for c in CODES if c != "exact")
        if row["exact"] == 1 and others:
            raise SystemExit(f"{row['id']}: exact together with other codes")
        if row["exact"] == 0 and not others:
            raise SystemExit(f"{row['id']}: no code at all")
    with open(os.path.join(HERE, "final_codes.csv"), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=["id"] + CODES, lineterminator="\n")
        w.writeheader()
        w.writerows(final)
    cells = len(ids) * len(CODES)
    summary = {"rows": len(ids), "cells": cells,
               "cells_agreed": sum(s["agree"] for s in stats.values()),
               "cells_decided_by_author": decided, "cells_overridden_after_review": overridden,
               "per_code": stats,
               "coder_counts": {"coder_a": {c: sum(int(f[i][c]) for i in ids) for c in CODES},
                                "coder_b": {c: sum(int(g[i][c]) for i in ids) for c in CODES}},
               "final_counts": {c: sum(r[c] for r in final) for c in CODES}}
    with open(os.path.join(HERE, "agreement.json"), "w", encoding="utf-8") as h:
        json.dump(summary, h, indent=2, sort_keys=True)
        h.write("\n")
    print(json.dumps(summary["final_counts"]), "decided:", decided, "of", cells)


if __name__ == "__main__":
    main()

"""Q-083b, post-hoc descriptive numbers (not in the protocol; written after the results were seen, see PROTOCOL.md,
"Changes after the commit"). No verdict depends on them. Reads results/overlap_by_type.csv, writes
results/posthoc.json."""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ids  # noqa: E402

spearman = ids._load("q083_distance", ids.Q083 / "distance.py").spearman


def main():
    with open(HERE / "results" / "overlap_by_type.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    dl = [float(r["direct_links"]) for r in rows]
    p1 = [float(r["P1"]) for r in rows]
    top = sorted(rows, key=lambda r: -float(r["O_frac_5"]))[:11]
    sign = lambda v: "+" if v > 0 else ("-" if v < 0 else "0")
    out = {
        "note": "post hoc, descriptive; P1 of Q-032 is signed (inhibitory direct connections negative)",
        "spearman_direct_links_absP1": spearman(dl, [abs(x) for x in p1]),
        "spearman_direct_links_P1_signed": spearman(dl, p1),
        "top11_by_O_frac_5": [{"type": r["type"], "label": int(r["label"]), "O_frac_5": round(float(r["O_frac_5"]), 4),
                               "direct_links": int(float(r["direct_links"])), "P1_sign": sign(float(r["P1"]))}
                              for r in top],
    }
    out["top11_positives"] = sum(t["label"] for t in out["top11_by_O_frac_5"])
    out["top11_negatives_with_negative_P1"] = sum(1 for t in out["top11_by_O_frac_5"]
                                                  if t["label"] == 0 and t["P1_sign"] == "-")
    (HERE / "results" / "posthoc.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

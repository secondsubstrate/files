"""Q-076: compare our rerun of the authors' distance scripts with their committed CSVs and the targets.

Usage: python3 compare.py  (run from this folder). Prints the comparison and exits 1 if a target is
outside the 5% relative tolerance fixed in TARGET.md."""
import csv, sys
from pathlib import Path

HERE = Path(__file__).parent
TOL = 0.05
MEASURES = ["weight_dissim_tuned", "jaccard_tuned", "share_dist"]


def read(name):
    with open(HERE / name, newline="") as f:
        return list(csv.DictReader(f))


def main_measure(rows):
    """Detector distances, smallest between-fly distance, ratios, male CNS vs hemibrain."""
    d = {r["comparison"]: float(r["map_distance"]) for r in rows}
    det = [d["FlyWire unfiltered vs Buhmann"], d["FlyWire Princeton vs Buhmann"]]
    flies = [float(r["map_distance"]) for r in rows if r["source"] == "between flies"]
    m = min(flies)
    return dict(det=det, min_fly=m, ratios=[x / m for x in det], mcns_hemibrain=d["male CNS vs hemibrain"])


def other_measures(rows):
    """Detector distance / smallest between-fly distance, per measure; returns (min, max, all)."""
    out = {}
    for k in MEASURES:
        det = [float(r[k]) for r in rows if r["source"] == "synapse detector"]
        m = min(float(r[k]) for r in rows if r["source"] == "between flies")
        out[k] = [x / m for x in det]
    allr = [x for v in out.values() for x in v]
    return min(allr), max(allr), out


def within(ours, target, tol=TOL):
    return abs(ours - target) <= tol * abs(target)


def check():
    mm = main_measure(read("ours_difference_decomposition.csv"))
    lo, hi, per = other_measures(read("ours_alt_metrics.csv"))
    targets = [("detector distance (unfiltered vs Buhmann)", mm["det"][0], 0.084),
               ("detector distance (Princeton vs Buhmann)", mm["det"][1], 0.090),
               ("smallest between-fly distance", mm["min_fly"], 0.108),
               ("ratio low, main measure", mm["ratios"][0], 0.78),
               ("ratio high, main measure", mm["ratios"][1], 0.83),
               ("male CNS vs hemibrain", mm["mcns_hemibrain"], 0.117),
               ("ratio low, three other measures", lo, 0.56),
               ("ratio high, three other measures", hi, 1.15)]
    ok = True
    for name, o, t in targets:
        good = within(o, t)
        ok &= good
        print(f"{name:45s} ours {o:.4f}  target {t:.3f}  rel.diff {(o - t) / t:+.2%}  {'ok' if good else 'OUTSIDE'}")
    for k, v in per.items():
        print(f"  {k}: " + ", ".join(f"{x:.1%}" for x in v))
    # authors' committed CSVs, same columns
    a, o = read("authors_alt_metrics.csv"), read("ours_alt_metrics.csv")
    dmax = max(abs(float(x[k]) - float(y[k])) for x, y in zip(a, o) for k in MEASURES)
    print(f"max abs difference vs authors' alt_metrics_robustness.csv: {dmax:.2e}")
    a = {r["comparison"]: float(r["map_distance"]) for r in read("authors_difference_decomposition.csv")}
    o = {r["comparison"]: float(r["map_distance"]) for r in read("ours_difference_decomposition.csv")}
    print("main measure: all 12 rows equal to the authors' 3-decimal values:", all(round(o[k], 3) == a[k] for k in a))
    return ok


if __name__ == "__main__":
    sys.exit(0 if check() else 1)

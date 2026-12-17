"""Compare our results with the independent implementation under the preregistered tolerances.

python3 compare_impl.py DIR    DIR holds the other implementation's out/ (scores_by_type.csv, metrics.json,
                               bootstrap.json, verdict.json). Writes results/implementation_agreement.txt.
"""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"


def load_scores(path):
    with open(path, newline="") as f:
        return {int(r["table_order"]): r for r in csv.DictReader(f)}


def compare(other):
    lines, ok = [], True

    def check(name, good, detail):
        nonlocal ok
        ok &= good
        lines.append(f"{'OK  ' if good else 'FAIL'} {name}: {detail}")

    ours = load_scores(RES / "scores_by_type.csv")
    theirs = load_scores(other / "scores_by_type.csv")
    check("types", set(ours) == set(theirs), f"{len(ours)} vs {len(theirs)}")
    common = sorted(set(ours) & set(theirs))
    check("labels", all(int(ours[k]["label"]) == int(theirs[k]["label"]) for k in common), "identical required")
    for col in ("P1", "P2"):
        diff = [k for k in common if float(ours[k][col]) != float(theirs[k][col])]
        check(col, not diff, "identical after rounding required" + (f"; differ at {diff[:5]}" if diff else ""))
    scale = max(abs(float(ours[k]["P3"])) for k in common)
    d3 = max(abs(float(ours[k]["P3"]) - float(theirs[k]["P3"])) for k in common)
    check("P3", d3 <= 1e-6 * scale, f"max |diff| {d3:.3e} vs tolerance {1e-6 * scale:.3e}")
    dm = max(abs(float(ours[k]["model"]) - float(theirs[k]["model"])) for k in common)
    check("model score", dm <= 1e-12, f"max |diff| {dm:.3e}")

    om = {}
    with open(RES / "metrics.csv", newline="") as f:
        for r in csv.DictReader(f):
            om[r["predictor"]] = r
    tm = json.loads((other / "metrics.json").read_text())
    for pred in ("model", "P1", "P2", "P3"):
        for met in ("AP", "AUROC", "precision_top11"):
            d = abs(float(om[pred][met]) - float(tm[pred][met]))
            check(f"{met} {pred}", d <= 1e-6, f"ours {float(om[pred][met]):.6f}, theirs {float(tm[pred][met]):.6f}")

    ob = {}
    with open(RES / "bootstrap.csv", newline="") as f:
        for r in csv.DictReader(f):
            ob[r["comparison"].split(" - ")[1]] = r
    tb = json.loads((other / "bootstrap.json").read_text())
    for pred in ("P2", "P1", "P3"):
        for key in ("dAP_lo", "dAP_hi", "dAUROC_lo", "dAUROC_hi"):
            d = abs(float(ob[pred][key]) - float(tb[pred][key]))
            check(f"{key} model-{pred}", d <= 0.01, f"ours {float(ob[pred][key]):+.4f}, theirs {float(tb[pred][key]):+.4f}")

    summary = (RES / "summary.txt").read_text()
    ours_v = {k: summary.split(f"{label}: ")[1].splitlines()[0] for k, label in
              (("AP", "verdict AP"), ("AUROC", "verdict AUROC"), ("overall", "overall verdict (model vs P2)"))}
    tv = json.loads((other / "verdict.json").read_text())
    for k in ("AP", "AUROC", "overall"):
        theirs_v = next(v for kk, v in tv.items() if kk.lower().startswith(k.lower()))
        check(f"verdict {k}", ours_v[k].split(" (")[0] == str(theirs_v).split(" (")[0],
              f"ours '{ours_v[k]}', theirs '{theirs_v}'")
    lines.append(f"ALL TOLERANCES MET: {ok}")
    return ok, lines


def main(argv):
    other = Path(argv[1])
    ok, lines = compare(other)
    text = "\n".join(lines) + "\n"
    (RES / "implementation_agreement.txt").write_text(text)
    print(text, end="")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

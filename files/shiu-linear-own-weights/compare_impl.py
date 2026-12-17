"""Compare our results with the independent implementation under the preregistered tolerances.

python3 compare_impl.py DIR     DIR holds scores_by_type.csv, metrics.json, bootstrap.json, verdict.json, info.json
                                (format: independent_impl/TASK.md). Writes results/implementation_agreement.txt.
"""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
EXACT = ["label", "model", "A1", "A2", "P2"]
REL9 = ["L1", "L2", "L2_gain_quarter", "L2_gain_x4", "two_step_only"]
BOUNDARIES = (-0.10, 0.0, 0.10)


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def explained_by_boundary(a, b):
    """A verdict difference is acceptable only if corresponding bounds, at most 0.01 apart, fall on
    different sides of (or exactly on) the same decision boundary."""
    for k in ("lo", "hi"):
        x, y = a[k], b[k]
        if abs(x - y) <= 0.01 and any((x - c) * (y - c) <= 0 for c in BOUNDARIES):
            return True
    return False


def main(d):
    d = Path(d)
    out, ok = [], True

    def check(name, passed, detail=""):
        nonlocal ok
        ok &= bool(passed)
        out.append(f"{'PASS' if passed else 'FAIL'}  {name}  {detail}")

    ours, theirs = rows(RES / "scores_by_type.csv"), rows(d / "scores_by_type.csv")
    check("106 types in the same order", [r["type"].lower() for r in ours] == [r["type"].lower() for r in theirs])
    for c in EXACT:
        diff = max(abs(float(a[c]) - float(b[c])) for a, b in zip(ours, theirs))
        check(f"{c} identical", diff == 0, f"max |diff| = {diff:g}")
    for c in REL9 + ["L3"]:
        scale = max(abs(float(a[c])) for a in ours)
        diff = max(abs(float(a[c]) - float(b[c])) for a, b in zip(ours, theirs))
        tol = (1e-6 if c == "L3" else 1e-9) * scale
        check(f"{c} within tolerance", diff <= tol, f"max |diff| = {diff:g}, tolerance {tol:g}")

    info = json.loads((d / "info.json").read_text())
    line = next(l for l in (RES / "summary.txt").read_text().splitlines() if l.startswith("linear:"))
    ours_rho = eval(line[len("linear: "):], {"__builtins__": {}})["spectral_radius_U"]  # our own file
    rel = abs(info["spectral_radius_U"] - ours_rho) / ours_rho
    check("spectral radius of U within 1e-6 (relative)", rel <= 1e-6, f"relative diff = {rel:g}")

    om = {r["predictor"]: r for r in rows(RES / "metrics.csv")}
    tm = json.loads((d / "metrics.json").read_text())
    diff = max(abs(float(om[k][m]) - tm[k][m]) for k in tm for m in ("AP", "AUROC", "precision_top11"))
    check("AP, AUROC, precision among top 11 within 1e-6", diff <= 1e-6 and set(tm) <= set(om), f"max |diff| = {diff:g}")

    ob = {r["comparison"]: r for r in rows(RES / "bootstrap.csv")}
    tb = json.loads((d / "bootstrap.json").read_text())
    keys = ("dAP_lo", "dAP_hi", "dAUROC_lo", "dAUROC_hi")
    diff = max(abs(float(ob[c][k]) - tb[c][k]) for c in ob for k in keys)
    check("interval bounds of all seven comparisons within 0.01", diff <= 0.01 and set(tb) == set(ob), f"max |diff| = {diff:g}")

    summary = (RES / "summary.txt").read_text().splitlines()
    ov = {"AP": next(l for l in summary if l.startswith("verdict AP: ")).split(": ", 1)[1],
          "AUROC": next(l for l in summary if l.startswith("verdict AUROC: ")).split(": ", 1)[1],
          "overall": next(l for l in summary if l.startswith("overall verdict")).split(": ", 1)[1]}
    tv = json.loads((d / "verdict.json").read_text())
    base = lambda v: v.split(" (")[0].strip().lower()
    for m, pre in (("AP", "dAP"), ("AUROC", "dAUROC")):
        same = base(ov[m]) == base(tv[m])
        if not same:
            a = {"lo": float(ob["model - L2"][pre + "_lo"]), "hi": float(ob["model - L2"][pre + "_hi"])}
            b = {"lo": tb["model - L2"][pre + "_lo"], "hi": tb["model - L2"][pre + "_hi"]}
            edge = explained_by_boundary(a, b)
            check(f"verdict {m}", edge, f"ours '{ov[m]}', theirs '{tv[m]}'"
                  + ("; explained by a bound at a decision boundary: report both, overall 'not distinguishable on this sample'" if edge else ""))
        else:
            check(f"verdict {m} identical", True, ov[m])
    check("overall verdict identical", base(ov["overall"]) == base(tv["overall"]), f"ours '{ov['overall']}', theirs '{tv['overall']}'")

    out.append("")
    out.append("ALL PREREGISTERED TOLERANCES MET" if ok else "DISAGREEMENT: no verdict is published until the cause is found")
    text = "\n".join(out) + "\n"
    (RES / "implementation_agreement.txt").write_text(text)
    print(text, end="")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

"""Ideas-run probe for Q-088 (2026-12-09, run 11). Standard library only; reads committed results of Q-080, Q-083b, Q-083c.

Per noise draw of Q-080 (MN9 spikes per screened type), AP and AUROC against the 106 labels of Q-032 (as committed in
Q-083b), next to the fixed scores of the geometric baselines of Q-083b/Q-083c. Point values only: no bootstrap, no
verdict rule. The model score here is Q-080's MN9 spike count, not the `model` column Q-083 used (Q-032's score);
the task's gate is to reproduce Q-083's model AP/AUROC from the same definition before any per-draw row.
"""
import csv
from pathlib import Path

R = Path(__file__).resolve().parent.parent


def ap(scores, labels):
    pairs = sorted(zip(scores, labels), key=lambda x: -x[0])
    tp = s = 0
    for i, (_, l) in enumerate(pairs, 1):
        if l:
            tp += 1
            s += tp / i
    return s / sum(labels)


def auroc(scores, labels):
    pos = [s for s, l in zip(scores, labels) if l]
    neg = [s for s, l in zip(scores, labels) if not l]
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


lab = {r["type"]: int(r["label"]) for r in csv.DictReader(open(R / "q-083b-shiu-screen-overlap/results/overlap_by_type.csv"))}
rows = list(csv.DictReader(open(R / "q-080-shiu-weight-noise/results/by_type.csv")))
L = [lab[r["type"]] for r in rows]
base = {r["predictor"]: (float(r["AP"]), float(r["AUROC"])) for r in csv.DictReader(open(R / "q-083b-shiu-screen-overlap/results/metrics.csv")) if r["set"] == "106 types (primary)"}
base.update({r["predictor"]: (float(r["AP"]), float(r["AUROC"])) for r in csv.DictReader(open(R / "q-083c-shiu-screen-signed-overlap/results/metrics.csv")) if r["set"] == "106 types (primary)"})
print(f"types {len(rows)}, positives {sum(L)}")
for k in ("model", "P2", "O_frac_5", "O_gauss_5", "S_frac_5"):
    print(f"Q-083 fixed {k}: AP {base[k][0]:.3f} AUROC {base[k][1]:.3f}")
ref = [float(r["reference_spikes"]) for r in rows]
print(f"Q-080 reference run (spikes): AP {ap(ref, L):.3f} AUROC {auroc(ref, L):.3f}")
arms = {}
for c in [c for c in rows[0] if c.startswith("spikes_")]:
    s = [float(r[c]) for r in rows]
    a, u = ap(s, L), auroc(s, L)
    arms.setdefault(c[7], []).append((c[7:], a, u))
    print(f"{c[7:]}: AP {a:.3f} AUROC {u:.3f}")
for arm, xs in arms.items():
    n = len(xs)
    below = {k: sum(u < base[k][1] for _, _, u in xs) for k in ("O_frac_5", "O_gauss_5", "S_frac_5")}
    ap_below_s = sum(a < base["S_frac_5"][0] for _, a, _ in xs)
    print(f"arm {arm} ({n} draws): AUROC below O_frac_5 {below['O_frac_5']}, below O_gauss_5 {below['O_gauss_5']}, "
          f"below S_frac_5 {below['S_frac_5']}; AP below S_frac_5 {ap_below_s}")

"""Power of the Q-032 design on synthetic scores (no real predictor values are used).

Synthetic screen: 14 positives, 92 negatives (the published screen's counts).
Model score A: latent x_A ~ N(mu_A * y, 1), reported as max(x_A - c_A, 0), so most types tie at 0.
c_A and mu_A are set from the published confusion matrix (10 of 14 positives and 1 of 92
negatives above 0 Hz): c_A = z(1 - 1/92), mu_A = c_A + z(10/14).
Predictor score B: latent x_B ~ N(mu_B * y, 1), correlated with x_A within class (r), continuous.

For each (r, mu_B): N_SIM screens are drawn; on each, the paired stratified bootstrap (N_BOOT_SIM
replicates) gives 95% intervals for dAP and dAUROC (A - B). Reported: the mean true difference,
the share of screens whose interval excludes 0 (detection), and the share whose interval lies
inside (-delta, +delta) (equivalence). Output: results/power.csv and a summary on stdout.
"""

import csv
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm, rankdata

import metrics

N_POS, N_NEG = 14, 92
C_A = norm.ppf(1 - 1 / 92)
MU_A = C_A + norm.ppf(10 / 14)
N_SIM = 400
N_BOOT_SIM = 1000
SEED = 20261206
RS = (0.3, 0.6)
MU_BS = (1.0, 1.5, 2.0, 2.5, 2.84, 3.2, 3.6, 4.2, 5.0)

HERE = Path(__file__).resolve().parent


def fast_ap(s, y):
    """Same definition as metrics.average_precision (ties = one threshold), vectorised."""
    order = np.argsort(-s, kind="stable")
    ss, yy = s[order], y[order]
    tp = np.cumsum(yy)
    ends = np.flatnonzero(np.r_[ss[1:] != ss[:-1], True])
    prec = tp[ends] / (ends + 1)
    rec = tp[ends] / tp[-1]
    return float(np.sum(np.diff(np.r_[0.0, rec]) * prec))


def fast_auroc(s, y):
    r = rankdata(s)
    n1 = y.sum()
    n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def draw(rng, r, mu_b):
    y = np.r_[np.ones(N_POS, int), np.zeros(N_NEG, int)]
    z1 = rng.standard_normal(len(y))
    z2 = r * z1 + np.sqrt(1 - r * r) * rng.standard_normal(len(y))
    a = np.maximum(z1 + MU_A * y - C_A, 0.0)
    b = z2 + mu_b * y
    return a, b, y


def boot_ci(a, b, y, rng):
    pos, neg = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    d_ap = np.empty(N_BOOT_SIM)
    d_auc = np.empty(N_BOOT_SIM)
    for k in range(N_BOOT_SIM):
        idx = np.r_[pos[rng.integers(0, N_POS, N_POS)], neg[rng.integers(0, N_NEG, N_NEG)]]
        yy = y[idx]
        d_ap[k] = fast_ap(a[idx], yy) - fast_ap(b[idx], yy)
        d_auc[k] = fast_auroc(a[idx], yy) - fast_auroc(b[idx], yy)
    return metrics.interval(d_ap), metrics.interval(d_auc)


def run(n_sim=N_SIM):
    rng = np.random.default_rng(SEED)
    rows = []
    for r in RS:
        for mu_b in MU_BS:
            true_ap, true_auc, det_ap, det_auc, eq_ap, eq_auc, w_ap, w_auc = ([] for _ in range(8))
            for _ in range(n_sim):
                a, b, y = draw(rng, r, mu_b)
                true_ap.append(fast_ap(a, y) - fast_ap(b, y))
                true_auc.append(fast_auroc(a, y) - fast_auroc(b, y))
                (l1, h1), (l2, h2) = boot_ci(a, b, y, rng)
                det_ap.append(l1 > 0 or h1 < 0)
                det_auc.append(l2 > 0 or h2 < 0)
                eq_ap.append(-metrics.DELTA < l1 and h1 < metrics.DELTA)
                eq_auc.append(-metrics.DELTA < l2 and h2 < metrics.DELTA)
                w_ap.append(h1 - l1)
                w_auc.append(h2 - l2)
            rows.append({
                "r": r, "mu_b": mu_b,
                "mean_dAP": round(float(np.mean(true_ap)), 4),
                "mean_dAUROC": round(float(np.mean(true_auc)), 4),
                "detect_AP": round(float(np.mean(det_ap)), 3),
                "detect_AUROC": round(float(np.mean(det_auc)), 3),
                "equiv_AP": round(float(np.mean(eq_ap)), 3),
                "equiv_AUROC": round(float(np.mean(eq_auc)), 3),
                "median_ci_width_AP": round(float(np.median(w_ap)), 3),
                "median_ci_width_AUROC": round(float(np.median(w_auc)), 3),
            })
            print(rows[-1], flush=True)
    return rows


def main(argv):
    n_sim = int(argv[1]) if len(argv) > 1 else N_SIM
    rows = run(n_sim)
    out = HERE / "results" / "power.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("model: c_A = %.4f, mu_A = %.4f" % (C_A, MU_A))
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv)

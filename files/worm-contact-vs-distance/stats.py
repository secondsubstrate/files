"""Pure functions for Q-037 (no I/O): restricted cubic spline, partial rank correlation, cluster bootstrap, verdict."""
import numpy as np
from scipy.stats import rankdata

N_BOOT = 2000
SEED = 20261207
KNOTS5 = [5, 27.5, 50, 72.5, 95]  # percentiles, PROTOCOL.md section 3
KNOTS3 = [10, 50, 90]  # within distance subsets, section 4 (S4)
BIN_EDGES = [0.0, 10.0, 15.0, 25.0, 40.0, np.inf]  # Q-030 intervals, for the descriptive table
BIN_LABELS = ["0-10", "10-15", "15-25", "25-40", ">=40"]
RAVI = 0.04


def rcs_basis(x, knots):
    """Harrell's restricted cubic spline: columns [x, nonlinear_1..k-2] (no intercept)."""
    x = np.asarray(x, float)
    t = np.asarray(knots, float)
    k = len(t)
    scale = (t[-1] - t[0]) ** 2

    def p3(u):
        return np.clip(u, 0, None) ** 3

    cols = [x]
    for j in range(k - 2):
        cols.append((p3(x - t[j]) - p3(x - t[k - 2]) * (t[k - 1] - t[j]) / (t[k - 1] - t[k - 2])
                     + p3(x - t[k - 1]) * (t[k - 2] - t[j]) / (t[k - 1] - t[k - 2])) / scale)
    return np.column_stack(cols)


def knots_for(dist, percentiles):
    return np.percentile(np.asarray(dist, float), percentiles)


def residualize(y, X):
    """Residuals of OLS of y on X (X must include the intercept)."""
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return y - X @ beta


def pearson(x, y):
    x = np.asarray(x, float) - np.mean(x)
    y = np.asarray(y, float) - np.mean(y)
    den = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / den) if den > 0 else np.nan


def partial_corr(y, x, X):
    """Pearson correlation of residuals of y and x on design X (with intercept)."""
    return pearson(residualize(y, X), residualize(x, X))


def design(dist, knots, extra=()):
    """[1, rcs(dist), extra columns...]."""
    cols = [np.ones(len(dist)), rcs_basis(dist, knots)] + [np.asarray(e, float)[:, None] for e in extra]
    return np.column_stack(cols)


def partial_rank(response, predictor, dist, cluster, knots, extra=(), rank_predictor=True,
                 n_boot=N_BOOT, seed=SEED):
    """Partial Spearman correlation of `response` and `predictor` given a distance spline (+ extra columns),
    with a 95% cluster bootstrap over `cluster` (stimulated neuron index of each pair).

    All inputs are 1-D arrays over the analysis pairs. Ranks are computed once on the full set; the
    regressions are refit inside each resample (PROTOCOL.md section 3). `extra` columns are used as given
    (pass ranks for continuous covariates). Returns dict(rho, lo, hi, n_pairs, n_clusters)."""
    y = rankdata(response)
    x = rankdata(predictor) if rank_predictor else np.asarray(predictor, float)
    X = design(dist, knots, extra)
    rho = partial_corr(y, x, X)
    cl = np.asarray(cluster)
    groups = [np.where(cl == c)[0] for c in np.unique(cl)]
    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot)
    for b in range(n_boot):
        pick = rng.integers(0, len(groups), len(groups))
        idx = np.concatenate([groups[p] for p in pick])
        boots[b] = partial_corr(y[idx], x[idx], X[idx])
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return {"rho": rho, "lo": float(lo), "hi": float(hi), "n_pairs": int(len(y)), "n_clusters": len(groups)}


def verdict(l4, adult):
    """Pre-registered verdict (PROTOCOL.md section 3). Arguments: dicts with lo, hi."""
    a, b = l4, adult
    if (a["hi"] - a["lo"]) / 2 > 0.1 and (b["hi"] - b["lo"]) / 2 > 0.1:
        return "kill-b: interval wider than +/-0.1 in both animals"
    if a["lo"] > 0 and b["lo"] > 0:
        return "replicated"
    if a["lo"] <= 0 <= a["hi"] and b["lo"] <= 0 <= b["hi"]:
        if a["hi"] < RAVI and b["hi"] < RAVI:
            return "not replicated (effect as large as 0.04 excluded)"
        return "not replicated"
    if a["hi"] < 0 and b["hi"] < 0:
        return "opposite sign"
    return "mixed"


def consistent_with_ravi(res):
    return bool(res["lo"] <= RAVI <= res["hi"])


def weighted_reading(l4, adult):
    """Reading of S8 fixed in advance (PROTOCOL.md addendum of 2026-12-08). Arguments: dicts with lo, hi."""
    both = (l4, adult)
    if all(r["lo"] > 0 for r in both):
        return "contact adds beyond weighted synapses"
    if all(r["lo"] <= 0 <= r["hi"] for r in both):
        if all(r["hi"] < RAVI for r in both):
            return "unchanged (0.04 above both upper bounds)"
        return "0.04 not excluded"
    return "mixed"


def count_reading(l4, adult):
    """Reading of S9 fixed in advance (PROTOCOL.md addendum 2 of 2026-12-08). Arguments: dicts with lo, hi."""
    both = (l4, adult)
    if all(r["lo"] <= 0 <= r["hi"] for r in both):
        return "consistent with 'synapses add nothing once contact is known'"
    if all(r["lo"] > 0 for r in both):
        return "synapse counts add beyond contact"
    if all(r["hi"] < 0 for r in both):
        return "opposite sign"
    return "mixed"


def bin_index(dist):
    d = np.asarray(dist, float)
    return np.digitize(d, BIN_EDGES[1:-1], right=False)


ZERO_PAD = ("DA", "DB", "DD", "VA", "VB", "VC", "VD", "AS")


def to_brittin(name):
    """Model/atlas name -> Brittin name: zero-pad numbered motor neurons (VB1 -> VB01)."""
    for p in ZERO_PAD:
        rest = name[len(p):]
        if name.startswith(p) and rest.isdigit() and len(rest) == 1:
            return p + "0" + rest
    return name

"""Pure functions for Q-077 (no I/O): path operator, class-level operator, AUC, stratified AUC,
distance zones and strata, cluster bootstrap, grouped cross-validated logistic models, verdict rule.

Written from the Methods of Sale & Richardson (bioRxiv 10.64898/2026.11.03.762695); none of the authors'
code is copied. PROTOCOL.md fixes every constant below.
"""
import numpy as np
from scipy.stats import norm, rankdata

ALPHA = 0.1
NEAR_MAX = 10.0   # µm, as in Q-030
FAR_MIN = 15.0
ZONES = ("near", "mid", "far")
N_STRATA = 20
N_BOOT = 2000
SEED = 20261208
N_FOLDS = 5


# ------------------------------------------------------------------ operators

def path_operator(A, alpha=ALPHA):
    """R = (I - alpha A / rho)^-1 - I, rho = spectral radius of A. Zeros if rho is 0."""
    A = np.asarray(A, float)
    rho = np.max(np.abs(np.linalg.eigvals(A)))
    if rho <= 0:
        return np.zeros_like(A)
    eye = np.eye(len(A))
    return np.linalg.inv(eye - alpha * A / rho) - eye


def quotient(A, labels):
    """Q[a, b] = mean over members of class a of their total weight onto class b. labels: 0..k-1 codes."""
    labels = np.asarray(labels)
    k = int(labels.max()) + 1
    H = np.zeros((len(labels), k))
    H[np.arange(len(labels)), labels] = 1.0
    return (H.T @ np.asarray(A, float) @ H) / H.sum(axis=0)[:, None]


def class_level_operator(A, labels, alpha=ALPHA):
    """Path operator built on the quotient (normalised by the quotient's own spectral radius) and read
    back at neuron resolution: every pair gets the value of its two classes."""
    labels = np.asarray(labels)
    RQ = path_operator(quotient(A, labels), alpha)
    return RQ[np.ix_(labels, labels)]


# ------------------------------------------------------------------------ AUC

def auc(y, score):
    """Probability that a positive outranks a negative, ties counted one half. NaN if one class is empty."""
    y = np.asarray(y, bool)
    n_pos = int(y.sum())
    n_neg = y.size - n_pos
    if n_pos == 0 or n_neg == 0:
        return np.nan
    ranks = rankdata(score)
    return float((ranks[y].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


def stratified_auc(y, score, strata):
    """AUC that compares each positive only with the negatives of its own stratum: concordant
    (positive, negative) pairs summed over strata, divided by the number of such pairs.
    Strata with one class only contribute nothing. NaN if no stratum has both classes."""
    y = np.asarray(y, bool)
    score = np.asarray(score, float)
    strata = np.asarray(strata)
    order = np.argsort(strata, kind="stable")
    y, score, strata = y[order], score[order], strata[order]
    cuts = np.flatnonzero(np.diff(strata)) + 1
    conc = 0.0
    total = 0
    for a, b in zip(np.r_[0, cuts], np.r_[cuts, y.size]):
        yy = y[a:b]
        n_pos = int(yy.sum())
        n_neg = (b - a) - n_pos
        if n_pos == 0 or n_neg == 0:
            continue
        ranks = rankdata(score[a:b])
        conc += ranks[yy].sum() - n_pos * (n_pos + 1) / 2
        total += n_pos * n_neg
    return float(conc / total) if total else np.nan


# ----------------------------------------------------------- distance helpers

def pair_distance(pos, s, r):
    pos = np.asarray(pos, float)
    return np.linalg.norm(pos[s] - pos[r], axis=1)


def zone_index(d, near_max=NEAR_MAX, far_min=FAR_MIN):
    """0 = near (< near_max), 1 = mid, 2 = far (>= far_min); -1 for NaN."""
    d = np.asarray(d, float)
    z = np.where(d < near_max, 0, np.where(d < far_min, 1, 2))
    return np.where(np.isfinite(d), z, -1)


def distance_strata(d, n_strata=N_STRATA, near_max=NEAR_MAX, far_min=FAR_MIN):
    """Stratum code per pair: equal-count quantile bins of distance, additionally cut at the zone
    boundaries, so that no stratum straddles a zone. -1 for NaN."""
    d = np.asarray(d, float)
    ok = np.isfinite(d)
    edges = np.quantile(d[ok], np.linspace(0, 1, n_strata + 1)[1:-1])
    q = np.searchsorted(edges, d, side="right")
    code = q * 3 + zone_index(d, near_max, far_min)
    return np.where(ok, code, -1)


def normal_scores(x):
    """Normal scores of the ranks (ties share their mean rank)."""
    x = np.asarray(x, float)
    return norm.ppf((rankdata(x) - 0.5) / x.size)


# ------------------------------------------------------------------ bootstrap

def cluster_resamples(clusters, n_boot=N_BOOT, seed=SEED):
    """Yield index arrays: clusters drawn with replacement, all members of each drawn cluster included."""
    clusters = np.asarray(clusters)
    uniq = np.unique(clusters)
    members = [np.flatnonzero(clusters == c) for c in uniq]
    rng = np.random.default_rng(seed)
    for _ in range(n_boot):
        pick = rng.integers(0, len(uniq), len(uniq))
        yield np.concatenate([members[k] for k in pick])


def bootstrap_table(stat_fn, clusters, n_boot=N_BOOT, seed=SEED):
    """stat_fn(index array or None) -> dict of floats. Returns {key: (estimate, lo, hi)} with 95%
    percentile intervals over cluster resamples; NaN draws are ignored (and counted by the caller if needed)."""
    est = stat_fn(None)
    draws = {k: [] for k in est}
    for idx in cluster_resamples(clusters, n_boot, seed):
        out = stat_fn(idx)
        for k in est:
            draws[k].append(out[k])
    table = {}
    for k, v in est.items():
        arr = np.asarray(draws[k], float)
        arr = arr[np.isfinite(arr)]
        lo, hi = (np.percentile(arr, [2.5, 97.5]) if arr.size else (np.nan, np.nan))
        table[k] = (float(v), float(lo), float(hi))
    return table


# ------------------------------------------------------- cross-validated model

def group_folds(groups, n_folds=N_FOLDS, seed=SEED):
    """Fold number per row: the distinct groups are shuffled once and dealt into n_folds folds."""
    groups = np.asarray(groups)
    uniq = np.unique(groups)
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(uniq))
    fold_of = {uniq[g]: k % n_folds for k, g in enumerate(perm)}
    return np.array([fold_of[g] for g in groups])


def oof_logistic(y, spline_cols, linear_cols, folds):
    """Out-of-fold predicted log-odds of a logistic regression.

    spline_cols: list of 1-D arrays entered as cubic B-splines (6 knots at training-fold quantiles,
    linear extrapolation); linear_cols: list of 1-D arrays entered linearly. All columns are standardised
    on the training fold; the fit is effectively unpenalised (C = 1e6)."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import SplineTransformer, StandardScaler

    y = np.asarray(y, int)
    out = np.full(y.size, np.nan)
    for k in np.unique(folds):
        tr, te = folds != k, folds == k
        parts_tr, parts_te = [], []
        for col in spline_cols:
            col = np.asarray(col, float).reshape(-1, 1)
            sp = SplineTransformer(n_knots=6, degree=3, knots="quantile", extrapolation="linear",
                                   include_bias=False).fit(col[tr])
            parts_tr.append(sp.transform(col[tr]))
            parts_te.append(sp.transform(col[te]))
        for col in linear_cols:
            col = np.asarray(col, float).reshape(-1, 1)
            parts_tr.append(col[tr])
            parts_te.append(col[te])
        Xtr, Xte = np.hstack(parts_tr), np.hstack(parts_te)
        sc = StandardScaler().fit(Xtr)
        model = LogisticRegression(C=1e6, max_iter=20000).fit(sc.transform(Xtr), y[tr])
        out[te] = model.decision_function(sc.transform(Xte))
    return out


# -------------------------------------------------------------------- verdict

def excludes_zero_above(ci):
    return ci[1] > 0


def verdict(d1, inc, s_near, s_far, s_near_minus_far):
    """PROTOCOL.md section 5. Each argument is (estimate, lo, hi):
    d1 = AUC(path) - AUC(-distance); inc = out-of-fold AUC gain from adding the path operator to the
    distance model; s_near, s_far = distance-stratified AUC of the path operator minus 0.5 in the near
    and far zones; s_near_minus_far = their difference. First rule that holds."""
    if not excludes_zero_above(d1) and not excludes_zero_above(inc):
        return "distance does no worse than the path operator"
    if excludes_zero_above(s_near) and not excludes_zero_above(s_far) and excludes_zero_above(s_near_minus_far):
        return "the path operator adds only for nearby pairs"
    if excludes_zero_above(s_far):
        return "the path operator adds for distant pairs too"
    return "not distinguishable on these data"

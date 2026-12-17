"""Pure functions for Q-084 (no I/O): reproduction statistics, stratified AUC, partial rank correlation given
a distance spline, verdict. PROTOCOL.md sections 3-5."""
import numpy as np
from scipy.stats import norm, rankdata

N_BOOT = 2000
SEED = 20261208
N_STRATA = 20
KNOTS5 = [5, 27.5, 50, 72.5, 95]  # percentiles of distance for the restricted cubic spline (as in Q-037)


# ---------------------------------------------------------------- reproduction (Mann-Whitney, as in Fig. 5A)

def hodges_lehmann(x, y):
    """Hodges-Lehmann shift: median of all differences x_i - y_j. (The authors' printed point estimate turned out to be
    the difference of the two group medians; PROTOCOL.md, changes after the run under change 1.)"""
    x = np.asarray(x, float)
    y = np.sort(np.asarray(y, float))
    # exact median by counting: find the k-th smallest difference with a binary search on the value
    n = len(x) * len(y)
    lo, hi = x.min() - y.max(), x.max() - y.min()

    def count_le(t):  # number of differences x_i - y_j <= t, i.e. y_j >= x_i - t
        return int((len(y) - np.searchsorted(y, x - t, side="left")).sum())

    def kth(k):  # k-th smallest difference, 1-based
        a, b = lo, hi
        for _ in range(200):
            m = (a + b) / 2
            if count_le(m) >= k:
                b = m
            else:
                a = m
            if b - a < 1e-13:
                break
        return b

    if n % 2:
        return kth(n // 2 + 1)
    return (kth(n // 2) + kth(n // 2 + 1)) / 2


def mann_whitney(x, y):
    """U statistic of x (count of x > y, ties one half), and the two-sided normal-approximation p-value with
    tie correction and continuity correction 0.5."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    nx, ny = len(x), len(y)
    r = rankdata(np.concatenate([x, y]))
    u = r[:nx].sum() - nx * (nx + 1) / 2
    _, t = np.unique(np.concatenate([x, y]), return_counts=True)
    n = nx + ny
    sigma = np.sqrt(nx * ny / 12 * ((n + 1) - (t ** 3 - t).sum() / (n * (n - 1))))
    mu = u - nx * ny / 2
    z = (abs(mu) - 0.5) / sigma
    return {"U": float(u), "mu": float(mu), "sigma": float(sigma), "p": float(2 * norm.sf(z))}


# ---------------------------------------------------------------- AUC

def auc(pos, neg):
    """P(pos > neg) + 0.5 P(pos == neg)."""
    pos = np.asarray(pos, float)
    neg = np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    r = rankdata(np.concatenate([pos, neg]))
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def stratified_auc(value, is_pos, is_neg, stratum):
    """AUC with each positive row compared only with negative rows of its own stratum, pooled over strata:
    sum over strata of (concordant + ties/2) / sum over strata of n_pos * n_neg."""
    num = den = 0.0
    for s in np.unique(stratum):
        m = stratum == s
        p, q = value[m & is_pos], value[m & is_neg]
        if len(p) and len(q):
            num += auc(p, q) * len(p) * len(q)
            den += len(p) * len(q)
    return num / den if den else np.nan


def quantile_strata(d, n, cuts=()):
    """Stratum index per row: n equal-count quantile bands of d, additionally cut at `cuts`."""
    d = np.asarray(d, float)
    edges = np.unique(np.concatenate([np.quantile(d, np.linspace(0, 1, n + 1))[1:-1], cuts]))
    return np.searchsorted(edges, d, side="right"), edges


# ---------------------------------------------------------------- partial rank correlation given distance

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


def residualize(y, X):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return y - X @ beta


def pearson(x, y):
    x = np.asarray(x, float) - np.mean(x)
    y = np.asarray(y, float) - np.mean(y)
    den = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / den) if den > 0 else np.nan


def partial_rank_corr(value, indicator, d, knots):
    """Pearson correlation of the residuals of rank(value) and of the 0/1 indicator, each regressed on
    [1, rcs(d)]. With no spline (knots None) it is the plain rank (point-biserial) correlation."""
    y = rankdata(value)
    x = np.asarray(indicator, float)
    if knots is None:
        return pearson(y, x)
    X = np.column_stack([np.ones(len(d)), rcs_basis(d, knots)])
    return pearson(residualize(y, X), residualize(x, X))


# ---------------------------------------------------------------- summary of one comparison

def compare(value, is_pos, is_neg, stratum, d, knots):
    """Raw AUC, stratified AUC, their difference, retained share, and the raw and partial rank correlations,
    over rows where value is defined."""
    ok = ~np.isnan(value) & (is_pos | is_neg)
    v, p, n, s, dd = value[ok], is_pos[ok], is_neg[ok], stratum[ok], d[ok]
    a = auc(v[p], v[n])
    st = stratified_auc(v, p, n, s)
    return {"auc_raw": a, "auc_strat": st, "raw_minus_strat": a - st,
            "share_retained": (st - 0.5) / (a - 0.5) if a != 0.5 else np.nan,
            "rho_raw": partial_rank_corr(v, p, dd, None),
            "rho_partial": partial_rank_corr(v, p, dd, knots),
            "n_pos": int(p.sum()), "n_neg": int(n.sum())}


def percentile_ci(draws):
    lo, hi = np.nanpercentile(np.asarray(draws, float), [2.5, 97.5])
    return float(lo), float(hi)


# ---------------------------------------------------------------- verdict (PROTOCOL.md section 5)

def verdict(strat_lo, diff_lo, raw_lo):
    """strat_lo: lower bound of (stratified AUC - 0.5); diff_lo: lower bound of (raw AUC - stratified AUC);
    raw_lo: lower bound of (raw AUC - 0.5). 'Above zero' = lower bound > 0."""
    if strat_lo > 0 and diff_lo > 0:
        return "1a: the difference survives within distance strata, but distance accounts for part of it"
    if strat_lo > 0:
        return "1b: the difference survives within distance strata; distance does not account for it"
    if raw_lo > 0 and diff_lo > 0:
        return "2: distance accounts for the difference"
    return "3: not distinguishable on these data"

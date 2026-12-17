"""Pure functions for Q-030 (no I/O): correlations, cluster bootstrap, distances, wiring classes, bins."""
import numpy as np

BIN_EDGES = [0.0, 10.0, 15.0, 25.0, 40.0, np.inf]  # µm, PROTOCOL.md section 3
BIN_LABELS = ["0-10", "10-15", "15-25", "25-40", ">=40"]
NEAR_MAX = 10.0
FAR_MIN = 15.0
N_BOOT = 2000
SEED = 20261207


def pearson(x, y):
    """Pearson r over entries where both are finite; NaN if fewer than 3 or no variance."""
    x = np.asarray(x, float).ravel()
    y = np.asarray(y, float).ravel()
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        return np.nan
    x = x[ok] - x[ok].mean()
    y = y[ok] - y[ok].mean()
    den = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / den) if den > 0 else np.nan


def distance_matrix(positions):
    p = np.asarray(positions, float)
    return np.linalg.norm(p[:, None, :] - p[None, :, :], axis=2)


def wiring_classes(mask):
    """0 = direct (mask[i, j], j -> i), 1 = two-step only, 2 = no path within two steps. Diagonal = -1."""
    m = np.asarray(mask, bool).copy()
    np.fill_diagonal(m, False)
    two = (m.astype(int) @ m.astype(int)) > 0
    cls = np.full(m.shape, 2)
    cls[two] = 1
    cls[m] = 0
    np.fill_diagonal(cls, -1)
    return cls


def bin_index(dist):
    """Index into BIN_LABELS for each distance; -1 for NaN."""
    d = np.asarray(dist, float)
    idx = np.digitize(d, BIN_EDGES[1:-1], right=False)
    return np.where(np.isfinite(d), idx, -1)


def diff_stat(pred_a, pred_b, target):
    """r(a, target) - r(b, target) and both r, over the given pair entries (flattened arrays)."""
    ra = pearson(pred_a, target)
    rb = pearson(pred_b, target)
    return ra - rb, ra, rb


def cluster_bootstrap_diff(pred_a, pred_b, target, subset, n_boot=N_BOOT, seed=SEED):
    """Cluster bootstrap over stimulated neurons (columns) of r(a,t) - r(b,t) within `subset` (bool matrix).

    Returns (estimate, lo, hi, ra, rb, n_pairs, n_clusters)."""
    sub = subset & np.isfinite(target) & np.isfinite(pred_a) & np.isfinite(pred_b)
    cols = np.where(sub.any(axis=0))[0]
    est, ra, rb = diff_stat(pred_a[sub], pred_b[sub], target[sub])
    rng = np.random.default_rng(seed)
    # per-column sufficient statistics for fast resampling
    stats = []
    for c in cols:
        rows = sub[:, c]
        a, b, t = pred_a[rows, c], pred_b[rows, c], target[rows, c]
        stats.append([len(t), a.sum(), b.sum(), t.sum(), (a * a).sum(), (b * b).sum(), (t * t).sum(),
                      (a * t).sum(), (b * t).sum()])
    stats = np.array(stats)
    boots = np.empty(n_boot)
    for k in range(n_boot):
        pick = rng.integers(0, len(cols), len(cols))
        s = stats[pick].sum(axis=0)
        boots[k] = _r_from_sums(s[0], s[1], s[3], s[4], s[6], s[7]) - _r_from_sums(s[0], s[2], s[3], s[5], s[6], s[8])
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return est, float(lo), float(hi), ra, rb, int(sub.sum()), len(cols)


def cluster_bootstrap_r(pred, target, subset, n_boot=N_BOOT, seed=SEED):
    """Cluster bootstrap (stimulated neurons) of r(pred, target). Returns (r, lo, hi)."""
    sub = subset & np.isfinite(target) & np.isfinite(pred)
    cols = np.where(sub.any(axis=0))[0]
    est = pearson(pred[sub], target[sub])
    stats = np.array([[sub[:, c].sum(), pred[sub[:, c], c].sum(), target[sub[:, c], c].sum(),
                       (pred[sub[:, c], c] ** 2).sum(), (target[sub[:, c], c] ** 2).sum(),
                       (pred[sub[:, c], c] * target[sub[:, c], c]).sum()] for c in cols])
    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot)
    for k in range(n_boot):
        s = stats[rng.integers(0, len(cols), len(cols))].sum(axis=0)
        boots[k] = _r_from_sums(*s)
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return est, float(lo), float(hi)


def pair_bootstrap_diff(pred_a, pred_b, target, subset, n_boot=N_BOOT, seed=SEED):
    """Pair-level bootstrap (secondary check; too narrow when pairs share a neuron)."""
    sub = subset & np.isfinite(target) & np.isfinite(pred_a) & np.isfinite(pred_b)
    a, b, t = pred_a[sub], pred_b[sub], target[sub]
    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot)
    for k in range(n_boot):
        i = rng.integers(0, len(t), len(t))
        boots[k] = pearson(a[i], t[i]) - pearson(b[i], t[i])
    return tuple(float(v) for v in np.percentile(boots, [2.5, 97.5]))


def _r_from_sums(n, sx, sy, sxx, syy, sxy):
    cov = sxy - sx * sy / n
    vx = sxx - sx * sx / n
    vy = syy - sy * sy / n
    if vx <= 0 or vy <= 0:
        return np.nan
    return cov / np.sqrt(vx * vy)


def verdict(near, far):
    """Pre-registered verdict (PROTOCOL.md section 3). near/far = (est, lo, hi)."""
    _, n_lo, _ = near
    _, lo, hi = far
    if (hi - lo) / 2 > 0.1:
        return "kill-c: far interval wider than +/-0.1"
    if lo > 0:
        return "refuted (small far advantage, below +0.05)" if hi < 0.05 else "refuted"
    if n_lo > 0 and (lo <= 0 <= hi or hi < 0.05):
        return "supported"
    return "inconclusive"


def edge_swap_distance_preserving(mask, dist, n_attempts_per_edge=20, seed=1):
    """Degree- and distance-interval-preserving directed edge swaps (PROTOCOL.md section 4)."""
    m = np.asarray(mask, bool).copy()
    np.fill_diagonal(m, False)
    b = bin_index(dist)
    edges = list(zip(*np.where(m)))  # (i, j): j -> i
    rng = np.random.default_rng(seed)
    n = len(edges)
    for _ in range(n_attempts_per_edge * n):
        x, y = rng.integers(0, n, 2)
        if x == y:
            continue
        (i1, j1), (i2, j2) = edges[x], edges[y]
        # j1 -> i1 and j2 -> i2  become  j1 -> i2 and j2 -> i1
        if i2 == j1 or i1 == j2 or m[i2, j1] or m[i1, j2]:
            continue
        if sorted([b[i2, j1], b[i1, j2]]) != sorted([b[i1, j1], b[i2, j2]]):
            continue
        m[i1, j1] = m[i2, j2] = False
        m[i2, j1] = m[i1, j2] = True
        edges[x], edges[y] = (i2, j1), (i1, j2)
    return m

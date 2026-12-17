"""Pure functions for Q-075 (no I/O): matrices, kernel-derived correlations, weighted statistics,
node bootstrap, cross-validation over neurons, verdict. See PROTOCOL.md."""
import warnings

import numpy as np

N_BOOT = 10000
SEED = 20261208
N_FOLDS = 5
KNOTS4 = [5, 35, 65, 95]  # percentiles of distance, restricted cubic spline (PROTOCOL.md section 4)
EDGES = [10.0, 15.0]  # µm, Q-030 intervals: near < 10, middle [10, 15), far >= 15
LABELS = ["near", "middle", "far"]
Q_TH = 0.05
TOP_N = 6
TOL = 0.05  # reproduction tolerance (section 3)
MARGIN = 0.10  # verdict margin (section 5)
TIME = np.linspace(0, 60, 120)  # authors' time axis for kernels (s)


# ---------- spontaneous-activity correlation matrix ----------

def spont_matrix(recordings, ids, as_written=False):
    """recordings: list of (traces [T, n], labels [n]); ids: list of atlas neuron names.
    Returns S [N, N]: correlation of spontaneous activity averaged over the recordings in which both
    neurons are labelled (NaN where none). Duplicate labels in a recording: all column combinations are
    averaged, as the authors' loop does. `as_written=True` reproduces Funatlas.get_signal_correlations at
    pumpprobe 1dbc5e0, whose counter starts at one: sum / (n + 1)."""
    ix = {n: i for i, n in enumerate(ids)}
    N = len(ids)
    tot, cnt = np.zeros((N, N)), np.zeros((N, N))
    for traces, labels in recordings:
        r = np.corrcoef(np.asarray(traces, float).T)
        a = np.array([ix.get(l, -1) for l in labels])
        keep = np.where(a >= 0)[0]
        for i in keep:
            for j in keep:
                tot[a[i], a[j]] += r[i, j]
                cnt[a[i], a[j]] += 1
    S = np.full((N, N), np.nan)
    m = cnt > 0
    S[m] = tot[m] / (cnt[m] + (1 if as_written else 0))
    return S


# ---------- kernel-derived correlations (authors' method, PROTOCOL.md section 2) ----------

def eval_kernel(params, time=TIME):
    """params: flat array of (g, factor, power_t, branch) quadruples -> sum factor * t^power_t * exp(-g t)."""
    p = np.asarray(params, float).reshape(-1, 4)
    out = np.zeros_like(time)
    for g, factor, power_t, _ in p:
        out += factor * (time ** power_t if power_t else 1.0) * np.exp(-g * time)
    return out


def stimulus(time=TIME):
    """pumpprobe ExponentialConvolution([0.2, 0.1]): normalised exp(-0.2 t) convolved with normalised exp(-0.1 t)."""
    return 0.2 * (np.exp(-0.1 * time) - np.exp(-0.2 * time))


def causal_convolve(k, s, dt):
    """(k * s)(t_m) = integral_0^{t_m} k(t_m - u) s(u) du, trapezoid rule."""
    out = np.zeros(len(k))
    for m in range(1, len(k)):
        c = k[m::-1] * s[:m + 1]
        out[m] = dt * (c.sum() - 0.5 * (c[0] + c[-1]))
    return out


def responses(kernel_params, q, time=TIME):
    """kernel_params[i][j]: parameter array of the average kernel i <- j (empty = never observed).
    Returns R [N, N, T]: response of i when j is driven with `stimulus`; NaN where unobserved or q > Q_TH."""
    N = len(kernel_params)
    s, dt = stimulus(time), time[1] - time[0]
    R = np.full((N, N, len(time)), np.nan)
    for i in range(N):
        for j in range(N):
            p = kernel_params[i][j]
            if len(p) and not q[i, j] > Q_TH:
                R[i, j] = causal_convolve(eval_kernel(p, time), s, dt)
    return R


def driver_corr(R, j):
    """Correlation between the responses of all neurons when neuron j is driven (NaN rows stay NaN;
    a flat response has no correlation, NaN)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.corrcoef(R[:, j, :])


def symmetrise(C, q, observed):
    """Authors' post-processing: NaN where the pair was never observed, NaN where q > Q_TH, then
    0.5 * (C + C.T) with a NaN in one direction counted as 0; NaN where both directions are NaN."""
    C = C.copy()
    C[~observed] = np.nan
    C[q > Q_TH] = np.nan
    both_nan = np.isnan(C) & np.isnan(C.T)
    out = 0.5 * (np.nan_to_num(C) + np.nan_to_num(C.T))
    out[both_nan] = np.nan
    return out


def kernel_corr(D, drivers, q, observed):
    """D [N, N, N]: per-driver correlation matrices (driver_corr); average over `drivers`, then symmetrise."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # all-NaN slices stay NaN
        C = np.nanmean(D[list(drivers)], axis=0)
    return symmetrise(C, q, observed)


def driver_scores(D, S, q, observed, pair_ok=None):
    """Authors' ranking: for each driver j, Pearson correlation between S and the correlations derived from
    driving j alone, over ordered off-diagonal pairs where both are defined (and pair_ok, if given)."""
    N = S.shape[0]
    off = ~np.eye(N, dtype=bool)
    scores = np.full(N, np.nan)
    for j in range(N):
        C = kernel_corr(D, [j], q, observed)
        m = off & ~np.isnan(S) & ~np.isnan(C)
        if pair_ok is not None:
            m &= pair_ok
        if m.sum() >= 3:
            scores[j] = pearson(S[m], C[m])
    return scores


def top_drivers(scores, n=TOP_N):
    """The n drivers with the highest score (NaN scores excluded), as sorted_neurons[~nan][-n:]."""
    order = np.argsort(scores, kind="stable")
    order = order[~np.isnan(scores[order])]
    return [int(x) for x in order[-n:]]


# ---------- spline, weighted statistics ----------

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


def design(dist, knots):
    return np.column_stack([np.ones(len(dist)), rcs_basis(dist, knots)])


def pearson(x, y, w=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    w = np.ones(len(x)) if w is None else np.asarray(w, float)
    sw = w.sum()
    if sw <= 0:
        return np.nan
    x = x - (w * x).sum() / sw
    y = y - (w * y).sum() / sw
    den = np.sqrt((w * x * x).sum() * (w * y * y).sum())
    return float((w * x * y).sum() / den) if den > 0 else np.nan


def wresid(y, X, w):
    """Residuals of weighted least squares of y on X."""
    sw = np.sqrt(w)
    beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    return y - X @ beta


def partial(y, x, X, w=None):
    """Weighted Pearson correlation of the residuals of y and x on X (X includes the intercept)."""
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    if int((w > 0).sum()) - X.shape[1] < 2:
        return np.nan  # no or one residual degree of freedom: the residual correlation is noise or +-1 by construction
    ry, rx = wresid(y, X, w), wresid(x, X, w)
    for v, r in ((y, ry), (x, rx)):
        if (w * r * r).sum() <= 1e-18 * max((w * v * v).sum(), 1e-300):
            return np.nan  # the design explains the variable exactly: the residuals are rounding noise
    return pearson(ry, rx, w)


def interval_index(dist):
    return np.digitize(np.asarray(dist, float), EDGES, right=False)


# ---------- cross-validation over neurons ----------

def neuron_folds(neurons, n_folds=N_FOLDS, seed=SEED):
    """{neuron: fold}; neurons sorted, shuffled with the seed, dealt round-robin."""
    neurons = sorted(neurons)
    perm = np.random.default_rng(seed).permutation(len(neurons))
    return {neurons[p]: k % n_folds for k, p in enumerate(perm)}


def cv_spline(y, dist, a, b, folds, knots, n_folds=N_FOLDS):
    """Out-of-fold prediction of y from a spline of distance. For fold f the spline is fit on pairs with
    neither neuron in f and predicts pairs with a neuron in f; a pair whose neurons lie in two folds gets the
    mean of its two predictions. a, b: neuron index of each pair."""
    fa, fb = np.array([folds[x] for x in a]), np.array([folds[x] for x in b])
    X = design(dist, knots)
    tot, cnt = np.zeros(len(y)), np.zeros(len(y))
    for f in range(n_folds):
        test = (fa == f) | (fb == f)
        train = ~test
        beta, *_ = np.linalg.lstsq(X[train], y[train], rcond=None)
        tot[test] += X[test] @ beta
        cnt[test] += 1
    return tot / cnt


def cv_top_drivers(D, S, q, observed, folds, a, b, n=TOP_N, n_folds=N_FOLDS):
    """Out-of-fold top-n kernel prediction for the unordered pairs (a, b): for fold f the drivers are ranked
    on pairs with neither neuron in f (driver_scores with pair_ok), and the correlations derived from the top
    n give the prediction for pairs with a neuron in f. Two predictions are averaged (NaN-aware)."""
    N = S.shape[0]
    fold_of = np.full(N, -1)
    for neuron, f in folds.items():
        fold_of[neuron] = f
    a, b = np.asarray(a), np.asarray(b)
    tot, cnt = np.zeros(len(a)), np.zeros(len(a))
    chosen = []
    for f in range(n_folds):
        out = fold_of == f
        ok = ~out[:, None] & ~out[None, :]
        top = top_drivers(driver_scores(D, S, q, observed, pair_ok=ok), n)
        chosen.append(top)
        C = kernel_corr(D, top, q, observed)[a, b]
        test = (out[a] | out[b]) & ~np.isnan(C)
        tot[test] += C[test]
        cnt[test] += 1
    with np.errstate(invalid="ignore"):
        return np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan), chosen


# ---------- node bootstrap ----------

def node_weights(a, b, neurons, n_boot=N_BOOT, seed=SEED):
    """Yield pair weights for each resample of the neurons with replacement: weight of pair (a, b) =
    multiplicity(a) * multiplicity(b). a, b: neuron index of each pair; neurons: the neurons that are resampled."""
    neurons = np.asarray(sorted(neurons))
    pos = {n: k for k, n in enumerate(neurons)}
    last = len(neurons)  # pairs with a neuron outside `neurons` get weight 0
    pa, pb = np.array([pos.get(x, last) for x in a]), np.array([pos.get(x, last) for x in b])
    rng = np.random.default_rng(seed)
    for _ in range(n_boot):
        mult = np.bincount(rng.integers(0, len(neurons), len(neurons)), minlength=len(neurons) + 1)
        yield (mult[pa] * mult[pb]).astype(float)


def bootstrap(stat_fns, a, b, neurons, n_boot=N_BOOT, seed=SEED):
    """stat_fns: {name: f(w) -> float}. Returns {name: (lo, hi, n_valid)}: 95% percentile intervals over the
    resamples in which the statistic is defined, and their number; every statistic sees the same resamples."""
    names = list(stat_fns)
    vals = np.empty((n_boot, len(names)))
    for k, w in enumerate(node_weights(a, b, neurons, n_boot, seed)):
        vals[k] = [stat_fns[n](w) for n in names]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # a statistic undefined in every resample stays NaN
        lo, hi = np.nanpercentile(vals, [2.5, 97.5], axis=0)
    valid = (~np.isnan(vals)).sum(axis=0)
    return {n: (float(lo[i]), float(hi[i]), int(valid[i])) for i, n in enumerate(names)}


# ---------- reproduction and verdict ----------

def reproduced(ours, theirs, tol=TOL):
    return bool(abs(ours - theirs) <= tol)


def verdict(delta_all, delta_far, margin=MARGIN):
    """PROTOCOL.md section 5. delta = r(atlas) - r(distance); arguments are (lo, hi) of the 95% interval,
    on all pairs of the frame and on far pairs (>= 15 µm). First rule that holds."""
    lo, hi = delta_all
    if hi < margin:
        return "distance no worse than the atlas"
    if lo > 0:
        if delta_far[0] > 0:
            return "atlas better, among far pairs too"
        return "atlas better, not shown among far pairs"
    return "not distinguishable on these data"

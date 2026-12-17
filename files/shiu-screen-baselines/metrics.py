"""Metrics, bootstrap and verdict rules of the Q-032 preregistration (section "Metrics").

All functions take plain sequences: `scores` (higher = more likely to elicit proboscis
extension) and `labels` (1 = extension observed, 0 = not), in the same order.
"""

import numpy as np

SEED = 20261211
N_BOOT = 10_000
DELTA = 0.10


def _arrays(scores, labels):
    s = np.asarray(scores, dtype=float)
    y = np.asarray(labels, dtype=int)
    if s.shape != y.shape or s.ndim != 1:
        raise ValueError("scores and labels must be 1-D and of equal length")
    if not set(np.unique(y)) <= {0, 1}:
        raise ValueError("labels must be 0/1")
    if y.sum() == 0 or y.sum() == len(y):
        raise ValueError("need at least one positive and one negative")
    return s, y


def average_precision(scores, labels):
    """AP with tied scores treated as one threshold: sum over distinct thresholds t
    (descending) of (R_t - R_prev) * P_t, where P_t, R_t count all items with score >= t."""
    s, y = _arrays(scores, labels)
    n_pos = y.sum()
    ap = 0.0
    prev_recall = 0.0
    for t in np.unique(s)[::-1]:
        sel = s >= t
        tp = y[sel].sum()
        recall = tp / n_pos
        precision = tp / sel.sum()
        ap += (recall - prev_recall) * precision
        prev_recall = recall
    return float(ap)


def auroc(scores, labels):
    """Probability that a random positive outranks a random negative; ties count 0.5."""
    s, y = _arrays(scores, labels)
    pos, neg = s[y == 1], s[y == 0]
    greater = (pos[:, None] > neg[None, :]).sum()
    equal = (pos[:, None] == neg[None, :]).sum()
    return float((greater + 0.5 * equal) / (len(pos) * len(neg)))


def precision_at_k(scores, labels, k=11):
    """Expected precision among the k top-ranked items when ties at the cut-off are broken
    uniformly at random."""
    s, y = _arrays(scores, labels)
    if not 1 <= k <= len(s):
        raise ValueError("k out of range")
    taken = 0
    hits = 0.0
    for t in np.unique(s)[::-1]:
        group = s == t
        g = group.sum()
        if taken + g <= k:
            hits += y[group].sum()
            taken += g
        else:
            room = k - taken
            hits += room * y[group].sum() / g
            taken = k
        if taken == k:
            break
    return float(hits / k)


def paired_stratified_bootstrap(score_a, score_b, labels, n_boot=N_BOOT, seed=SEED):
    """Resample positives and negatives separately, with replacement, keeping their numbers;
    the same draw is used for both predictors. Returns arrays of dAP and dAUROC (a - b).

    Draw order per replicate: rng.integers(0, n_pos, n_pos) over the positives, then
    rng.integers(0, n_neg, n_neg) over the negatives (both in table order)."""
    a = np.asarray(score_a, dtype=float)
    b = np.asarray(score_b, dtype=float)
    y = np.asarray(labels, dtype=int)
    pos = np.flatnonzero(y == 1)
    neg = np.flatnonzero(y == 0)
    rng = np.random.default_rng(seed)
    d_ap = np.empty(n_boot)
    d_auc = np.empty(n_boot)
    for r in range(n_boot):
        idx = np.concatenate([pos[rng.integers(0, len(pos), len(pos))],
                              neg[rng.integers(0, len(neg), len(neg))]])
        yy = y[idx]
        d_ap[r] = average_precision(a[idx], yy) - average_precision(b[idx], yy)
        d_auc[r] = auroc(a[idx], yy) - auroc(b[idx], yy)
    return d_ap, d_auc


def interval(samples, level=0.95):
    lo, hi = np.percentile(samples, [100 * (1 - level) / 2, 100 * (1 + level) / 2])
    return float(lo), float(hi)


def verdict(lo, hi, delta=DELTA):
    """First rule that holds (preregistration, section "Verdict")."""
    if -delta < lo and hi < delta:
        if lo > 0:
            return "equivalent in practice (model slightly higher)"
        if hi < 0:
            return "equivalent in practice (P2 slightly higher)"
        return "equivalent in practice"
    if lo > 0:
        return "model better"
    if hi < 0:
        return "P2 better"
    return "not distinguishable on this sample"


def overall_verdict(v_ap, v_auc):
    """Joint verdict of AP and AUROC: the common verdict if they agree, else 'not distinguishable'.
    The direction note of rule 1 does not count as a disagreement."""
    base = lambda v: v.split(" (")[0]
    if base(v_ap) == base(v_auc):
        return base(v_ap)
    return "not distinguishable on this sample"

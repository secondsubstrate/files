"""Anatomical predictors P1-P3 of the Q-032 preregistration (section "Predictors").

W[i, j] = sign(i) * contacts(i -> j) / (total contacts onto j over all presynaptic partners),
0 for a neuron with no inputs. Rows are presynaptic, columns postsynaptic. A cell type's score
is the sum over its stimulated neurons i of the path measure from i to MN9, averaged over the
two MN9 neurons, rounded to 12 decimal places.

  P1 = W[i, m]                         direct connections only
  P2 = W[i, m] + (W @ W)[i, m]         paths of length 1 and 2 (primary predictor)
  P3 = sum_{n>=1} ((a W)^n)[i, m]      all paths, a = 0.5 / spectral radius of W
"""

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

DECIMALS = 12
P3_RADIUS = 0.5


def build_w(pre, post, contacts, sign, n):
    """Signed, input-normalised weight matrix (CSR, n x n). Rows with the same (pre, post)
    pair are summed. `sign` is +1/-1 per row (the presynaptic neuron's sign)."""
    pre = np.asarray(pre, dtype=np.int64)
    post = np.asarray(post, dtype=np.int64)
    contacts = np.asarray(contacts, dtype=float)
    sign = np.asarray(sign, dtype=float)
    if np.any(contacts < 0) or not np.all(np.isin(sign, (-1.0, 1.0))):
        raise ValueError("contacts must be >= 0 and sign must be +1 or -1")
    total_in = np.bincount(post, weights=contacts, minlength=n)
    scale = np.divide(1.0, total_in, out=np.zeros(n), where=total_in > 0)
    w = sp.coo_matrix((sign * contacts * scale[post], (pre, post)), shape=(n, n)).tocsr()
    w.sum_duplicates()
    return w


def _column_terms(w, targets):
    """Return (direct, two_step) as n x len(targets) dense arrays: W[:, m] and (W W)[:, m]."""
    cols = w[:, targets].toarray()
    return cols, w @ cols


def _type_scores(per_neuron, source_sets):
    """per_neuron: n x len(targets). Average over targets, sum over each set, round."""
    avg = per_neuron.mean(axis=1)
    return np.round(np.array([avg[np.asarray(s, dtype=np.int64)].sum() for s in source_sets]), DECIMALS)


def p1_p2(w, source_sets, targets):
    direct, two = _column_terms(w, targets)
    return _type_scores(direct, source_sets), _type_scores(direct + two, source_sets)


def spectral_radius(w, tol=1e-12, seed=0):
    """Largest |eigenvalue| of W (ARPACK, which='LM')."""
    v0 = np.random.default_rng(seed).random(w.shape[0])
    vals = spla.eigs(w.astype(float), k=1, which="LM", tol=tol, v0=v0, return_eigenvectors=False,
                     maxiter=100_000)
    return float(np.abs(vals).max())


def p3(w, source_sets, targets, radius=None, rtol=1e-15, max_terms=10_000):
    """Sum of (aW)^n e_m over n >= 1 by repeated multiplication until the new term is
    below rtol times the running sum (max norm). Returns (scores, a, terms_used)."""
    rho = spectral_radius(w) if radius is None else radius
    a = P3_RADIUS / rho
    aw = (w * a).tocsr()
    v = np.zeros((w.shape[0], len(targets)))
    v[np.asarray(targets), np.arange(len(targets))] = 1.0
    total = np.zeros_like(v)
    for n in range(1, max_terms + 1):
        v = aw @ v
        total += v
        if np.abs(v).max() <= rtol * max(np.abs(total).max(), 1e-300):
            return _type_scores(total, source_sets), a, n
    raise RuntimeError("P3 series did not converge")

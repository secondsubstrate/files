"""Linear predictors L1-L3 of the Q-043 preregistration, on the Shiu model's own weights.

U[i, j] = sign(i) * contacts(i -> j): the integer the model multiplies by its fixed weight per
synapse (column "Excitatory x Connectivity" of its connectivity file). No division by the
postsynaptic neuron's total input. Rows are presynaptic, columns postsynaptic.

For a cell type with stimulated neurons S and the two MN9 neurons m (all sums exact integers):
  A1 = sum_{i in S} sum_m U[i, m]            signed synapses on direct connections
  A2 = sum_{i in S} sum_m (U @ U)[i, m]      signed products along two-step paths
  L1    = A1 / 2
  L2(g) = (g * A1 + g * g * A2) / 2          g = gain per synapse; primary: g = K = 11/1120
  L3    = (1/2) sum_m sum_{i in S} sum_{n>=1} ((a U)^n)[i, m],  a = 0.5 / spectral radius of U
Scores are rounded to 12 decimal places.
"""

import numpy as np
import scipy.sparse as sp

DECIMALS = 12

# Gain per synapse of the model's neuron in the limit of strong constant drive, from the model's
# published parameters: w_syn * tau / (t_mbr * (v_th - v_0)) = 0.275 mV * 5 ms / (20 ms * 7 mV).
K = 11.0 / 1120.0
GAINS = {"L2": K, "L2_gain_quarter": K * 0.25, "L2_gain_x4": K * 4.0}


def build_u(pre, post, signed_contacts, n):
    """Signed integer weight matrix (CSR int64, n x n); rows with the same (pre, post) are summed."""
    pre = np.asarray(pre, dtype=np.int64)
    post = np.asarray(post, dtype=np.int64)
    val = np.asarray(signed_contacts)
    if not np.issubdtype(val.dtype, np.integer):
        raise ValueError("signed contacts must be integers")
    u = sp.coo_matrix((val.astype(np.int64), (pre, post)), shape=(n, n)).tocsr()
    u.sum_duplicates()
    return u


def path_counts(u, source_sets, targets):
    """Return integer arrays (A1, A2), one entry per source set."""
    cols = u[:, np.asarray(targets, dtype=np.int64)].toarray().astype(np.int64)  # n x len(targets)
    direct = cols.sum(axis=1)
    two = np.asarray(u @ cols, dtype=np.int64).sum(axis=1)
    if max(np.abs(direct).max(), np.abs(two).max()) >= 2 ** 53:
        raise OverflowError("path sums are not exactly representable in float64")
    idx = [np.asarray(s, dtype=np.int64) for s in source_sets]
    return (np.array([direct[i].sum() for i in idx], dtype=np.int64),
            np.array([two[i].sum() for i in idx], dtype=np.int64))


def l1(a1):
    return np.round(a1.astype(float) / 2.0, DECIMALS)


def l2(a1, a2, gain=K):
    return np.round((gain * a1.astype(float) + (gain * gain) * a2.astype(float)) / 2.0, DECIMALS)


def two_step_only(a2):
    """The limit of L2 for a large gain: the ranking by A2 alone."""
    return np.round(a2.astype(float) / 2.0, DECIMALS)

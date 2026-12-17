"""Surrogate connectomes for the follow-up of Q-077 (PROTOCOL.md, Addendum A). Pure functions, no I/O.

Orientation as everywhere: A[s, r] is the weight from s to r.
A cell (i, j) is *movable* when i != j and both neurons have a position; every other entry of A
(the diagonal, rows and columns of nodes without a position) is copied unchanged into every surrogate.
"""
import numpy as np


def distance_matrix(pos):
    pos = np.asarray(pos, float)
    return np.linalg.norm(pos[:, None, :] - pos[None, :, :], axis=2)


def band_matrix(pos, n_bands):
    """Band number per cell: equal-count quantile bands of the distance over the movable cells; -1 elsewhere."""
    D = distance_matrix(pos)
    movable = np.isfinite(D) & ~np.eye(len(D), dtype=bool)
    edges = np.quantile(D[movable], np.linspace(0, 1, n_bands + 1)[1:-1])
    B = np.searchsorted(edges, D, side="right")
    return np.where(movable, B, -1)


def permute_within_bands(A, B, rng):
    """S1: the entries of A (zeros included) are permuted among the movable cells of each distance band."""
    S = np.array(A, float)
    flatB = B.ravel()
    out = S.ravel()
    order = np.argsort(flatB, kind="stable")
    order = order[flatB[order] >= 0]
    cuts = np.flatnonzero(np.diff(flatB[order])) + 1
    for a, b in zip(np.r_[0, cuts], np.r_[cuts, order.size]):
        cells = order[a:b]
        out[cells] = out[rng.permutation(cells)]
    return S


def swap_edges(A, B, rng, keep_bands, swaps_per_edge=5, batch=200_000, max_batches=400):
    """S2 (keep_bands=True) and S0 (keep_bands=False): directed edge swaps.

    Two connections a->b (weight u) and c->d (weight v) on movable cells, with a, b, c, d distinct, become
    a->d (u) and c->b (v) if neither exists yet and, when keep_bands, band(a, d) = band(a, b) and
    band(c, b) = band(c, d). Each swap keeps every neuron's number of outgoing and incoming connections and
    its outgoing weights; with keep_bands it also keeps, band by band, the number of connections and their weights.

    Pairs of connections are drawn uniformly in batches; a batch is screened against the state at its start,
    and the proposals that pass are checked again and applied one by one. Stops after swaps_per_edge x (number
    of movable connections) accepted swaps or max_batches batches. Returns (surrogate, info)."""
    S = np.array(A, float)
    src, dst = np.nonzero((S != 0) & (B >= 0))
    w = S[src, dst].copy()
    orig_dst = dst.copy()
    n_edges = src.size
    target = swaps_per_edge * n_edges
    done = 0
    batches = 0

    def ok(a, b, c, d):
        good = (a != c) & (a != d) & (b != c) & (b != d) & (S[a, d] == 0) & (S[c, b] == 0)
        good &= (B[a, d] >= 0) & (B[c, b] >= 0)
        if keep_bands:
            good &= (B[a, d] == B[a, b]) & (B[c, b] == B[c, d])
        return good

    while done < target and batches < max_batches and n_edges > 1:
        batches += 1
        e1 = rng.integers(0, n_edges, batch)
        e2 = rng.integers(0, n_edges, batch)
        cand = np.flatnonzero(ok(src[e1], dst[e1], src[e2], dst[e2]))
        for k in cand:
            i, j = e1[k], e2[k]
            a, b, c, d = src[i], dst[i], src[j], dst[j]
            if not ok(a, b, c, d):
                continue
            S[a, b] = 0.0
            S[c, d] = 0.0
            S[a, d] = w[i]
            S[c, b] = w[j]
            dst[i], dst[j] = d, b
            done += 1
            if done >= target:
                break
    info = dict(n_edges=int(n_edges), accepted_swaps=int(done), batches=int(batches),
                share_of_connections_moved=float((dst != orig_dst).mean()) if n_edges else 0.0)
    return S, info

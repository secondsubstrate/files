"""Overlap predictors of Q-083b (PROTOCOL.md, section 3). numpy only.

Coordinates of the synapse table are nanometres; everything here is in micrometres.
"""

import csv
import gzip
import math

import numpy as np

NM_TO_UM = 1e-3


def load_subset(path):
    """Read data/synapses_subset.csv.gz -> dict of arrays pre, post, conn (int64) and xyz (float64, µm)."""
    pre, post, conn, xyz = [], [], [], []  # conn (connector_id) is read but not used (protocol section 2)
    with gzip.open(path, "rt", newline="") as f:
        for r in csv.DictReader(f):
            pre.append(int(r["pre"]))
            post.append(int(r["post"]))
            conn.append(int(r["connector_id"]) if r["connector_id"] not in ("", "None") else 0)
            xyz.append((float(r["x"]), float(r["y"]), float(r["z"])))
    return {"pre": np.array(pre, dtype=np.int64), "post": np.array(post, dtype=np.int64),
            "conn": np.array(conn, dtype=np.int64), "xyz": np.array(xyz, dtype=float).reshape(-1, 3) * NM_TO_UM}


def unique_points(xyz):
    return np.unique(np.round(np.asarray(xyz, dtype=float).reshape(-1, 3), 6), axis=0)


def nearest_and_gauss(points, ref, sigma, chunk=512):
    """For each point: distance to the nearest ref point (inf if ref is empty) and mean over ref of
    exp(-d^2 / (4 sigma^2)) (0 if ref is empty)."""
    p = np.asarray(points, dtype=float).reshape(-1, 3)
    q = np.asarray(ref, dtype=float).reshape(-1, 3)
    dmin = np.full(len(p), np.inf)
    g = np.zeros(len(p))
    if len(p) == 0 or len(q) == 0:
        return dmin, g
    for s in range(0, len(p), chunk):
        a = p[s:s + chunk]
        d2 = ((a[:, None, :] - q[None, :, :]) ** 2).sum(axis=2)
        dmin[s:s + chunk] = np.sqrt(d2.min(axis=1))
        g[s:s + chunk] = np.exp(-d2 / (4.0 * sigma ** 2)).mean(axis=1)
    return dmin, g


def type_sites(data, type_ids, mn9, exclude_um=1.0):
    """Output sites of a type with its direct synapses onto MN9 removed (section 3 of the protocol).

    Removed: every link onto MN9, and every output site (distinct presynaptic point) within exclude_um of any of the
    type's links onto MN9 -- fly synapses are polyadic, one release site contacts several partners whose
    presynaptic points lie within a fraction of a micrometre. Returns dict: sites (µm), n_links (output links before
    exclusion), n_direct_links (links onto MN9), n_sites_before (distinct points of the links not onto MN9),
    n_sites, direct_points."""
    t = np.isin(data["pre"], np.fromiter(type_ids, dtype=np.int64))
    to_mn9 = np.isin(data["post"], np.fromiter(mn9, dtype=np.int64))
    direct = t & to_mn9
    keep = t & ~to_mn9
    sites = unique_points(data["xyz"][keep]) if keep.any() else np.zeros((0, 3))
    n_before = len(sites)
    direct_pts = data["xyz"][direct]
    if exclude_um is not None and len(direct_pts) and len(sites):
        dd, _ = nearest_and_gauss(sites, direct_pts, sigma=1.0)
        sites = sites[dd > exclude_um]
    return {"sites": sites, "n_links": int(t.sum()), "n_direct_links": int(direct.sum()),
            "n_sites_before": int(n_before), "n_sites": int(len(sites)), "direct_points": direct_pts}


def mn9_reference(data, mn9, exclude_pre=()):
    """Unique presynaptic points of links onto MN9, leaving out links whose presynaptic neuron is in exclude_pre."""
    m = np.isin(data["post"], np.fromiter(mn9, dtype=np.int64))
    if len(exclude_pre):
        m &= ~np.isin(data["pre"], np.fromiter(exclude_pre, dtype=np.int64))
    return unique_points(data["xyz"][m]) if m.any() else np.zeros((0, 3))


def scores(sites, ref, radii, sigma):
    """Fraction and count of sites within each radius of the nearest ref point, and the Gaussian overlap
    (mean over sites of the mean over ref of exp(-d^2 / 4 sigma^2)). A type with no site scores 0."""
    dmin, g = nearest_and_gauss(sites, ref, sigma)
    n = len(dmin)
    out = {}
    for r in radii:
        k = int((dmin <= r).sum())
        out[f"frac_{r:g}"] = k / n if n else 0.0
        out[f"count_{r:g}"] = float(k)
    out[f"gauss_{sigma:g}"] = float(g.mean()) if n else 0.0
    out["median_nearest_um"] = float(np.median(dmin)) if n else math.inf
    return out

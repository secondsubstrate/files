"""Signed overlap of Q-083c (PROTOCOL.md, section 3). numpy only; builds on Q-083b's overlap.py.

For a type T: per neuron n (FlyWire 783 ID), its output sites (distinct presynaptic points of its links not onto MN9),
minus every site within EXCLUDE_UM of any of T's links onto MN9 (as in Q-083b). With k_n the number of n's sites
whose nearest MN9 input point (other neurons, Q-083b's leave-type-out reference) is within r, N_n its number of
sites and s_n its sign (+1 / -1, 0 if unknown or mixed):
    S_frac_r  = sum_n s_n k_n / sum_n N_n         (0 if the type has no site)
    S_count_r = sum_n s_n k_n
    S_gauss   = sum_n s_n sum_sites g / sum_n N_n, g = mean over reference points of exp(-d^2 / 4 sigma^2)
With every s_n = +1 and no site shared by two neurons, S_frac_r equals Q-083b's O_frac_r.
"""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "q-083b-shiu-screen-overlap"))
import overlap  # noqa: E402  (Q-083b)


def neuron_signs_783(type_ids_630, m, sign630):
    """Sign per 783 neuron of one type: the sign of the type's 630 part(s) mapped to it; 0 if parts disagree or
    have no sign."""
    parts = {}
    for i in type_ids_630:
        parts.setdefault(m[i], set()).add(sign630.get(i))
    out = {}
    for n, ss in parts.items():
        out[n] = next(iter(ss)) if len(ss) == 1 and None not in ss else 0
    return out


def neuron_sites(data, neuron, mn9, direct_points, exclude_um):
    s = overlap.type_sites(data, {neuron}, mn9, exclude_um=None)["sites"]
    if len(direct_points) and len(s):
        dd, _ = overlap.nearest_and_gauss(s, direct_points, sigma=1.0)
        s = s[dd > exclude_um]
    return s


def signed_scores(data, signs783, mn9, ref, radii, sigma, exclude_um):
    """signs783: {783 neuron: sign}. Returns dict of S_frac_r, S_count_r, S_gauss_sigma, n_sites, n_sites_pos,
    n_sites_neg, n_sites_zero."""
    t = set(signs783)
    direct_points = overlap.type_sites(data, t, mn9, exclude_um=None)["direct_points"]
    num = {r: 0.0 for r in radii}
    g_num, total = 0.0, 0
    count = {1: 0, -1: 0, 0: 0}
    for n, s in sorted(signs783.items()):
        sites = neuron_sites(data, n, mn9, direct_points, exclude_um)
        if not len(sites):
            continue
        dmin, g = overlap.nearest_and_gauss(sites, ref, sigma)
        for r in radii:
            num[r] += s * int((dmin <= r).sum())
        g_num += s * float(g.sum())
        total += len(sites)
        count[s] += len(sites)
    out = {}
    for r in radii:
        out[f"S_frac_{r:g}"] = num[r] / total if total else 0.0
        out[f"S_count_{r:g}"] = float(num[r])
    out[f"S_gauss_{sigma:g}"] = g_num / total if total else 0.0
    out.update(n_sites=total, n_sites_pos=count[1], n_sites_neg=count[-1], n_sites_zero=count[0])
    return out

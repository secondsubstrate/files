"""Distance predictors of Q-083 (PROTOCOL.md, section 3).

Coordinates are FlyWire voxels of 4 x 4 x 40 nm; distances are returned in micrometres.
"""

import csv
import math

import numpy as np

VOXEL_UM = np.array([0.004, 0.004, 0.040])
MN9 = (720575940645521262, 720575940660219265)  # as in Q-032 build_table.MN9 (FlyWire v630)


def _point(row, prefix):
    vals = [row.get(f"{prefix}_{a}", "") for a in "xyz"]
    if any(v in ("", "nan", "NaN", None) for v in vals):
        return None
    p = np.array([float(v) for v in vals])
    if not np.all(np.isfinite(p)):
        return None
    return p * VOXEL_UM


def load_annotations(path, key="root_id"):
    """Map key (int) -> {'soma': µm array or None, 'pos': µm array or None, 'supervoxel_id': int or None}."""
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            sv = r.get("supervoxel_id", "")
            out[int(r[key])] = {"soma": _point(r, "soma"), "pos": _point(r, "pos"),
                                "supervoxel_id": int(sv) if sv not in ("", "nan") else None}
    return out


def pair_distances(points_a, points_b):
    a = np.asarray(points_a, dtype=float).reshape(-1, 3)
    b = np.asarray(points_b, dtype=float).reshape(-1, 3)
    return np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(axis=2))


def type_distances(ids, ann, mn9=MN9):
    """Per-type distances to MN9 (µm). Returns dict with D_min, D_mean (soma; anchor fallback when the type has
    no soma at all), A_min, A_mean (anchors), n_soma, soma_fallback."""
    rows = [ann[i] for i in ids]
    m_soma = [ann[m]["soma"] for m in mn9]
    m_pos = [ann[m]["pos"] for m in mn9]
    if any(p is None for p in m_soma + m_pos):
        raise ValueError("MN9 without coordinates")
    soma = [r["soma"] for r in rows if r["soma"] is not None]
    pos = [r["pos"] for r in rows if r["pos"] is not None]
    if not pos:
        raise ValueError("type without anchor points")
    da = pair_distances(pos, m_pos)
    out = {"A_min": float(da.min()), "A_mean": float(da.mean()), "n_soma": len(soma), "n_neurons": len(rows)}
    if soma:
        ds = pair_distances(soma, m_soma)
        out.update(D_min=float(ds.min()), D_mean=float(ds.mean()), soma_fallback=False)
    else:
        out.update(D_min=out["A_min"], D_mean=out["A_mean"], soma_fallback=True)
    return out


def spearman(x, y):
    """Spearman rank correlation with average ranks for ties."""
    def ranks(v):
        v = np.asarray(v, dtype=float)
        order = np.argsort(v, kind="mergesort")
        r = np.empty(len(v))
        sv = v[order]
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and sv[j + 1] == sv[i]:
                j += 1
            r[order[i:j + 1]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    rx -= rx.mean()
    ry -= ry.mean()
    den = math.sqrt((rx ** 2).sum() * (ry ** 2).sum())
    return float((rx * ry).sum() / den) if den else float("nan")

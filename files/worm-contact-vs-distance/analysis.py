"""Q-037: partial rank correlation of measured causal responses with membrane contact, given cell-body distance.

Usage: python3 analysis.py   (after inputs.py). Writes results/*.csv and results/summary.json.
"""
import csv
import json
import pickle
import sys
import types
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import h5py
import numpy as np
from scipy.stats import spearmanr

import stats as st

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
REPO = INPUTS / "Creamer_LDS_2026"
RESULTS = HERE / "results"
ANIMALS = ["l4", "adult"]
PX_TO_UM2 = 4.5e-4  # adjacency README
WITVLIET = ["witvliet_2020_7", "witvliet_2020_8"]  # S8
ALL_FOUR = WITVLIET + ["white_1986_whole", "white_1986_L4"]  # S8b
RESTRICTED_OUT = {"PVR", "PVNL", "HSNL", "PVR.", "HSNR", "SABD", "VB02", "PLNL", "PLNR", "PVNR"}


def _stub_mpi():
    try:
        import mpi4py  # noqa: F401
    except ImportError:
        mpi = types.ModuleType("mpi4py")
        mpi.MPI = types.SimpleNamespace(COMM_WORLD=None)
        util = types.ModuleType("mpi4py.util")
        util.pkl5 = None
        sys.modules.update({"mpi4py": mpi, "mpi4py.util": util})
    sys.path.insert(0, str(REPO))


def read_contacts(path):
    """Brittin adjacency XML -> ({frozenset(a, b): area in µm²}, set of cell names)."""
    px = defaultdict(int)
    cells = set()
    for area in ET.parse(path).getroot().iter("area"):
        a, b = area.findtext("cell1"), area.findtext("cell2")
        cells |= {a, b}
        if a != b:
            px[frozenset((a, b))] += int(area.findtext("adjacency"))
    return {k: v * PX_TO_UM2 for k, v in px.items()}, cells


def contact_matrix(names, contacts):
    """Symmetric matrix of contact areas for Brittin names (0 where the pair never touches)."""
    n = len(names)
    C = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            C[i, j] = C[j, i] = contacts.get(frozenset((names[i], names[j])), 0.0)
    return C


def read_synapse_counts(path):
    """wormneuroatlas connectome CSV (pre, post, type, synapses; tab-separated) ->
    (chem {(pre, post): count}, gap {frozenset(a, b): count}, set of names).
    A junction is listed in one direction; where both rows exist the larger count is taken (package convention)."""
    chem, gap, names = defaultdict(int), {}, set()
    with open(path) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            a, b, n = r["pre"], r["post"], int(r["synapses"])
            names |= {a, b}
            if r["type"] == "chemical":
                chem[(a, b)] += n
            elif r["type"] == "electrical":
                k = frozenset((a, b))
                gap[k] = max(gap.get(k, 0), n)
            else:
                raise ValueError(f"unknown synapse type {r['type']!r} in {path}")
    return dict(chem), gap, names


def weighted_synapses(resp_names, stim_names, datasets):
    """Mean synapse counts over `datasets` (outputs of read_synapse_counts) for ordered pairs (stimulated, responding).
    Returns dict(chem_ji, chem_ij, gap, observed); `observed` is True where both neurons occur in every dataset."""
    n = len(resp_names)
    out = {k: np.zeros(n) for k in ("chem_ji", "chem_ij", "gap")}
    observed = np.ones(n, bool)
    for chem, gap, names in datasets:
        for k, (i, j) in enumerate(zip(resp_names, stim_names)):
            out["chem_ji"][k] += chem.get((j, i), 0)
            out["chem_ij"][k] += chem.get((i, j), 0)
            out["gap"][k] += gap.get(frozenset((i, j)), 0)
            observed[k] &= i in names and j in names
    for k in out:
        out[k] /= len(datasets)
    out["observed"] = observed
    return out


def run_weighted(P, ids, counts, n_boot=st.N_BOOT):
    """S8 (PROTOCOL.md addendum): contact given distance and log(1 + synapse count); `counts` maps dataset name ->
    read_synapse_counts output. Returns (rows, summary)."""
    resp, stim = [ids[i] for i in P["resp"]], [ids[j] for j in P["stim"]]
    W = weighted_synapses(resp, stim, [counts[d] for d in WITVLIET])
    W4 = weighted_synapses(resp, stim, [counts[d] for d in ALL_FOUR])
    m = W["observed"] & W4["observed"]
    Q = {k: v[m] for k, v in P.items()}
    k5 = st.knots_for(Q["dist"], st.KNOTS5)
    cols = lambda w, f: tuple(f(w[k][m]) for k in ("chem_ji", "chem_ij", "gap"))  # noqa: E731
    variants = [("S8_weighted_synapses_witvliet", cols(W, np.log1p)),
                ("S1_with_synapses_on_S8_frame", (Q["syn_ji"], Q["syn_ij"])),
                ("S8b_weighted_synapses_four_datasets", cols(W4, np.log1p)),
                ("S8c_any_synapse_witvliet", cols(W, lambda v: (v > 0).astype(float))),
                # not pre-specified; added after the S8 numbers were seen (PROTOCOL.md, note of 2026-12-08)
                ("S8d_posthoc_any_and_weighted_witvliet",
                 cols(W, lambda v: (v > 0).astype(float)) + cols(W, np.log1p))]
    rows = []
    for a in ANIMALS:
        for name, extra in variants:
            res = st.partial_rank(Q["test"], Q["contact_" + a], Q["dist"], Q["stim"], k5, extra=extra, n_boot=n_boot)
            rows.append({"analysis": name, "animal": a, "subset": "S8_frame", **res,
                         "ravi_0.04_in_ci": st.consistent_with_ravi(res)})
    anysyn = (W["chem_ji"][m] > 0) | (W["chem_ij"][m] > 0) | (W["gap"][m] > 0)  # any Witvliet synapse, either way
    # S9 (PROTOCOL.md addendum 2): synapse count (stimulated -> responding) given distance and contact
    rk = st.rankdata
    count, chem = (W["chem_ji"] + W["gap"])[m], W["chem_ji"][m]
    common = dict(dist=Q["dist"], cluster=Q["stim"], knots=k5, rank_predictor=False, n_boot=n_boot)
    for a in ANIMALS:
        given = (rk(Q["contact_" + a]),)
        for name, pred, extra in [("S9_synapse_count_given_contact", rk(count), given),
                                  ("S2_synapse_given_contact_on_S8_frame", Q["syn_ji"], given),
                                  ("S9b_chemical_count_given_contact", rk(chem), given),
                                  ("S9c_synapse_count_given_distance_only", rk(count), ())]:
            res = st.partial_rank(Q["test"], pred, extra=extra, **common)
            # Ravi's 0.04 is a contact estimate, so the flag is left blank for these synapse rows
            rows.append({"analysis": name, "animal": a, "subset": "S8_frame", **res, "ravi_0.04_in_ci": ""})
    s9 = {r["animal"]: r for r in rows if r["analysis"] == "S9_synapse_count_given_contact"}
    s8 = {r["animal"]: r for r in rows if r["analysis"] == "S8_weighted_synapses_witvliet"}
    summary = {"n_pairs": int(m.sum()), "n_stimulated": int(len(np.unique(Q["stim"]))),
               "neurons_dropped": sorted({x for x, ok in zip(resp + stim, np.tile(m, 2)) if not ok}
                                         - {x for x, ok in zip(resp + stim, np.tile(m, 2)) if ok}),
               "fraction_pairs_chem_ji": float(np.mean(W["chem_ji"][m] > 0)),
               "fraction_pairs_gap": float(np.mean(W["gap"][m] > 0)),
               "fraction_pairs_model_mask_ji": float(np.mean(Q["syn_ji"])),
               "fraction_pairs_any_synapse": float(np.mean(anysyn)),
               "fraction_touching_with_any_synapse": {a: float(np.mean(Q["contact_" + a][anysyn] > 0)) for a in ANIMALS},
               "fraction_touching_without_synapse": {a: float(np.mean(Q["contact_" + a][~anysyn] > 0)) for a in ANIMALS},
               "S8": {a: {k: s8[a][k] for k in ["rho", "lo", "hi", "ravi_0.04_in_ci"]} for a in ANIMALS},
               "reading": st.weighted_reading(s8["l4"], s8["adult"]),
               "fraction_pairs_count_ji": float(np.mean(count > 0)),
               "S9": {a: {k: s9[a][k] for k in ["rho", "lo", "hi"]} for a in ANIMALS},
               "S9_reading": st.count_reading(s9["l4"], s9["adult"])}
    return rows, summary


def load_positions():
    pos = {}
    with open(INPUTS / "atlas.csv") as f:
        for row in csv.reader(f):
            pos[row[0]] = [float(v) for v in row[1:4]]
    return pos


def load():
    _stub_mpi()
    model = pickle.load(open(REPO / "models" / "connectome_constrained.pkl", "rb"))
    ids = [str(c) for c in model.cell_ids]
    n = len(ids)
    stams = pickle.load(open(REPO / "data" / "measured_stams.pkl", "rb"))
    test = stams["test"].astype(float).copy()
    train = stams["train"].astype(float).copy()
    np.fill_diagonal(test, np.nan)
    np.fill_diagonal(train, np.nan)
    mask = np.asarray(model.param_props["mask"]["dynamics_weights"][:, :n], bool)
    contacts, cells = {}, {}
    for a in ANIMALS:
        contacts[a], cells[a] = read_contacts(INPUTS / "adjacency" / f"adjacency_{a}.xml")
    return ids, test, train, mask, contacts, cells, load_positions()


def neuron_set(names, cells):
    """Indices of names present in both animals' contact files, minus Brittin's restricted-dataset nodes."""
    keep = []
    for k, nm in enumerate(names):
        b = st.to_brittin(nm)
        if all(b in cells[a] for a in ANIMALS) and b not in RESTRICTED_OUT:
            keep.append(k)
    return np.array(keep)


def pair_table(ids, keep, test, train, mask, contacts, pos):
    """Analysis pairs: ordered (stimulated j, responding i), i != j, both kept, finite test STAM."""
    sub = np.zeros_like(test, bool)
    sub[np.ix_(keep, keep)] = True
    np.fill_diagonal(sub, False)
    sub &= np.isfinite(test)
    ii, jj = np.where(sub)
    bnames = [st.to_brittin(c) for c in ids]
    D = np.linalg.norm(np.array([pos[c] for c in ids])[:, None] - np.array([pos[c] for c in ids])[None], axis=2)
    out = {"resp": ii, "stim": jj, "test": test[ii, jj], "train": train[ii, jj], "dist": D[ii, jj],
           "syn_ji": mask[ii, jj].astype(float), "syn_ij": mask[jj, ii].astype(float)}
    for a in ANIMALS:
        out["contact_" + a] = contact_matrix(bnames, contacts[a])[ii, jj]
    return out


def run_creamer(P, n_boot=st.N_BOOT):
    rows = []
    k5 = st.knots_for(P["dist"], st.KNOTS5)
    rk = lambda v: st.rankdata(v)  # noqa: E731

    def add(name, animal, res, subset="all"):
        rows.append({"analysis": name, "animal": animal, "subset": subset, **res,
                     "ravi_0.04_in_ci": st.consistent_with_ravi(res)})

    for a in ANIMALS:
        c = P["contact_" + a]
        common = dict(dist=P["dist"], cluster=P["stim"], n_boot=n_boot)
        add("primary", a, st.partial_rank(P["test"], c, knots=k5, **common))
        add("S1_with_synapses", a, st.partial_rank(P["test"], c, knots=k5, extra=(P["syn_ji"], P["syn_ij"]), **common))
        add("S2_synapse_given_contact", a, st.partial_rank(P["test"], P["syn_ji"], knots=k5, extra=(rk(c),),
                                                          rank_predictor=False, **common))
        add("S2_synapse_given_distance_only", a, st.partial_rank(P["test"], P["syn_ji"], knots=k5,
                                                                rank_predictor=False, **common))
        add("S3_abs_stam", a, st.partial_rank(np.abs(P["test"]), c, knots=k5, **common))
        add("S5_train_stam", a, _finite(P, "train", lambda Q: st.partial_rank(
            Q["train"], Q["contact_" + a], Q["dist"], Q["stim"], st.knots_for(Q["dist"], st.KNOTS5), n_boot=n_boot)))
        add("S7_any_contact", a, st.partial_rank(P["test"], (c > 0).astype(float), knots=k5,
                                                 rank_predictor=False, **common))
        for label, lo, hi in [("near_<10", 0, 10), ("middle_10-15", 10, 15), ("far_>=15", 15, np.inf)]:
            m = (P["dist"] >= lo) & (P["dist"] < hi)
            Q = {k: v[m] for k, v in P.items()}
            add("S4_by_distance", a, st.partial_rank(Q["test"], Q["contact_" + a], Q["dist"], Q["stim"],
                                                     st.knots_for(Q["dist"], st.KNOTS3), n_boot=n_boot), label)
    return rows


def _finite(P, key, fn):
    m = np.isfinite(P[key])
    return fn({k: v[m] for k, v in P.items()})


def run_atlas(contacts, cells, pos, n_boot=st.N_BOOT):
    """S6: the same primary statistic on the Randi et al. atlas (wt dFF, occ1 >= 1)."""
    with h5py.File(INPUTS / "funatlas.h5", "r") as f:
        names = [x.decode() for x in f["neuron_ids"][:]]
        dff = f["wt"]["dFF"][:].astype(float)
        occ = f["wt"]["occ1"][:]
    ok = [k for k in neuron_set(names, cells) if names[k] in pos and not names[k].startswith("AWCO")]
    keep = np.array(ok)
    sub = np.zeros(dff.shape, bool)
    sub[np.ix_(keep, keep)] = True
    np.fill_diagonal(sub, False)
    sub &= np.isfinite(dff) & (occ >= 1)
    ii, jj = np.where(sub)
    P = np.array([pos[names[k]] if names[k] in pos else [np.nan] * 3 for k in range(len(names))])
    dist = np.linalg.norm(P[ii] - P[jj], axis=1)
    bnames = [st.to_brittin(x) for x in names]
    rows = []
    for a in ANIMALS:
        c = contact_matrix(bnames, contacts[a])[ii, jj]
        res = st.partial_rank(dff[ii, jj], c, dist, jj, st.knots_for(dist, st.KNOTS5), n_boot=n_boot)
        rows.append({"analysis": "S6_randi_atlas_dFF", "animal": a, "subset": "all", **res,
                     "ravi_0.04_in_ci": st.consistent_with_ravi(res)})
    return rows, {"eligible": int(len(keep)), "contributing": int(len(np.union1d(ii, jj))),
                  "stimulated": int(len(np.unique(jj)))}


def descriptive(P):
    rows = []
    b = st.bin_index(P["dist"])
    for a in ANIMALS:
        c = P["contact_" + a]
        rows.append({"what": "spearman_contact_vs_distance", "animal": a, "subset": "all",
                     "value": spearmanr(c, P["dist"]).statistic, "n_pairs": len(c)})
        for k, lab in enumerate(st.BIN_LABELS):
            m = b == k
            rows.append({"what": "fraction_with_contact", "animal": a, "subset": lab,
                         "value": float(np.mean(c[m] > 0)) if m.any() else np.nan, "n_pairs": int(m.sum())})
        rows.append({"what": "fraction_with_contact", "animal": a, "subset": "all",
                     "value": float(np.mean(c > 0)), "n_pairs": len(c)})
    rows.append({"what": "spearman_l4_vs_adult_contact", "animal": "both", "subset": "all",
                 "value": spearmanr(P["contact_l4"], P["contact_adult"]).statistic, "n_pairs": len(P["dist"])})
    rows.append({"what": "fraction_direct_synapse_j_to_i", "animal": "model mask", "subset": "all",
                 "value": float(P["syn_ji"].mean()), "n_pairs": len(P["dist"])})
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})


def main():
    RESULTS.mkdir(exist_ok=True)
    ids, test, train, mask, contacts, cells, pos = load()
    keep = neuron_set(ids, cells)
    P = pair_table(ids, keep, test, train, mask, contacts, pos)
    rows = run_creamer(P)
    atlas_rows, atlas_counts = run_atlas(contacts, cells, pos)
    rows += atlas_rows
    counts = {d: read_synapse_counts(INPUTS / "aconnectome" / f"{d}.csv") for d in ALL_FOUR}
    weighted_rows, weighted_summary = run_weighted(P, ids, counts)
    rows += weighted_rows
    write_csv(RESULTS / "partial_correlations.csv", rows)
    write_csv(RESULTS / "descriptive.csv", descriptive(P))
    pairs = [{"responding": ids[i], "stimulated": ids[j], "test_stam": t, "train_stam": tr, "distance_um": d,
              "contact_l4_um2": cl, "contact_adult_um2": ca, "synapse_stim_to_resp": int(s1),
              "synapse_resp_to_stim": int(s2)}
             for i, j, t, tr, d, cl, ca, s1, s2 in zip(P["resp"], P["stim"], P["test"], P["train"], P["dist"],
                                                       P["contact_l4"], P["contact_adult"], P["syn_ji"], P["syn_ij"])]
    write_csv(RESULTS / "pairs.csv", pairs)
    prim = {r["animal"]: r for r in rows if r["analysis"] == "primary"}
    summary = {
        "n_neurons_eligible": int(len(keep)), "neurons_eligible": [ids[k] for k in keep],
        "n_neurons_contributing": int(len(np.union1d(P["resp"], P["stim"]))),
        "n_pairs": int(len(P["dist"])), "n_stimulated": int(len(np.unique(P["stim"]))),
        "atlas_S6_neurons": atlas_counts,
        "primary": {a: {k: prim[a][k] for k in ["rho", "lo", "hi", "ravi_0.04_in_ci"]} for a in ANIMALS},
        "verdict": st.verdict(prim["l4"], prim["adult"]),
        "S8_weighted_synapses": weighted_summary,
    }
    json.dump(summary, open(RESULTS / "summary.json", "w"), indent=2)
    print(json.dumps({k: v for k, v in summary.items() if k != "neurons_eligible"}, indent=2))


if __name__ == "__main__":
    main()

"""Q-030 steps 2 and 4: reproduce the headline numbers, then split the connectome-vs-shuffle gap by distance.

Usage: python3 analysis.py   (after inputs.py). Writes results/*.csv and results/summary.json.
"""
import csv
import json
import pickle
import sys
import types
from pathlib import Path

import numpy as np

import stats as st

HERE = Path(__file__).resolve().parent
REPO = HERE / "inputs" / "Creamer_LDS_2026"
RESULTS = HERE / "results"
MODELS = ["connectome_constrained", "shuffled_constrained", "fully_connected"]


def _import_authors_code():
    """Make the authors' modules importable; stub mpi4py if no MPI runtime (not needed for analysis)."""
    try:
        import mpi4py  # noqa: F401
    except ImportError:
        mpi = types.ModuleType("mpi4py")
        mpi.MPI = types.SimpleNamespace(COMM_WORLD=None)
        util = types.ModuleType("mpi4py.util")
        util.pkl5 = None
        sys.modules.update({"mpi4py": mpi, "mpi4py.util": util})
    sys.path.insert(0, str(REPO))
    import lgssm_utilities as ssmu
    import metrics as met
    return ssmu, met


def load(model_dir=REPO / "models", data_dir=REPO / "data"):
    ssmu, met = _import_authors_code()
    models = {m: pickle.load(open(model_dir / f"{m}.pkl", "rb")) for m in MODELS}
    measured = {k: pickle.load(open(data_dir / f"measured_{k}.pkl", "rb")) for k in ["stams", "corr"]}
    ids = [str(c) for c in models["connectome_constrained"].cell_ids]
    for m in models.values():
        assert [str(c) for c in m.cell_ids] == ids
    n = len(ids)
    eye = np.eye(n, dtype=bool)
    for k in measured:
        for split in ["train", "test"]:
            measured[k][split] = measured[k][split].astype(float).copy()
            measured[k][split][eye] = np.nan
    pred = {}
    for name, m in models.items():
        s = ssmu.calculate_stams(m, window=[15, 30])
        c = ssmu.predict_model_corr_coef(m)
        s[eye] = np.nan
        c[eye] = np.nan
        pred[name] = {"stams": s, "corr": c}
    pos = {}
    with open(HERE / "inputs" / "atlas.csv") as f:
        for row in csv.reader(f):
            pos[row[0]] = [float(v) for v in row[1:4]]
    dist = st.distance_matrix([pos[c] for c in ids])
    mask = models["connectome_constrained"].param_props["mask"]["dynamics_weights"][:, :n]
    shuf_mask = models["shuffled_constrained"].param_props["mask"]["dynamics_weights"][:, :n]
    return ids, measured, pred, dist, mask, shuf_mask, met


def reproduction(measured, pred, met):
    rows = []
    for kind in ["stams", "corr"]:
        tt, tt_ci = met.nan_corr(measured[kind]["train"], measured[kind]["test"])
        for name in MODELS:
            r, ci = met.nan_corr(pred[name][kind], measured[kind]["test"])
            rows.append({"metric": kind, "model": name, "r": r, "r_ci_lo": r - ci[0], "r_ci_hi": r + ci[1],
                         "train_test_r": tt, "relative_r": r / tt,
                         "n_pairs": int(np.sum(np.isfinite(pred[name][kind]) & np.isfinite(measured[kind]["test"])))})
    return rows


def by_distance(kind, measured, pred, dist, mask, shuf_mask, n_boot=st.N_BOOT):
    test, train = measured[kind]["test"], measured[kind]["train"]
    conn, shuf, full = (pred[m][kind] for m in MODELS)
    base = np.isfinite(test) & ~np.eye(len(test), dtype=bool)
    bins = st.bin_index(dist)
    cls = st.wiring_classes(mask)
    subsets = [("all", base)]
    subsets += [(f"bin {lab}", base & (bins == k)) for k, lab in enumerate(st.BIN_LABELS)]
    subsets += [("near <10", base & (dist < st.NEAR_MAX)), ("far >=15", base & (dist >= st.FAR_MIN)),
                ("far >=25 (sensitivity)", base & (dist >= 25.0))]
    for c, lab in enumerate(["direct", "two-step", "no path <=2"]):
        subsets.append((f"class {lab}", base & (cls == c)))
        subsets.append((f"class {lab}, near <10", base & (cls == c) & (dist < st.NEAR_MAX)))
        subsets.append((f"class {lab}, far >=15", base & (cls == c) & (dist >= st.FAR_MIN)))
    rows = []
    for name, sub in subsets:
        d, lo, hi, rc, rs, npairs, ncl = st.cluster_bootstrap_diff(conn, shuf, test, sub, n_boot=n_boot)
        df, flo, fhi, _, rf, _, _ = st.cluster_bootstrap_diff(conn, full, test, sub, n_boot=n_boot)
        nc = st.pearson(train[sub], test[sub])
        plo, phi = st.pair_bootstrap_diff(conn, shuf, test, sub, n_boot=min(n_boot, 500))
        rows.append({"metric": kind, "subset": name, "n_pairs": npairs, "n_stimulated": ncl,
                     "r_connectome": rc, "r_shuffled": rs, "r_fully_connected": rf,
                     "delta_conn_minus_shuf": d, "delta_ci_lo": lo, "delta_ci_hi": hi,
                     "delta_pair_boot_lo": plo, "delta_pair_boot_hi": phi,
                     "delta_conn_minus_full": df, "delta_full_ci_lo": flo, "delta_full_ci_hi": fhi,
                     "noise_ceiling_train_test_r": nc,
                     "relative_delta": d / nc if nc and np.isfinite(nc) and nc > 0 else np.nan})
    return rows


def wiring_by_distance(dist, mask, shuf_mask):
    bins = st.bin_index(dist)
    off = ~np.eye(len(dist), dtype=bool)
    out = []
    for k, lab in enumerate(st.BIN_LABELS):
        sel = off & (bins == k)
        out.append({"interval_um": lab, "n_pairs_all_154": int(sel.sum()),
                    "frac_direct_real": float(np.asarray(mask, bool)[sel].mean()),
                    "frac_direct_shuffled": float(np.asarray(shuf_mask, bool)[sel].mean())})
    return out


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})


def main():
    RESULTS.mkdir(exist_ok=True)
    ids, measured, pred, dist, mask, shuf_mask, met = load()
    rep = reproduction(measured, pred, met)
    write_csv(RESULTS / "reproduction.csv", rep)
    dist_rows = by_distance("stams", measured, pred, dist, mask, shuf_mask)
    dist_rows += by_distance("corr", measured, pred, dist, mask, shuf_mask)
    write_csv(RESULTS / "by_distance.csv", dist_rows)
    write_csv(RESULTS / "wiring_by_distance.csv", wiring_by_distance(dist, mask, shuf_mask))
    get = {(r["metric"], r["subset"]): r for r in dist_rows}
    near = get[("stams", "near <10")]
    far = get[("stams", "far >=15")]
    conn_rel = next(r["relative_r"] for r in rep if r["metric"] == "stams" and r["model"] == "connectome_constrained")
    full_rel = next(r["relative_r"] for r in rep if r["metric"] == "stams" and r["model"] == "fully_connected")
    allr = get[("stams", "all")]
    summary = {
        "reproduction": {
            "connectome_relative_stam_r": conn_rel,
            "within_tolerance_0.82_pm_0.01": bool(abs(conn_rel - 0.82) <= 0.01),
            "shuffled_lower_ci_excludes_0": bool(allr["delta_ci_lo"] > 0),
            "fully_connected_within_0.05": bool(abs(full_rel - conn_rel) <= 0.05),
            "fully_connected_minus_connectome": full_rel - conn_rel,
        },
        "near": [near["delta_conn_minus_shuf"], near["delta_ci_lo"], near["delta_ci_hi"]],
        "far": [far["delta_conn_minus_shuf"], far["delta_ci_lo"], far["delta_ci_hi"]],
        "verdict": st.verdict((near["delta_conn_minus_shuf"], near["delta_ci_lo"], near["delta_ci_hi"]),
                              (far["delta_conn_minus_shuf"], far["delta_ci_lo"], far["delta_ci_hi"])),
        "n_neurons": len(ids),
    }
    # Exploratory, not pre-registered: the same split on the earlier (v3, "92%") models.
    ids3, meas3, pred3, dist3, mask3, shuf3, _ = load(HERE / "inputs" / "v3_models", HERE / "inputs" / "v3_data")
    rep3 = reproduction(meas3, pred3, met)
    write_csv(RESULTS / "exploratory_v3_reproduction.csv", rep3)
    rows3 = by_distance("stams", meas3, pred3, dist3, mask3, shuf3)
    write_csv(RESULTS / "exploratory_v3_by_distance.csv", rows3)
    get3 = {r["subset"]: r for r in rows3}
    summary["exploratory_v3_models"] = {
        "n_neurons": len(ids3),
        "connectome_relative_stam_r": next(r["relative_r"] for r in rep3
                                           if r["metric"] == "stams" and r["model"] == "connectome_constrained"),
        "near": [get3["near <10"][k] for k in ("delta_conn_minus_shuf", "delta_ci_lo", "delta_ci_hi")],
        "far": [get3["far >=15"][k] for k in ("delta_conn_minus_shuf", "delta_ci_lo", "delta_ci_hi")],
    }
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2, default=_json) + "\n")
    print(json.dumps(summary, indent=2, default=_json))


def _json(v):
    return bool(v) if isinstance(v, np.bool_) else float(v)


if __name__ == "__main__":
    main()

"""Q-075: does cell-body distance predict spontaneous-activity correlations as well as the signal
propagation atlas does? (Randi et al. 2023, Fig. 6). See PROTOCOL.md.

Usage: python3 analysis.py design   -> design counts only (no spontaneous value is correlated with a predictor)
       python3 analysis.py          -> results/*.csv, results/summary.json
"""
import csv
import json
import sys
from pathlib import Path

import h5py
import numpy as np

from scipy.stats import rankdata

import stats as st

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
RESULTS = HERE / "results"
RECORDINGS = (0, 1)


def load_recordings(kind="spont_data"):
    out = []
    for d in RECORDINGS:
        folder = INPUTS / "spont" / kind
        traces = np.loadtxt(folder / f"{d}_gcamp.txt")
        labels = [l.strip() for l in (folder.parent / "spont_data" / f"{d}_labels.txt").read_text().split("\n")]
        out.append((traces, labels[:traces.shape[1]]))
    return out


def load_atlas():
    """ids (300), q, observed, kernel parameter arrays, synapse counts chem + gap ([i, j] = from j to i)."""
    with h5py.File(INPUTS / "funatlas.h5") as f:
        ids = [n.decode() for n in f["neuron_ids"][:]]
        q = f["wt"]["q"][:]
        kernels = f["wt"]["kernels"][:]
    with h5py.File(INPUTS / "aconnectome_default.h5") as f:
        syn = f["chem"][:] + f["gap"][:]
    observed = np.array([[len(kernels[i, j]) > 0 for j in range(len(ids))] for i in range(len(ids))])
    return ids, q, observed, kernels, syn


def load_positions(ids):
    pos = {}
    with open(INPUTS / "atlas.csv") as f:
        for r in csv.reader(f):
            pos[r[0]] = [float(v) for v in r[1:4]]
    P = np.array([pos.get(n, [np.nan] * 3) for n in ids])
    return np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))


def driver_matrices(kernels, q):
    R = st.responses(kernels, q)
    N = R.shape[0]
    D = np.full((N, N, N), np.nan)
    for j in range(N):
        if (~np.isnan(R[:, j, 0])).sum() >= 2:
            D[j] = st.driver_corr(R, j)
    return D


def frames(S, dist, K):
    """Unordered pairs a < b. Frame A: spontaneous correlation and distance known. Frame K: also the
    all-driven kernel-derived correlation."""
    a, b = np.triu_indices(S.shape[0], 1)
    mA = ~np.isnan(S[a, b]) & ~np.isnan(dist[a, b])
    mK = mA & ~np.isnan(K[a, b])
    return a, b, mA, mK


AUTHORS_NPZ = HERE / "authors_code" / "authors_ck.npz"


def kernel_sources(ids, q, observed, kernels):
    """{name: (D, observed)}. 'authors_code': per-driver matrices made by the authors' own functions from their
    archive (authors_code/authors_kernels.py; not redistributed on the site). 'package': our evaluation of the
    average kernels stored in wormneuroatlas. The first key is the one the main rows use."""
    out = {}
    if AUTHORS_NPZ.exists():
        z = np.load(AUTHORS_NPZ)
        assert [str(x) for x in z["ids"]] == ids
        out["authors_code"] = (z["D"].astype(float), z["occ3"] > 0)
    out["package"] = (driver_matrices(kernels, q), observed)
    return out


def design():
    ids, q, observed, kernels, syn = load_atlas()
    recs = load_recordings()
    S = st.spont_matrix(recs, ids)
    dist = load_positions(ids)
    for d, (traces, labels) in zip(RECORDINGS, recs):
        named = [l for l in labels if l]
        print(f"recording {d}: {traces.shape}, labelled {len(named)}, in atlas ids {len({l for l in named if l in ids})},",
              "not in ids:", sorted({l for l in named if l not in ids}),
              "duplicates:", sorted({l for l in named if named.count(l) > 1}))
    for source, (D, obs) in kernel_sources(ids, q, observed, kernels).items():
        K = st.kernel_corr(D, range(len(ids)), q, obs)
        a, b, mA, mK = frames(S, dist, K)
        for name, m in (("A", mA), ("K", mK)):
            iv = st.interval_index(dist[a[m], b[m]])
            neurons = set(a[m]) | set(b[m])
            print(f"kernels {source}, frame {name}: {m.sum()} pairs, {len(neurons)} neurons;",
                  {st.LABELS[k]: int((iv == k).sum()) for k in range(3)},
                  "synapse > 0:", int(((syn + syn.T)[a[m], b[m]] > 0).sum()))
        print(f"kernels {source}: drivers with a correlation matrix:", int((~np.isnan(D).all((1, 2))).sum()),
              "| pairs observed:", int(obs.sum()), "| q <= 0.05:", int((q <= st.Q_TH).sum()))


AUTHORS = {"synapse_count": 0.02, "kernels_all_driven": 0.21, "kernels_top6": 0.61}  # plotting script, pumpprobe 1dbc5e0


def reproduce(S, syn, D, q, observed):
    """Authors' statistic: Pearson over ordered off-diagonal pairs where S and the predictor exist."""
    N = S.shape[0]
    base = ~np.eye(N, dtype=bool) & ~np.isnan(S)
    scores = st.driver_scores(D, S, q, observed)
    out = {"synapse_count": (st.pearson(S[base], syn[base]), int(base.sum()))}
    for name, drivers in (("kernels_all_driven", range(N)), ("kernels_top6", st.top_drivers(scores, 6)),
                          ("kernels_top9", st.top_drivers(scores, 9))):
        K = st.kernel_corr(D, drivers, q, observed)
        m = base & ~np.isnan(K)
        out[name] = (st.pearson(S[m], K[m]), int(m.sum()))
    return out, scores


def pair_table(S, dist, syn, D, q, observed, scores):
    """Columns over the unordered pairs of frame A (see PROTOCOL.md section 4)."""
    N = S.shape[0]
    K_all = st.kernel_corr(D, range(N), q, observed)
    a, b, mA, mK = frames(S, dist, K_all)
    a, b, inK = a[mA], b[mA], mK[mA]
    T = {"a": a, "b": b, "inK": inK, "S": S[a, b], "dist": dist[a, b], "iv": st.interval_index(dist[a, b]),
         "syn": ((syn + syn.T) / 2)[a, b], "atlas_all": K_all[a, b]}
    top = st.top_drivers(scores, st.TOP_N)
    T["atlas_top6_in"] = st.kernel_corr(D, top, q, observed)[a, b]
    folds = st.neuron_folds(set(a) | set(b))
    T["atlas_top6_cv"], cv_drivers = st.cv_top_drivers(D, S, q, observed, folds, a, b)
    T["dist_cv_A"] = st.cv_spline(T["S"], T["dist"], a, b, folds, np.percentile(T["dist"], st.KNOTS4))
    kK = np.percentile(T["dist"][inK], st.KNOTS4)
    T["dist_cv_K"] = np.full(len(a), np.nan)
    T["dist_cv_K"][inK] = st.cv_spline(T["S"][inK], T["dist"][inK], a[inK], b[inK], folds, kK)
    return T, {"top6_in_sample": top, "top6_cv_by_fold": cv_drivers, "folds": folds}


def rank(x):
    return rankdata(x)


def stat_block(T, m, dist_cv, atlas=None, prefix=""):
    """Statistics on the pairs m (boolean over the table). Returns {name: f(w)}; w = weights over the table."""
    S, d = T["S"][m], T["dist"][m]
    rS, rnd, rsyn = rank(S), rank(-d), rank(T["syn"][m])
    dc, syn = T[dist_cv][m], T["syn"][m]
    rdc = rank(dc)
    f = {"r_dist_spline_cv": lambda w: st.pearson(S, dc, w[m]),
         "rho_dist_spline_cv": lambda w: st.pearson(rS, rdc, w[m]),
         "r_minus_dist": lambda w: st.pearson(S, -d, w[m]),
         "rho_minus_dist": lambda w: st.pearson(rS, rnd, w[m]),
         "r_synapse": lambda w: st.pearson(S, syn, w[m]),
         "rho_synapse": lambda w: st.pearson(rS, rsyn, w[m])}
    if atlas is not None:
        A = T[atlas][m]
        rA = rank(A)
        knots = np.percentile(d, st.KNOTS4 if prefix == "all" else [10, 50, 90])
        X = st.design(d, knots)
        f.update({
            "r_atlas": lambda w: st.pearson(S, A, w[m]),
            "rho_atlas": lambda w: st.pearson(rS, rA, w[m]),
            "delta_r_atlas_minus_dist": lambda w: st.pearson(S, A, w[m]) - st.pearson(S, dc, w[m]),
            "delta_rho_atlas_minus_dist": lambda w: st.pearson(rS, rA, w[m]) - st.pearson(rS, rnd, w[m]),
            "delta_r_atlas_minus_synapse": lambda w: st.pearson(S, A, w[m]) - st.pearson(S, syn, w[m]),
            "partial_rank_atlas_given_dist": lambda w: st.partial(rS, rA, X, w[m]),
            "partial_pearson_atlas_given_dist": lambda w: st.partial(S, A, X, w[m])})
    return f


SUBSETS = [("all", None), ("near", 0), ("middle", 1), ("far", 2)]


def run_frame(T, frame, atlas, n_boot):
    """All statistics of one frame/atlas variant, with node-bootstrap intervals. Returns rows."""
    base = T["inK"] if frame == "K" else np.ones(len(T["a"]), bool)
    if atlas is not None:
        base = base & ~np.isnan(T[atlas])
    dist_cv = "dist_cv_K" if frame == "K" else "dist_cv_A"
    fns, meta = {}, {}
    for label, k in SUBSETS:
        m = base if k is None else base & (T["iv"] == k)
        if m.sum() < 5:
            continue
        for name, fn in stat_block(T, m, dist_cv, atlas, label).items():
            fns[(label, name)] = fn
            meta[(label, name)] = (int(m.sum()), len(set(T["a"][m]) | set(T["b"][m])))
    frame_m = T["inK"] if frame == "K" else np.ones(len(T["a"]), bool)
    neurons = set(T["a"][frame_m]) | set(T["b"][frame_m])
    ones = np.ones(len(T["a"]))
    ci = st.bootstrap(fns, T["a"], T["b"], neurons, n_boot) if n_boot else {k: (np.nan, np.nan, 0) for k in fns}
    return [{"frame": frame, "atlas_predictor": atlas or "", "subset": k[0], "statistic": k[1],
             "value": fns[k](ones), "lo": ci[k][0], "hi": ci[k][1], "n_pairs": meta[k][0], "n_neurons": meta[k][1],
             "n_valid_resamples": ci[k][2]}
            for k in fns]


def get(rows, frame, atlas, subset, statistic):
    r = [x for x in rows if (x["frame"], x["atlas_predictor"], x["subset"], x["statistic"]) ==
         (frame, atlas, subset, statistic)]
    return r[0] if len(r) == 1 else None


def verdict_for(rows, atlas):
    d_all = get(rows, "K", atlas, "all", "delta_r_atlas_minus_dist")
    d_far = get(rows, "K", atlas, "far", "delta_r_atlas_minus_dist")
    far = (d_far["lo"], d_far["hi"]) if d_far else (np.nan, np.nan)
    return st.verdict((d_all["lo"], d_all["hi"]), far)


def analyse(S, dist, syn, D, q, observed, n_boot=st.N_BOOT, variants=("atlas_all", "atlas_top6_in", "atlas_top6_cv")):
    scores = st.driver_scores(D, S, q, observed)
    T, info = pair_table(S, dist, syn, D, q, observed, scores)
    rows = run_frame(T, "A", None, n_boot)
    for v in variants:
        rows += run_frame(T, "K", v, n_boot)
    return T, info, rows


def primary_only(S, dist, syn, D, q, observed, n_boot, no_synapse=False, q_final=None):
    """Primary delta (atlas all driven minus distance spline CV, frame K) for a sensitivity variant. Folds and
    frames are built exactly as for the main rows (pair_table)."""
    T, _ = pair_table(S, dist, syn, D, q, observed, st.driver_scores(D, S, q, observed))
    if q_final is not None:  # stricter final mask; frame, folds and the distance curve stay those of the main rows
        strict = st.kernel_corr(D, range(S.shape[0]), q_final, observed)[T["a"], T["b"]]
        T["atlas_all"] = np.where(np.isnan(strict), np.nan, T["atlas_all"])
    if no_synapse:
        T["atlas_all"] = np.where(T["syn"] == 0, T["atlas_all"], np.nan)
    rows = run_frame(T, "K", "atlas_all", n_boot)
    return [r for r in rows if r["statistic"] in PRIMARY_KEEP and r["subset"] in ("all", "far")]


def fold_sensitivity(S, dist, syn, D, q, observed, seeds=range(200)):
    """Not pre-registered (added after the first run): how much the cross-validated distance spline depends on
    how the neurons are dealt into folds. One row per seed."""
    K_all = st.kernel_corr(D, range(S.shape[0]), q, observed)
    a, b, mA, mK = frames(S, dist, K_all)
    a, b, inK = a[mA], b[mA], mK[mA]
    y, d, atlas = S[a, b], dist[a, b], K_all[a, b]
    kA, kK = np.percentile(d, st.KNOTS4), np.percentile(d[inK], st.KNOTS4)
    rows = []
    for seed in seeds:
        folds = st.neuron_folds(set(a) | set(b), seed=seed)
        pA = st.cv_spline(y, d, a, b, folds, kA)
        pK = st.cv_spline(y[inK], d[inK], a[inK], b[inK], folds, kK)
        rK = st.pearson(y[inK], pK)
        rows.append({"fold_seed": seed, "r_dist_spline_cv_frame_A": st.pearson(y, pA), "r_dist_spline_cv_frame_K": rK,
                     "delta_r_atlas_minus_dist_frame_K": st.pearson(y[inK], atlas[inK]) - rK})
    return rows


def write_csv(path, rows, cols):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: (f"{r[c]:.6f}" if isinstance(r[c], float) else r[c]) for c in cols})


COLS = ["frame", "atlas_predictor", "subset", "statistic", "value", "lo", "hi", "n_pairs", "n_neurons",
        "n_valid_resamples"]
PRIMARY_KEEP = ("delta_r_atlas_minus_dist", "r_atlas", "r_dist_spline_cv")


def main(n_boot=st.N_BOOT):
    ids, q, observed, kernels, syn = load_atlas()
    dist = load_positions(ids)
    sources = kernel_sources(ids, q, observed, kernels)
    main_source = next(iter(sources))
    out_dir = RESULTS if main_source == "authors_code" else HERE / "results_package_kernels"
    out_dir.mkdir(exist_ok=True)
    if main_source != "authors_code":
        print("authors_code/authors_ck.npz not found: using the kernels stored in wormneuroatlas. The published main\n"
              "rows use the kernels built with the authors' code (authors_code/README.md); compare this run with\n"
              "results/comparison_package_kernels.csv. Writing to", out_dir.name)
    recs, recs_raw = load_recordings(), load_recordings("spont_data_raw")
    S = {"mean": st.spont_matrix(recs, ids), "as_written": st.spont_matrix(recs, ids, as_written=True),
         "raw_traces": st.spont_matrix(recs_raw, ids), "recording_171720_only": st.spont_matrix(recs[:1], ids),
         "recording_140320_only": st.spont_matrix(recs[1:], ids)}

    # 1. reproduction (PROTOCOL.md section 3 and the amendments of 2026-12-08)
    rep_rows, gate = [], {}
    for source, (D, obs) in sources.items():
        for variant in ("mean", "as_written", "recording_171720_only", "recording_140320_only"):
            rep, _ = reproduce(S[variant], syn, D, q, obs)
            ok = all(st.reproduced(rep[k][0], AUTHORS[k]) for k in ("synapse_count", "kernels_all_driven"))
            gate[f"{source}/{variant}"] = ok
            for name, (r, n) in rep.items():
                theirs = AUTHORS.get(name)
                rep_rows.append({"kernels": source, "S": variant, "predictor": name, "ours": float(r),
                                 "authors": theirs if theirs is not None else "",
                                 "within_0.05": st.reproduced(r, theirs) if theirs is not None else "",
                                 "n_ordered_pairs": n, "gate_passed": ok})
    write_csv(out_dir / "reproduction.csv", rep_rows,
              ["kernels", "S", "predictor", "ours", "authors", "within_0.05", "n_ordered_pairs", "gate_passed"])
    summary = {"kernels_of_main_rows": main_source, "gate_passed": gate, "bootstrap_resamples": n_boot, "seed": st.SEED}
    # Gate as amended on 2026-12-08 (PROTOCOL.md, "Changes after the commit"): passed if any listed configuration
    # reproduces synapse counts and kernels all driven within the tolerance. Without authors_ck.npz no configuration
    # passes (the first run stopped there); that run is only a replay of the published sensitivity rows.
    summary["gate_rule"] = "amended 2026-12-08: any listed configuration within 0.05 on synapse counts and kernels all driven"
    summary["gate_passed_any"] = any(gate.values())
    if main_source == "package":
        summary["note"] = ("package kernels only: the reproduction gate is not passed with these kernels; this run "
                           "replays the published sensitivity analysis (results/comparison_package_kernels.csv)")
    elif not any(v for k, v in gate.items() if k.startswith(main_source + "/") and k.endswith(("/mean", "/as_written"))):
        # the new rows use both recordings and the main kernel source; they are computed only if that
        # configuration (with the mean S or with S as written) is among those that passed
        summary["verdict"] = "kill criterion (c): authors' numbers not reproduced within tolerance; no new rows"
        (out_dir / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
        print(json.dumps(summary, indent=1))
        return
    D, obs = sources[main_source]

    # 2. new rows (section 4) on the mean S; the same table with S as written (amendment)
    T, info, rows = analyse(S["mean"], dist, syn, D, q, obs, n_boot)
    write_csv(out_dir / "comparison.csv", rows, COLS)
    _, info_w, rows_w = analyse(S["as_written"], dist, syn, D, q, obs, n_boot)
    write_csv(out_dir / "comparison_as_written.csv", rows_w, COLS)
    rows_p = None
    if main_source == "authors_code":
        _, _, rows_p = analyse(S["mean"], dist, syn, sources["package"][0], q, sources["package"][1], n_boot)
        write_csv(out_dir / "comparison_package_kernels.csv", rows_p, COLS)

    # 3. sensitivity of the primary comparison (section 5)
    sens = []
    for label in ("raw_traces", "as_written", "recording_171720_only"):
        sens += [{"variant": label, **r} for r in primary_only(S[label], dist, syn, D, q, obs, n_boot)]
    sens += [{"variant": "pairs_without_synapse", **r}
             for r in primary_only(S["mean"], dist, syn, D, q, obs, n_boot, no_synapse=True)]
    # not pre-registered (added after the independent check): the authors' mask `q > 0.05` keeps pairs whose
    # q-value is missing; here a pair needs a finite q <= 0.05 in at least one direction
    q_finite = np.where(np.isnan(q), 1.0, q)
    sens += [{"variant": "posthoc_finite_q_only", **r}
             for r in primary_only(S["mean"], dist, syn, D, q, obs, n_boot, q_final=q_finite)]
    if rows_p is not None:
        sens += [{"variant": "package_kernels", **r} for r in rows_p
                 if r["atlas_predictor"] == "atlas_all" and r["statistic"] in PRIMARY_KEEP and r["subset"] in ("all", "far")]
    write_csv(out_dir / "sensitivity.csv", sens, ["variant"] + COLS)

    # 3b. not pre-registered: dependence of the cross-validated spline on the fold assignment
    fs = fold_sensitivity(S["mean"], dist, syn, D, q, obs)
    write_csv(out_dir / "fold_sensitivity.csv", fs, list(fs[0]))
    summary["fold_sensitivity_posthoc"] = {
        k: {"median": float(np.median([r[k] for r in fs])), "p2.5": float(np.percentile([r[k] for r in fs], 2.5)),
            "p97.5": float(np.percentile([r[k] for r in fs], 97.5)), "min": float(min(r[k] for r in fs)),
            "max": float(max(r[k] for r in fs))} for k in list(fs[0])[1:]}

    # 4. pair list without values (the sources carry no licence that lets us redistribute them)
    with open(out_dir / "pairs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["neuron_a", "neuron_b", "atlas_distance_um", "interval", "in_frame_K", "has_top6_in_sample", "has_top6_cv"])
        for k in range(len(T["a"])):
            w.writerow([ids[T["a"][k]], ids[T["b"][k]], f"{T['dist'][k]:.3f}", st.LABELS[T["iv"][k]], int(T["inK"][k]),
                        int(T["inK"][k] and not np.isnan(T["atlas_top6_in"][k])),
                        int(T["inK"][k] and not np.isnan(T["atlas_top6_cv"][k]))])

    name = lambda xs: [ids[x] for x in xs]  # noqa: E731
    deltas = lambda rs, atlas: {s: get(rs, "K", atlas, s, "delta_r_atlas_minus_dist")  # noqa: E731
                                for s in ("all", "near", "middle", "far")}
    summary.update({
        "frame_A": {"pairs": int(len(T["a"])), "neurons": len(set(T["a"]) | set(T["b"]))},
        "frame_K": {"pairs": int(T["inK"].sum()), "neurons": len(set(T["a"][T["inK"]]) | set(T["b"][T["inK"]]))},
        "top6_in_sample": name(info["top6_in_sample"]),
        "top6_cv_by_fold": [name(x) for x in info["top6_cv_by_fold"]],
        "top6_in_sample_S_as_written": name(info_w["top6_in_sample"]),
        "verdict_primary_atlas_all_driven": verdict_for(rows, "atlas_all"),
        "verdict_second_reading_atlas_top6_cv": verdict_for(rows, "atlas_top6_cv"),
        "verdict_S_as_written_atlas_all_driven": verdict_for(rows_w, "atlas_all"),
        "verdict_S_as_written_atlas_top6_cv": verdict_for(rows_w, "atlas_top6_cv"),
        "primary": deltas(rows, "atlas_all"), "second_reading": deltas(rows, "atlas_top6_cv"),
    })
    if rows_p is not None:
        summary["verdict_package_kernels_atlas_all_driven"] = verdict_for(rows_p, "atlas_all")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1, default=float) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k.startswith("verdict") or k in ("frame_A", "frame_K")}, indent=1))


if __name__ == "__main__":
    if sys.argv[1:] == ["design"]:
        design()
    else:
        main()

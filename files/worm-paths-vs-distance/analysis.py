"""Q-077 analysis (PROTOCOL.md sections 3-6). Usage: python3 analysis.py  -> results/*.csv, results/summary.json

Step 1 reproduces the three AUCs of Sale & Richardson; if one is outside +-0.01 the run stops (kill criterion b).
Step 2 computes the distance rows, the verdict and the secondary runs.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import data
import stats as st

HERE = Path(__file__).resolve().parent
INP = HERE / "inputs"
RES = HERE / "results"
TOL = 0.01
PAPER = {"auc_direct_all": 0.562, "auc_path_all": 0.637, "auc_path_unsyn": 0.603,
         "auc_class_all": 0.638, "auc_class_unsyn": 0.605,
         "n_pairs": 28989, "n_responses": 1098, "n_unsyn": 26537, "n_responses_unsyn": 874}


def load():
    A, nodes = data.load_connectome(INP / "herm_full_edgelist.csv")
    cls, class_names = data.load_classes(INP / "cells.json", nodes)
    O = data.observation_counts(INP / "exported_data", nodes)
    H, n_released = data.load_hits(INP / "randi_funconn_wildty.json", nodes)
    s, r = np.nonzero(O)
    R = st.path_operator(A)
    RC = st.class_level_operator(A, cls)
    return dict(nodes=nodes, n_classes=len(class_names), n_released=n_released, n_released_matched=int(H.sum()),
                s=s, r=r, y=H[s, r], direct=A[s, r], path=R[s, r], cpath=RC[s, r], obs=O[s, r], scls=cls[s],
                pos={"skuhersky": data.load_positions(INP / "atlas.csv", nodes),
                     "openworm": data.load_positions(INP / "openworm_soma.csv", nodes)})


def reproduction(D):
    un = D["direct"] == 0
    got = {"auc_direct_all": st.auc(D["y"], D["direct"]), "auc_path_all": st.auc(D["y"], D["path"]),
           "auc_path_unsyn": st.auc(D["y"][un], D["path"][un]),
           "auc_class_all": st.auc(D["y"], D["cpath"]), "auc_class_unsyn": st.auc(D["y"][un], D["cpath"][un]),
           "n_pairs": int(D["y"].size), "n_responses": int(D["y"].sum()),
           "n_unsyn": int(un.sum()), "n_responses_unsyn": int(D["y"][un].sum())}
    rows = []
    for k, paper in PAPER.items():
        diff = got[k] - paper
        ok = abs(diff) <= TOL if k.startswith("auc") else diff == 0
        rows.append(dict(quantity=k, paper=paper, ours=round(got[k], 4) if k.startswith("auc") else got[k],
                         difference=round(diff, 4), within_tolerance=bool(ok)))
    main_ok = all(row["within_tolerance"] for row in rows
                  if row["quantity"] in ("auc_direct_all", "auc_path_all", "auc_path_unsyn"))
    class_ok = all(row["within_tolerance"] for row in rows if row["quantity"].startswith("auc_class"))
    return rows, main_ok, class_ok


def run(D, d, label, op="path", near_max=st.NEAR_MAX, far_min=st.FAR_MIN, n_strata=st.N_STRATA,
        keep=None, with_models=True):
    """All section-4 quantities for one distance vector and one operator; returns (rows, key table)."""
    keep = np.ones(d.size, bool) if keep is None else keep
    y, direct, score, obs, scls = (D[k][keep] for k in ("y", "direct", op, "obs", "scls"))
    d = d[keep]
    un = direct == 0
    zone = st.zone_index(d, near_max, far_min)
    strata = st.distance_strata(d, n_strata, near_max, far_min)
    ostrata = obs.astype(int)
    oof = {}
    if with_models:
        folds = st.group_folds(scls)
        ld, z, lo = np.log1p(d), st.normal_scores(score), np.log(obs)
        oof = {"M_d": st.oof_logistic(y, [ld], [], folds), "M_p": st.oof_logistic(y, [], [z], folds),
               "M_dp": st.oof_logistic(y, [ld], [z], folds),
               "M_do": st.oof_logistic(y, [ld], [lo], folds), "M_dop": st.oof_logistic(y, [ld], [z, lo], folds)}

    subsets = {"all": np.ones(y.size, bool), "unsyn": un}

    def stats_for(idx):
        sel = slice(None) if idx is None else idx
        yy, dd, pp, ww, zz, ss, oo, uu = (v[sel] for v in (y, d, score, direct, zone, strata, ostrata, un))
        out = {}
        for sname, base in (("all", np.ones(yy.size, bool)), ("unsyn", uu)):
            for zname, zmask in (("allzones", np.ones(yy.size, bool)), ("near", zz == 0), ("mid", zz == 1),
                                 ("far", zz == 2)):
                m = base & zmask
                pre = f"{sname}|{zname}|"
                out[pre + "auc_path"] = st.auc(yy[m], pp[m])
                out[pre + "auc_dist"] = st.auc(yy[m], -dd[m])
                out[pre + "auc_direct"] = st.auc(yy[m], ww[m])
                out[pre + "path_minus_dist"] = out[pre + "auc_path"] - out[pre + "auc_dist"]
                out[pre + "strat_path"] = st.stratified_auc(yy[m], pp[m], ss[m])
                out[pre + "strat_path_minus_half"] = out[pre + "strat_path"] - 0.5
                out[pre + "response_rate"] = float(yy[m].mean()) if m.any() else np.nan
            out[f"{sname}|near_minus_far|strat_path"] = (out[f"{sname}|near|strat_path"]
                                                         - out[f"{sname}|far|strat_path"])
            out[f"{sname}|allzones|auc_path_within_obs"] = st.stratified_auc(yy[base], pp[base], oo[base])
            out[f"{sname}|allzones|auc_dist_within_obs"] = st.stratified_auc(yy[base], -dd[base], oo[base])
        for name, pred in oof.items():
            out[f"model|{name}|auc"] = st.auc(yy, pred[sel])
        if oof:
            out["model|INC|path_added_to_distance"] = out["model|M_dp|auc"] - out["model|M_d|auc"]
            out["model|INC|distance_added_to_path"] = out["model|M_dp|auc"] - out["model|M_p|auc"]
            out["model|INC|path_added_to_distance_and_obs"] = out["model|M_dop|auc"] - out["model|M_do|auc"]
        return out

    table = st.bootstrap_table(stats_for, scls)
    counts = {}
    for sname, base in subsets.items():
        for zname, zmask in (("allzones", np.ones(y.size, bool)), ("near", zone == 0), ("mid", zone == 1),
                             ("far", zone == 2)):
            m = base & zmask
            counts[f"{sname}|{zname}"] = (int(m.sum()), int(y[m].sum()))
    rows = []
    for key, (est, lo, hi) in table.items():
        a, b, c = key.split("|")
        n_pairs, n_resp = counts.get(f"{a}|{b}", (int(y.size), int(y.sum())) if a == "model" else ("", ""))
        rows.append(dict(run=label, operator=op, subset=a, zone_or_model=b, quantity=c, estimate=round(est, 4),
                         ci_lo=round(lo, 4), ci_hi=round(hi, 4), n_pairs=n_pairs, n_responses=n_resp))
    return rows, table


def _run_spec(args):
    D, label, kw = args
    kw = dict(kw)
    rows, table = run(D, kw.pop("d"), label, **kw)
    return label, rows, table


def stratum_rows(D, d):
    """Response rate and AUCs per fine distance stratum (section 6, item 6)."""
    strata = st.distance_strata(d)
    rows = []
    for c in np.unique(strata):
        m = strata == c
        rows.append(dict(stratum=int(c), zone=st.ZONES[int(c) % 3], d_min=round(float(d[m].min()), 2),
                         d_max=round(float(d[m].max()), 2), n_pairs=int(m.sum()), n_responses=int(D["y"][m].sum()),
                         response_rate=round(float(D["y"][m].mean()), 4),
                         share_with_direct_synapse=round(float((D["direct"][m] > 0).mean()), 4),
                         auc_path=round(st.auc(D["y"][m], D["path"][m]), 4),
                         mean_obs=round(float(D["obs"][m].mean()), 2)))
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    RES.mkdir(exist_ok=True)
    D = load()
    rep, main_ok, class_ok = reproduction(D)
    write_csv(RES / "reproduction.csv", rep)
    for row in rep:
        print(row, flush=True)
    summary = {"reproduced": main_ok, "class_level_reproduced": class_ok, "n_nodes": len(D["nodes"]),
               "n_classes": D["n_classes"], "released_rows": D["n_released"],
               "released_rows_matched_to_nodes": D["n_released_matched"],
               "n_boot": st.N_BOOT, "seed": st.SEED}
    if not main_ok:
        summary["verdict"] = "kill criterion (b): the paper's numbers are not reproduced within 0.01"
        (RES / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
        sys.exit("reproduction failed: " + summary["verdict"])

    d_sk = st.pair_distance(D["pos"]["skuhersky"], D["s"], D["r"])
    d_ow = st.pair_distance(D["pos"]["openworm"], D["s"], D["r"])
    specs = [("primary", dict(d=d_sk)),
             ("openworm_positions", dict(d=d_ow)),
             ("head_only_le_200um", dict(d=d_sk, keep=d_sk <= 200.0)),
             ("far_ge_25um", dict(d=d_sk, far_min=25.0, with_models=False)),
             ("strata_50", dict(d=d_sk, n_strata=50, with_models=False))]
    if class_ok:
        specs.append(("class_level_operator", dict(d=d_sk, op="cpath")))
    # the runs are independent and each seeds its own generator, so running them in parallel
    # processes gives the same numbers as running them one after another
    with ProcessPoolExecutor(max_workers=len(specs)) as pool:
        results = list(pool.map(_run_spec, [(D, label, kw) for label, kw in specs]))
    _, rows, T = results[0]
    ci = lambda k: T[k]                                                    # noqa: E731
    verdict = st.verdict(ci("all|allzones|path_minus_dist"), ci("model|INC|path_added_to_distance"),
                         ci("all|near|strat_path_minus_half"), ci("all|far|strat_path_minus_half"),
                         ci("all|near_minus_far|strat_path"))
    all_rows = list(rows)
    secondary = {}
    for label, r2, T2 in results[1:]:
        all_rows += r2
        secondary[label] = T2
    write_csv(RES / "by_distance.csv", all_rows)
    write_csv(RES / "strata.csv", stratum_rows(D, d_sk))

    pick = ["all|allzones|auc_path", "all|allzones|auc_dist", "all|allzones|auc_direct",
            "all|allzones|path_minus_dist", "unsyn|allzones|auc_path", "unsyn|allzones|auc_dist",
            "unsyn|allzones|path_minus_dist", "all|allzones|strat_path", "unsyn|allzones|strat_path",
            "all|near|strat_path", "all|mid|strat_path", "all|far|strat_path", "all|near_minus_far|strat_path",
            "unsyn|near|strat_path", "unsyn|far|strat_path",
            "model|M_d|auc", "model|M_p|auc", "model|M_dp|auc", "model|INC|path_added_to_distance",
            "model|INC|distance_added_to_path", "model|INC|path_added_to_distance_and_obs",
            "all|allzones|auc_path_within_obs", "all|allzones|auc_dist_within_obs"]
    summary.update({
        "verdict": verdict,
        "primary": {k: [round(v, 4) for v in T[k]] for k in pick},
        "secondary": {lab: {k: [round(v, 4) for v in t[k]] for k in pick if k in t} for lab, t in secondary.items()},
        "spearman_distance_vs_observation_count": round(float(spearmanr(d_sk, D["obs"]).statistic), 4),
        "spearman_distance_vs_path_operator": round(float(spearmanr(d_sk, D["path"]).statistic), 4),
        "spearman_skuhersky_vs_openworm_distance": round(float(spearmanr(d_sk, d_ow).statistic), 4),
        "auc_observation_count": round(st.auc(D["y"], D["obs"]), 4),
        "pairs_over_200um": int((d_sk > 200).sum()),
    })
    (RES / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

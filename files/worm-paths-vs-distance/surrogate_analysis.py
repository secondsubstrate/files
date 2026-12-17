"""Follow-up of Q-077 (PROTOCOL.md, Addendum A): the path operator on surrogate connectomes.
Usage: python3 surrogate_analysis.py -> results/surrogates.csv, results/surrogate_draws.csv, results/surrogate_summary.json
"""
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import analysis
import stats as st
import surrogates as sg

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
SEED = 20261209
N_SURR = 1000
N_BANDS = 20
# (label, null, positions used to build the surrogate, number of bands)
RUNS = [("main", "S1", "skuhersky", 20), ("main", "S2", "skuhersky", 20), ("main", "S0", "skuhersky", 20),
        ("bands50", "S1", "skuhersky", 50), ("bands50", "S2", "skuhersky", 50),
        ("openworm", "S1", "openworm", 20), ("openworm", "S2", "openworm", 20)]
NULL_NAME = {"S1": "distance only", "S2": "distance and degrees", "S0": "degrees only"}
_G = {}


def _init():
    D = analysis.load()
    import data
    A, nodes = data.load_connectome(analysis.INP / "herm_full_edgelist.csv")
    d = st.pair_distance(D["pos"]["skuhersky"], D["s"], D["r"])
    _G.update(D=D, A=A, strata=st.distance_strata(d))


def stats_of(S):
    D = _G["D"]
    R = st.path_operator(S)[D["s"], D["r"]]
    return dict(auc_path=st.auc(D["y"], R), strat_path=st.stratified_auc(D["y"], R, _G["strata"]),
                auc_direct=st.auc(D["y"], S[D["s"], D["r"]]),
                spearman_with_real_operator=float(spearmanr(R, D["path"])[0]))


def _one(args):
    run_index, null, positions, n_bands, k = args
    if not _G:
        _init()
    rng = np.random.default_rng([SEED, run_index, k])
    B = sg.band_matrix(_G["D"]["pos"][positions], n_bands)
    if null == "S1":
        S, info = sg.permute_within_bands(_G["A"], B, rng), {}
    else:
        S, info = sg.swap_edges(_G["A"], B, rng, keep_bands=(null == "S2"))
    out = stats_of(S)
    out.update(info)
    return out


def verdict(real, summary):
    """Addendum A, section A4; first rule that holds. summary[null][quantity] = dict(hi=97.5th percentile, ...)."""
    if real["auc_path"] <= summary["S1"]["auc_path"]["hi"]:
        return "a wiring diagram that keeps only the dependence on distance predicts as well as the real one"
    if real["auc_path"] <= summary["S2"]["auc_path"]["hi"]:
        return "distance and the neurons' numbers of connections account for the operator's prediction"
    if real["strat_path"] > summary["S2"]["strat_path"]["hi"]:
        return "the specific wiring adds to the prediction beyond distance and degrees"
    return "the specific wiring raises the overall AUC but not the AUC within distance bands"


def summarise(real, draws):
    out = {}
    for q in ("auc_path", "strat_path", "auc_direct", "spearman_with_real_operator"):
        v = np.array([dr[q] for dr in draws], float)
        row = dict(mean=float(v.mean()), lo=float(np.percentile(v, 2.5)), hi=float(np.percentile(v, 97.5)),
                   min=float(v.min()), max=float(v.max()))
        if q in real:
            row["real"] = real[q]
            row["p_upper"] = float((1 + (v >= real[q]).sum()) / (v.size + 1))
            if q != "auc_direct":
                row["share_of_real_above_half"] = float((v.mean() - 0.5) / (real[q] - 0.5))
        out[q] = row
    for q in ("accepted_swaps", "share_of_connections_moved"):
        if q in draws[0]:
            out[q] = dict(mean=float(np.mean([dr[q] for dr in draws])), min=float(np.min([dr[q] for dr in draws])))
    return out


def main():
    _init()
    real = stats_of(_G["A"])
    real.pop("spearman_with_real_operator")
    jobs = [(i, null, positions, nb, k) for i, (_, null, positions, nb) in enumerate(RUNS) for k in range(N_SURR)]
    with ProcessPoolExecutor(initializer=_init) as ex:
        res = list(ex.map(_one, jobs, chunksize=50))
    summaries, rows, draw_rows = {}, [], []
    for i, (label, null, positions, nb) in enumerate(RUNS):
        draws = res[i * N_SURR:(i + 1) * N_SURR]
        s = summarise(real, draws)
        summaries.setdefault(label, {})[null] = s
        for q, v in s.items():
            rows.append(dict(run=label, null=null, null_name=NULL_NAME[null], positions=positions, bands=nb,
                             quantity=q, n_surrogates=N_SURR, **{k: round(x, 4) for k, x in v.items()}))
        for k, dr in enumerate(draws):
            draw_rows.append(dict(run=label, null=null, k=k, **{a: round(b, 5) if isinstance(b, float) else b
                                                                 for a, b in dr.items()}))
    v = verdict(real, summaries["main"])
    RES.mkdir(exist_ok=True)
    for name, table in (("surrogates.csv", rows), ("surrogate_draws.csv", draw_rows)):
        cols = []
        for row in table:
            cols += [c for c in row if c not in cols]
        with open(RES / name, "w", newline="") as f:
            wr = csv.DictWriter(f, cols, restval="")
            wr.writeheader()
            wr.writerows(table)
    (RES / "surrogate_summary.json").write_text(json.dumps(
        dict(seed=SEED, n_surrogates=N_SURR, real=real, verdict=v, runs=summaries), indent=1) + "\n")
    print(json.dumps(real), "\n", v)
    for label in summaries:
        for null, s in summaries[label].items():
            print(label, null, {q: (round(s[q]["mean"], 4), round(s[q]["lo"], 4), round(s[q]["hi"], 4),
                                    s[q].get("p_upper")) for q in ("auc_path", "strat_path")})


if __name__ == "__main__":
    main()

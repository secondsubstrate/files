"""Q-084b (from the authors' 2023 files; Q-084 used the WormWideWeb export). Q-084: Atanas, Kim et al. (Cell 2023) Fig. 5A — "connected neurons are more correlated" — reproduced, then
checked within intervals of distance between cell bodies. PROTOCOL.md is the plan; this file follows it.

Usage: python3 analysis.py            (inputs must be in inputs/, see inputs.py)
       python3 analysis.py --design   (design-level counts only: no correlation value is computed)
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

import data as D
import stats as S
from inputs import HEAT, UIDS

HERE = Path(__file__).resolve().parent
INP = HERE / "inputs"            # 2023 files of this task
INP84 = HERE.parent / "q-084-worm-correlation-vs-distance" / "inputs"  # connectome, tables, atlas, JSON (categorization)
OUT = HERE / "results"

# Fig. 5A as printed by the authors' notebook ("connectome analysis", cell 104, saved output)
PAPER = {"n_no": 18536, "n_uni": 1240, "n_bi_c": 180, "n_bi_e": 128,
         "hl_no_vs_uni": -0.0176743, "hl_no_vs_bi_c": -0.0183647, "hl_bi_c_vs_bi_e": -0.0574863,
         "U_no_vs_uni": 1.02865e7, "U_no_vs_bi_c": 1.52023e6, "U_bi_c_vs_bi_e": 8918.0}
TOL_COUNT = 0.10   # relative, PROTOCOL.md section 3
TOL_HL = 0.015     # absolute


# ---------------------------------------------------------------- setup

def setup(uids=UIDS, second_attempt=False, presence_only=False):
    cl = json.loads((INP / "classes_2023.json").read_text())  # protocol change 1
    D.set_lr_split({c[:-1] for c in cl["list_class_dv_ordered"]
                    if c[-1] in "LR" and c[:-1] + ("R" if c[-1] == "L" else "L") in cl["list_class_dv_ordered"]})
    allowed = set(cl["hierarchical_relative_encoding_strength_keys"])
    ref = D.load_reference(INP84 / "neuron_class_all.csv")
    types = D.load_types(INP84 / "witvliet_table_s1.csv")
    stack, classes, recs = D.load_all_2023(INP / "processed_h5", INP / "labels_2023.json", INP84 / "traces", uids,
                                           HEAT, INP84 / "neuron_class_all.csv", encoding_dv=not second_attempt,
                                           presence_only=presence_only, allowed=allowed)
    chem, elec, nodes = D.load_graph([INP84 / "witvliet_2020_7.json", INP84 / "witvliet_2020_8.json"], ref)
    cls_idx = {c: i for i, c in enumerate(classes)}
    nn = [n for n in nodes if D.is_neuron_node(n, ref, types) and D.node_class(n, ref) in cls_idx]
    atlas = D.load_atlas(INP84 / "atlas.csv")
    cent = D.class_centroids(classes, ref, atlas)
    return dict(ref=ref, stack=stack, classes=classes, cls_idx=cls_idx, chem=chem, elec=elec, nodes=nn,
                atlas=atlas, cent=cent, recs=recs)


def node_pairs(env, present):
    """Ordered node pairs (a != b) whose two classes were recorded together in at least one animal."""
    ref, ci = env["ref"], env["cls_idx"]
    rows = []
    for a in env["nodes"]:
        ia = ci[D.node_class(a, ref)]
        for b in env["nodes"]:
            if a == b:
                continue
            ib = ci[D.node_class(b, ref)]
            if not present[ia, ib]:
                continue
            q = ((a, b) in env["chem"]) + ((b, a) in env["chem"])
            rows.append((a, b, ia, ib, q, (a, b) in env["elec"], a[:-1] != b[:-1]))
    return rows


# ---------------------------------------------------------------- reproduction

def reproduction(env):
    stack = env["stack"]
    val = D.mean_abs_corr(stack)
    rows = node_pairs(env, ~np.isnan(val))
    g = {"no": [], "uni": [], "bi_c": [], "bi_e": []}
    for a, b, ia, ib, q, e, diff in rows:
        v = val[ia, ib]
        if q == 0:
            g["no"].append(v)
        elif q == 1 and diff:
            g["uni"].append(v)
        elif q == 2 and diff:
            g["bi_c"].append(v)
        if e and diff:
            g["bi_e"].append(v)
    g = {k: np.array(v) for k, v in g.items()}
    out = {f"n_{k}": len(v) for k, v in g.items()}
    for x, y in [("no", "uni"), ("no", "bi_c"), ("bi_c", "bi_e")]:
        out[f"hl_{x}_vs_{y}"] = S.hodges_lehmann(g[x], g[y])
        mw = S.mann_whitney(g[x], g[y])
        out[f"U_{x}_vs_{y}"] = mw["U"]
        out[f"p_{x}_vs_{y}"] = mw["p"]
    for k, v in g.items():
        out[f"median_{k}"] = float(np.median(v))
    ok = all(abs(out[k] - PAPER[k]) <= TOL_COUNT * PAPER[k] for k in ["n_no", "n_uni", "n_bi_c", "n_bi_e"])
    ok &= all(abs(out[k] - PAPER[k]) <= TOL_HL and np.sign(out[k]) == np.sign(PAPER[k])
              for k in ["hl_no_vs_uni", "hl_no_vs_bi_c", "hl_bi_c_vs_bi_e"])
    return out, bool(ok)


# ---------------------------------------------------------------- new rows

def new_rows(env, neuron_distance=False):
    """Rows of the new analysis: ordered node pairs of different classes (PROTOCOL.md section 4)."""
    val = D.mean_abs_corr(env["stack"])
    ref, cent, atlas = env["ref"], env["cent"], env["atlas"]
    classes = env["classes"]
    out = []
    for a, b, ia, ib, q, e, diff in node_pairs(env, ~np.isnan(val)):
        if ia == ib:
            continue
        if neuron_distance:
            pa, pb = atlas.get(a.upper()), atlas.get(b.upper())
            d = np.linalg.norm(pa - pb) if pa is not None and pb is not None else np.nan
        else:
            d = np.linalg.norm(cent[classes[ia]] - cent[classes[ib]])
        out.append((ia, ib, q, e, d))
    ia, ib, q, e, d = (np.array(x) for x in zip(*out))
    return dict(ia=ia, ib=ib, chem=q > 0, uni=q == 1, bi_c=q == 2, elec=e.astype(bool), d=d.astype(float))


def class_pair_rows(env):
    """Secondary S1: one row per unordered pair of different classes; a pair is connected (of a kind) if any
    two of their neurons are."""
    val = D.mean_abs_corr(env["stack"])
    ref, ci, classes, cent = env["ref"], env["cls_idx"], env["classes"], env["cent"]
    C = len(classes)
    chem = np.zeros((C, C), bool)
    elec = np.zeros((C, C), bool)
    for a, b in env["chem"]:
        ca, cb = D.node_class(a, ref), D.node_class(b, ref)
        if ca in ci and cb in ci:
            chem[ci[ca], ci[cb]] = chem[ci[cb], ci[ca]] = True
    for a, b in env["elec"]:
        ca, cb = D.node_class(a, ref), D.node_class(b, ref)
        if ca in ci and cb in ci:
            elec[ci[ca], ci[cb]] = True
    node_cls = {ci[D.node_class(n, ref)] for n in env["nodes"]}
    ia, ib = [], []
    for i in sorted(node_cls):
        for j in sorted(node_cls):
            if i < j and not np.isnan(val[i, j]):
                ia.append(i)
                ib.append(j)
    ia, ib = np.array(ia), np.array(ib)
    d = np.array([np.linalg.norm(cent[classes[i]] - cent[classes[j]]) for i, j in zip(ia, ib)])
    c, e = chem[ia, ib], elec[ia, ib]
    return dict(ia=ia, ib=ib, chem=c, uni=np.zeros_like(c), bi_c=np.zeros_like(c), elec=e, d=d)


GROUPS = {  # name -> (positive rows, negative rows); NONE = no chemical and no electrical edge
    "any": (lambda r: r["chem"] | r["elec"], lambda r: ~(r["chem"] | r["elec"])),
    "chem": (lambda r: r["chem"], lambda r: ~(r["chem"] | r["elec"])),
    "elec": (lambda r: r["elec"], lambda r: ~(r["chem"] | r["elec"])),
    "uni": (lambda r: r["uni"], lambda r: ~(r["chem"] | r["elec"])),
    "bi_c": (lambda r: r["bi_c"], lambda r: ~(r["chem"] | r["elec"])),
}


def run(env, rows, name, n_strata=S.N_STRATA, groups=("any", "chem", "elec"), stack=None, n_boot=S.N_BOOT):
    stack = env["stack"] if stack is None else stack
    d = rows["d"]
    keep = ~np.isnan(d)
    rows = {k: v[keep] for k, v in rows.items()}
    d = rows["d"]
    stratum, edges = S.quantile_strata(d, n_strata)
    knots = np.percentile(d, S.KNOTS5)
    point = D.mean_abs_corr(stack)[rows["ia"], rows["ib"]]
    rng = np.random.default_rng(S.SEED)
    A = stack.shape[0]
    weights = [np.bincount(rng.integers(0, A, A), minlength=A) for _ in range(n_boot)]
    res = []
    for gname in groups:
        pos, neg = GROUPS[gname][0](rows), GROUPS[gname][1](rows)
        est = S.compare(point, pos, neg, stratum, d, knots)
        boots = []
        for w in weights:
            v = D.mean_abs_corr(stack, w)[rows["ia"], rows["ib"]]
            boots.append(S.compare(v, pos, neg, stratum, d, knots))
        for q in ["auc_raw", "auc_strat", "raw_minus_strat", "share_retained", "rho_raw", "rho_partial"]:
            draws = [b[q] for b in boots]
            lo, hi = S.percentile_ci(draws)
            shift = 0.5 if q in ("auc_raw", "auc_strat") else 0.0
            res.append(dict(run=name, group=gname, quantity=q, estimate=est[q], ci_lo=lo, ci_hi=hi,
                            above_zero=bool(lo - shift > 0), n_pos=est["n_pos"], n_neg=est["n_neg"]))
    return res, dict(stratum=stratum, edges=edges, rows=rows, point=point)


def verdicts(res):
    out = {}
    get = {(r["run"], r["group"], r["quantity"]): r for r in res}
    for (run_, g, q), r in get.items():
        if q != "auc_strat":
            continue
        s, diff, raw = r, get[(run_, g, "raw_minus_strat")], get[(run_, g, "auc_raw")]
        out[f"{run_}/{g}"] = S.verdict(s["ci_lo"] - 0.5, diff["ci_lo"], raw["ci_lo"] - 0.5)
    return out


def strata_table(env, info):
    rows, st, point = info["rows"], info["stratum"], info["point"]
    none = ~(rows["chem"] | rows["elec"])
    out = []
    for s in np.unique(st):
        m = st == s
        out.append(dict(stratum=int(s), d_min=float(rows["d"][m].min()), d_max=float(rows["d"][m].max()),
                        n_rows=int(m.sum()), n_chem=int((m & rows["chem"]).sum()),
                        n_elec=int((m & rows["elec"]).sum()), n_none=int((m & none).sum()),
                        mean_abs_r_none=float(np.nanmean(point[m & none])) if (m & none).any() else np.nan,
                        mean_abs_r_chem=float(np.nanmean(point[m & rows["chem"]])) if (m & rows["chem"]).any() else np.nan,
                        mean_abs_r_elec=float(np.nanmean(point[m & rows["elec"]])) if (m & rows["elec"]).any() else np.nan))
    return out


def write_csv(path, rows):
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- design-level counts (no correlation values)

def design():
    env = setup(presence_only=True)
    present = ~np.isnan(env["stack"]).all(axis=0)
    rows = node_pairs(env, present)
    g = {"no": 0, "uni": 0, "bi_c": 0, "bi_e": 0}
    for a, b, ia, ib, q, e, diff in rows:
        g["no"] += q == 0
        g["uni"] += q == 1 and diff
        g["bi_c"] += q == 2 and diff
        g["bi_e"] += bool(e and diff)
    print("classes", len(env["classes"]), "nodes", len(env["nodes"]), "reproduction counts", g,
          "paper", {k: PAPER["n_" + k] for k in g})
    missing = [c for c in env["classes"] if np.isnan(env["cent"][c]).any()]
    print("classes without atlas position", missing)
    nr = [r for r in rows if r[2] != r[3]]
    chem = sum(r[4] > 0 for r in nr)
    elec = sum(bool(r[5]) for r in nr)
    none = sum(r[4] == 0 and not r[5] for r in nr)
    print("new rows (different classes)", len(nr), "chem", chem, "elec", elec, "none", none)
    d = [np.linalg.norm(env["cent"][env["classes"][r[2]]] - env["cent"][env["classes"][r[3]]]) for r in nr]
    print("class-centroid distance quantiles (0,5,25,50,75,95,100):",
          np.round(np.nanpercentile(d, [0, 5, 25, 50, 75, 95, 100]), 1))


def main():
    if "--design" in sys.argv:
        design()
        return
    OUT.mkdir(exist_ok=True)
    env = setup()
    rep, ok = reproduction(env)
    attempt = 1
    if not ok:  # one declared second attempt (PROTOCOL.md section 3)
        print("first attempt outside tolerance:", json.dumps(rep))
        env2 = setup(second_attempt=True)
        rep2, ok = reproduction(env2)
        write_csv(OUT / "reproduction_attempt1.csv", [dict(quantity=k, paper=PAPER.get(k, ""), ours=v)
                                                       for k, v in rep.items()])
        rep, env, attempt = rep2, env2, 2
    write_csv(OUT / "reproduction.csv", [dict(quantity=k, paper=PAPER.get(k, ""), ours=v, attempt=attempt)
                                         for k, v in rep.items()])
    print("reproduction", "ok" if ok else "NOT reproduced", json.dumps(rep, indent=1))
    summary = {"reproduced": ok, "attempt": attempt, "reproduction": rep}
    if not ok:  # kill criterion (c): no new rows
        (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
        return

    allres = []
    rows = new_rows(env)
    res, info = run(env, rows, "primary", groups=("any", "chem", "elec", "uni", "bi_c"))
    allres += res
    write_csv(OUT / "strata.csv", strata_table(env, info))
    none = ~(info["rows"]["chem"] | info["rows"]["elec"])
    from scipy.stats import spearmanr
    rho_d = spearmanr(info["rows"]["d"][none], info["point"][none])
    summary["spearman_distance_vs_abs_r_unconnected"] = float(rho_d.statistic)
    summary["n_rows_primary"] = int(len(info["rows"]["d"]))
    print("primary done", flush=True)

    allres += run(env, class_pair_rows(env), "class_pairs")[0]
    allres += run(env, new_rows(env, neuron_distance=True), "neuron_distance")[0]
    allres += run(env, rows, "strata_50", n_strata=50)[0]
    base = [i for i, u in enumerate(UIDS) if u not in HEAT]
    allres += run(env, rows, "baseline_only", stack=env["stack"][base])[0]
    print("secondary done", flush=True)

    write_csv(OUT / "by_distance.csv", allres)
    summary["verdicts"] = verdicts(allres)
    summary["primary"] = {f'{r["group"]}/{r["quantity"]}': [r["estimate"], r["ci_lo"], r["ci_hi"]]
                          for r in allres if r["run"] == "primary"}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary["verdicts"], indent=1))


if __name__ == "__main__":
    main()

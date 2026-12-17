"""Q-084c: the Q-084b within-distance-strata check (Flavell-lab pipeline of Fig. 5A, Atanas, Kim et al. 2023) applied
to the two spontaneous-activity recordings of Randi et al. 2023 (Leifer lab; Fig. 6; the recordings of Q-075).
PROTOCOL.md is the plan; this file follows it.

Usage: python3 analysis.py            (inputs: inputs.py here; Q-084 and Q-084b inputs in their folders)
       python3 analysis.py --design   (design-level counts only: no correlation value is computed)
"""
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Q84B = HERE.parent / "q-084b-worm-correlation-2023-files"
sys.path.insert(0, str(Q84B))
import data as D          # noqa: E402  (Q-084b code, unchanged)
import stats as S         # noqa: E402
import importlib.util     # noqa: E402

_spec = importlib.util.spec_from_file_location("q084b_analysis", Q84B / "analysis.py")
B = importlib.util.module_from_spec(_spec)  # Q-084b setup, rows, groups (loaded under another name: same file name)
_spec.loader.exec_module(B)

INP = HERE / "inputs"
OUT = HERE / "results"
RECORDINGS = (0, 1)
N_BOOT = 2000
SEED = 20261208
QUANTS = ["auc_raw", "auc_strat", "raw_minus_strat", "share_retained", "rho_raw", "rho_partial"]


# ---------------------------------------------------------------- Leifer recordings, Flavell rules

def norm_label(lab):
    """Leifer label -> NeuroPAL reference name: strip, upper case, zero-pad a one-digit number (VB2 -> VB02)."""
    lab = lab.strip().upper()
    m = re.fullmatch(r"([A-Z]+)(\d)", lab)
    return f"{m.group(1)}0{m.group(2)}" if m else lab


def leifer_members(labels, ref, allowed):
    """class -> 0-based trace indices for one recording. A label is used if it is a neuron of the reference
    table; a name labelled more than once in a recording is dropped (identity ambiguous: the authors' match_roi
    keeps one ROI per label); classes outside `allowed` (the 94 fitted classes) are dropped if allowed is given."""
    names = [norm_label(l) for l in labels]
    count = {}
    for n in names:
        if n:
            count[n] = count.get(n, 0) + 1
    out = {}
    for i, n in enumerate(names):
        if not n or count[n] > 1 or n not in ref:
            continue
        c = D.node_class(n, ref)
        if c is None or (allowed is not None and c not in allowed):
            continue
        out.setdefault(c, []).append(i)
    return out


def load_leifer(kind="spont_data"):
    out = []
    for r in RECORDINGS:
        tr = np.loadtxt(INP / "spont" / kind / f"{r}_gcamp.txt")  # time x neurons
        labels = (INP / "spont" / "spont_data" / f"{r}_labels.txt").read_text().split("\n")[:tr.shape[1]]
        out.append((tr.T, labels))
    return out


def setup_leifer(kind="spont_data", fitted_only=True, presence_only=False, recordings=RECORDINGS):
    cl = json.loads((Q84B / "inputs" / "classes_2023.json").read_text())
    order = cl["list_class_dv_ordered"]
    D.set_lr_split({c[:-1] for c in order if c[-1] in "LR" and c[:-1] + ("R" if c[-1] == "L" else "L") in order})
    allowed = set(cl["hierarchical_relative_encoding_strength_keys"]) if fitted_only else None
    ref = D.load_reference(B.INP84 / "neuron_class_all.csv")
    types = D.load_types(B.INP84 / "witvliet_table_s1.csv")
    recs = [(tr, D_m) for (tr, labs) in [load_leifer(kind)[r] for r in recordings]
            for D_m in [leifer_members(labs, ref, allowed)]]
    classes = sorted({c for _, m in recs for c in m})
    if presence_only:
        stack = np.stack([D.presence(m, classes) for _, m in recs])
    else:
        stack = np.stack([D.animal_class_corr(tr, m, classes, tr.shape[1]) for tr, m in recs])
    chem, elec, nodes = D.load_graph([B.INP84 / "witvliet_2020_7.json", B.INP84 / "witvliet_2020_8.json"], ref)
    ci = {c: i for i, c in enumerate(classes)}
    nn = [n for n in nodes if D.is_neuron_node(n, ref, types) and D.node_class(n, ref) in ci]
    atlas = D.load_atlas(B.INP84 / "atlas.csv")
    return dict(ref=ref, stack=stack, classes=classes, cls_idx=ci, chem=chem, elec=elec, nodes=nn, atlas=atlas,
                cent=D.class_centroids(classes, ref, atlas), recs=recs)


def restrict(env, keep_classes):
    """The same environment with only the given classes (stack, classes, nodes, centroids)."""
    idx = [i for i, c in enumerate(env["classes"]) if c in keep_classes]
    classes = [env["classes"][i] for i in idx]
    ci = {c: i for i, c in enumerate(classes)}
    out = dict(env)
    out.update(stack=env["stack"][:, idx][:, :, idx], classes=classes, cls_idx=ci,
               nodes=[n for n in env["nodes"] if D.node_class(n, env["ref"]) in ci],
               cent={c: env["cent"][c] for c in classes})
    return out


# ---------------------------------------------------------------- class (node) bootstrap

def run_class_boot(env, rows, name, n_strata=S.N_STRATA, groups=("any", "chem", "elec"), n_boot=N_BOOT):
    """As Q-084b run(), but the 95% intervals resample classes, not animals (two recordings): each resample
    draws the classes of the rows with replacement; a row gets weight mult(class a) x mult(class b) and enters
    by repetition. |r̄|, strata and spline knots are fixed on the full data."""
    keep = ~np.isnan(rows["d"])
    rows = {k: v[keep] for k, v in rows.items()}
    d = rows["d"]
    stratum, edges = S.quantile_strata(d, n_strata)
    knots = np.percentile(d, S.KNOTS5)
    point = D.mean_abs_corr(env["stack"])[rows["ia"], rows["ib"]]
    cl = np.unique(np.concatenate([rows["ia"], rows["ib"]]))
    rng = np.random.default_rng(SEED)
    pos_of = {c: i for i, c in enumerate(cl)}
    ra = np.array([pos_of[c] for c in rows["ia"]])
    rb = np.array([pos_of[c] for c in rows["ib"]])
    mults = [np.bincount(rng.integers(0, len(cl), len(cl)), minlength=len(cl)) for _ in range(n_boot)]
    res, draws_all = [], {}
    for g in groups:
        pos, neg = B.GROUPS[g][0](rows), B.GROUPS[g][1](rows)
        est = S.compare(point, pos, neg, stratum, d, knots)
        boots = []
        for m in mults:
            w = m[ra] * m[rb]
            ix = np.repeat(np.arange(len(w)), w)
            boots.append(S.compare(point[ix], pos[ix], neg[ix], stratum[ix], d[ix], knots))
        for q in QUANTS:
            dr = np.array([b[q] for b in boots], float)
            draws_all[(name, g, q)] = dr
            lo, hi = S.percentile_ci(dr)
            shift = 0.5 if q in ("auc_raw", "auc_strat") else 0.0
            res.append(dict(run=name, group=g, quantity=q, estimate=est[q], ci_lo=lo, ci_hi=hi,
                            above_zero=bool(lo - shift > 0), n_pos=est["n_pos"], n_neg=est["n_neg"],
                            n_classes=len(cl)))
    return res, draws_all, dict(stratum=stratum, edges=edges, rows=rows, point=point)


# ---------------------------------------------------------------- design-level counts

def design_counts(env, label):
    present = ~np.isnan(env["stack"]).all(axis=0)
    rows = [r for r in B.node_pairs(env, present) if r[2] != r[3]]
    chem = sum(r[4] > 0 for r in rows)
    elec = sum(bool(r[5]) for r in rows)
    none = sum(r[4] == 0 and not r[5] for r in rows)
    d = [np.linalg.norm(env["cent"][env["classes"][r[2]]] - env["cent"][env["classes"][r[3]]]) for r in rows]
    cls_rows = sorted({env["classes"][i] for r in rows for i in r[2:4]})
    print(f"[{label}] classes recorded {len(env['classes'])}, classes in rows {len(cls_rows)}, connectome neurons "
          f"{len(env['nodes'])}; rows {len(rows)}: any {len(rows) - none}, chem {chem}, elec {elec}, none {none}; "
          f"distance quantiles 0/5/50/95/100: {np.round(np.nanpercentile(d, [0, 5, 50, 95, 100]), 1)}")
    return cls_rows


def design():
    for fitted in (True, False):
        env = setup_leifer(fitted_only=fitted, presence_only=True)
        for k, (tr, m) in enumerate(env["recs"]):
            print(f"recording {k}: {tr.shape[0]} traces x {tr.shape[1]} volumes, {sum(len(v) for v in m.values())} "
                  f"labelled traces used in {len(m)} classes")
        cls = design_counts(env, "Leifer, fitted classes" if fitted else "Leifer, all classes")
        if fitted:
            print("classes in rows:", " ".join(cls))
            fl = B.setup(presence_only=True)
            design_counts(restrict(fl, set(cls)), "Flavell 40 recordings, same classes")


# ---------------------------------------------------------------- run

def verdict_of(res, run, group):
    g = {(r["run"], r["group"], r["quantity"]): r for r in res}
    return S.verdict(g[(run, group, "auc_strat")]["ci_lo"] - 0.5, g[(run, group, "raw_minus_strat")]["ci_lo"],
                     g[(run, group, "auc_raw")]["ci_lo"] - 0.5)


def v2(vl, vf, diff_lo, diff_hi):
    """PROTOCOL.md section 5, V2."""
    if vl.startswith("2") and vf[:2] in ("1a", "1b"):
        out = "data"
    elif vl[:2] in ("1a", "1b"):
        out = "method"
    else:
        out = "not distinguishable"
    size = ("distance accounts for more of the difference in the Leifer recordings" if diff_lo > 0 else
            "distance accounts for less of the difference in the Leifer recordings" if diff_hi < 0 else None)
    return out, size


def write_csv(path, rows):
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def two_recording_flavell(fl_m, n_pairs=200):
    """F-matched with two random baseline recordings at a time: point estimates of group any."""
    base = [i for i, (uid, _, _) in enumerate(fl_m["recs"]) if uid not in B.HEAT]
    rng = np.random.default_rng(SEED)
    out = []
    for _ in range(n_pairs):
        a, b = rng.choice(base, 2, replace=False)
        e = dict(fl_m)
        e["stack"] = fl_m["stack"][[a, b]]
        rows = B.new_rows(e)
        keep = ~np.isnan(rows["d"])
        rows = {k: v[keep] for k, v in rows.items()}
        st, _ = S.quantile_strata(rows["d"], S.N_STRATA)
        knots = np.percentile(rows["d"], S.KNOTS5)
        v = D.mean_abs_corr(e["stack"])[rows["ia"], rows["ib"]]
        pos, neg = B.GROUPS["any"][0](rows), B.GROUPS["any"][1](rows)
        c = S.compare(v, pos, neg, st, rows["d"], knots)
        out.append((c["auc_raw"], c["auc_strat"], c["raw_minus_strat"], c["n_pos"]))
    return np.array(out, float)


def main():
    OUT.mkdir(exist_ok=True)
    summary = {}
    # code check: Q-084b point estimates from the full Flavell data
    fl = B.setup()
    rows = B.new_rows(fl)
    keep = ~np.isnan(rows["d"])
    rows_k = {k: v[keep] for k, v in rows.items()}
    st, _ = S.quantile_strata(rows_k["d"], S.N_STRATA)
    c = S.compare(D.mean_abs_corr(fl["stack"])[rows_k["ia"], rows_k["ib"]], *[g(rows_k) for g in B.GROUPS["any"]],
                  st, rows_k["d"], np.percentile(rows_k["d"], S.KNOTS5))
    ref = {r["quantity"]: float(r["estimate"]) for r in csv.DictReader(open(Q84B / "results" / "by_distance.csv"))
           if r["run"] == "primary" and r["group"] == "any"}
    ok = abs(c["auc_raw"] - ref["auc_raw"]) < 1e-9 and abs(c["auc_strat"] - ref["auc_strat"]) < 1e-9
    summary["code_check"] = dict(auc_raw=c["auc_raw"], auc_strat=c["auc_strat"], q084b=ref["auc_raw"],
                                 q084b_strat=ref["auc_strat"], passed=bool(ok))
    print("code check", summary["code_check"], flush=True)
    if not ok:
        (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
        sys.exit("code check failed (PROTOCOL.md section 4)")

    res, strata = [], {}
    L = setup_leifer()
    rl = B.new_rows(L)
    cls_rows = {L["classes"][i] for i in np.concatenate([rl["ia"], rl["ib"]])}
    r1, dl, info_l = run_class_boot(L, rl, "L_primary")
    Fm = restrict(fl, cls_rows)
    r2, df, info_f = run_class_boot(Fm, B.new_rows(Fm), "F_matched")
    res += r1 + r2
    strata["L_primary"], strata["F_matched"] = info_l, info_f
    same = sorted(cls_rows) == sorted({Fm["classes"][i] for i in np.concatenate([info_f["rows"]["ia"], info_f["rows"]["ib"]])})
    summary["paired"] = same
    for g in ("any", "chem", "elec"):
        for q in ("auc_raw", "auc_strat", "raw_minus_strat"):
            est = next(r["estimate"] for r in r1 if r["group"] == g and r["quantity"] == q) - \
                next(r["estimate"] for r in r2 if r["group"] == g and r["quantity"] == q)
            dr = dl[("L_primary", g, q)] - df[("F_matched", g, q)]
            lo, hi = S.percentile_ci(dr)
            res.append(dict(run="L_minus_F", group=g, quantity=q, estimate=est, ci_lo=lo, ci_hi=hi,
                            above_zero=bool(lo > 0), n_pos="", n_neg="", n_classes=len(cls_rows)))
    print("primary done", flush=True)

    # secondary
    La = setup_leifer(fitted_only=False)
    res += run_class_boot(La, B.new_rows(La), "L_all_classes")[0]
    Lr = setup_leifer(kind="spont_data_raw")
    res += run_class_boot(Lr, B.new_rows(Lr), "L_raw_traces")[0]
    res += run_class_boot(L, B.new_rows(L, neuron_distance=True), "L_neuron_distance")[0]
    res += run_class_boot(L, rl, "L_strata_10", n_strata=10)[0]
    L0 = setup_leifer(recordings=(0,))
    res += run_class_boot(L0, B.new_rows(L0), "L_recording_0_only")[0]
    print("secondary done", flush=True)

    tw = two_recording_flavell(Fm)
    summary["F_matched_two_recordings"] = {
        q: dict(median=float(np.median(tw[:, k])), p2_5=float(np.percentile(tw[:, k], 2.5)),
                p97_5=float(np.percentile(tw[:, k], 97.5)))
        for k, q in enumerate(["auc_raw", "auc_strat", "raw_minus_strat", "n_pos_any"])}

    write_csv(OUT / "by_distance.csv", res)
    st_rows = []
    for name, info in strata.items():
        for r in B.strata_table(None, info):
            st_rows.append(dict(run=name, **r))
    write_csv(OUT / "strata.csv", st_rows)
    ver = {f"{r}/{g}": verdict_of(res, r, g) for r in sorted({x["run"] for x in res if x["run"] != "L_minus_F"})
           for g in ("any", "chem", "elec")}
    d = next(r for r in res if r["run"] == "L_minus_F" and r["group"] == "any" and r["quantity"] == "raw_minus_strat")
    out, size = v2(ver["L_primary/any"], ver["F_matched/any"], d["ci_lo"], d["ci_hi"])
    nr = info_l["rows"]
    none = ~(nr["chem"] | nr["elec"])
    from scipy.stats import spearmanr
    summary.update(verdicts=ver, v2=out, v2_size=size, n_rows_L=int(len(nr["d"])),
                   spearman_distance_vs_abs_r_unconnected_L=float(spearmanr(nr["d"][none], info_l["point"][none])[0]),
                   spearman_distance_vs_abs_r_unconnected_F=float(spearmanr(
                       info_f["rows"]["d"][~(info_f["rows"]["chem"] | info_f["rows"]["elec"])],
                       info_f["point"][~(info_f["rows"]["chem"] | info_f["rows"]["elec"])])[0]))
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    if "--design" in sys.argv:
        design()
    else:
        main()

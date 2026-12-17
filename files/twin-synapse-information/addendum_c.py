"""Q-086c (PROTOCOL.md, addendum C): twin-synapse information in two open Drosophila larva data sets, with the
same-release-site control. Python 3.9+, standard library only.

Imports analysis.py (Q-086 estimators) and fly_data.py (readers; the D5 pickles are read by an allowlist
unpickler, never by pickle.load on the real classes). Changes no earlier row.
Usage: python3 addendum_c.py      (writes results/addendum_c.json and results/addendum_c_rows.csv)
"""
from __future__ import annotations

import csv
import json
import math
import random
import statistics as st
from itertools import combinations

import analysis as A
import fly_data as F

SEED = A.SEED
NBOOT = A.NBOOT
NPERM_SMALL = A.NPERM_G          # rows with <= BIG pairs
NPERM_BIG = 200                  # rows with more pairs (addendum C, C-b)
BIG = 20_000
V1_LOWER = None                  # read from results/summary.json (R3 interval), see main()

# gates (PROTOCOL addendum C, C-d)
G4_R2, G4_SLOPE, G4_TOL = 0.905, 0.014, 0.0005
G5A_RATIO, G5A_TOL = 0.8057202938985757, 1e-5
G5B = {"l1": {"paper": (0.15, {37, 42}), "notebook": (0.19009301071606446, 0.36274727828044795)},
       "l3": {"paper": (0.18, {172}), "notebook": (0.18492324502982188, 0.03896317276529569)}}
R_TOL, P_TOL = 0.02, 0.05


def rng_for(row):
    return random.Random(f"{SEED}-{row}")


# ---------------------------------------------------------------- synapses and pair sets

def merge_synapses(rows, pre, post, con, area, extra=()):
    """C-a: one synapse = (connector, postsynaptic neuron); areas of several rows summed.
    Returns list of dicts with keys pre, post, con, area, n_rows and the `extra` fields of the first row."""
    out: dict = {}
    for r in rows:
        k = (r[con], r[post])
        if k not in out:
            out[k] = {"pre": r[pre], "post": r[post], "con": r[con], "area": 0.0, "n_rows": 0}
            for e in extra:
                out[k][e] = r[e]
        elif out[k]["pre"] != r[pre]:
            raise ValueError(f"connector {r[con]} has two presynaptic neurons")
        out[k]["area"] += r[area]
        out[k]["n_rows"] += 1
    return list(out.values())


def pairs_by(syns, key, keep=lambda a, b: True):
    """All pairs within groups of `key`, filtered by keep(a, b). Returns pairs (indices) and clusters."""
    groups: dict = {}
    for i, s in enumerate(syns):
        groups.setdefault(key(s), []).append(i)
    pairs, clusters = [], []
    for k in sorted(groups, key=str):
        idx = []
        for i, j in combinations(groups[k], 2):
            if keep(syns[i], syns[j]):
                idx.append(len(pairs))
                pairs.append((i, j))
        if idx:
            clusters.append(idx)
    return pairs, clusters


# ---------------------------------------------------------------- E1 with cluster sums (C-b)

def cluster_sums(a, b, clusters):
    """Per cluster: (n, sum(a+b), sum(a^2+b^2), sum(a*b))."""
    out = []
    for idx in clusters:
        s1 = s2 = sab = 0.0
        for i in idx:
            x, y = a[i], b[i]
            s1 += x + y
            s2 += x * x + y * y
            sab += x * y
        out.append((len(idx), s1, s2, sab))
    return out


def sym_r_from_sums(sums):
    n = sum(c[0] for c in sums)
    s1 = sum(c[1] for c in sums)
    s2 = sum(c[2] for c in sums)
    sab = sum(c[3] for c in sums)
    m = s1 / (2 * n)
    num = 2 * (sab - m * s1 + n * m * m)
    den = s2 - 2 * m * s1 + 2 * n * m * m
    return num / den


def estimate(a, b, clusters, rng):
    """E1 of PROTOCOL (symmetric r, I_G, cluster bootstrap, permutation null), as analysis.estimate."""
    n = len(a)
    r = A.sym_r(a, b)
    sums = cluster_sums(a, b, clusters)
    out = {"n_pairs": n, "n_clusters": len(clusters), "r": r, "I_G": A.gauss_mi_bits(r),
           "I_history_model": A.history_mi_bits(r)}
    k = len(sums)
    rs = []
    for _ in range(NBOOT):
        rs.append(sym_r_from_sums([sums[rng.randrange(k)] for _ in range(k)]))
    out["r_ci"] = [A.percentile(rs, 0.025), A.percentile(rs, 0.975)]
    ib = [A.gauss_mi_bits(x) if x > 0 else 0.0 for x in rs]
    out["I_G_ci"] = [A.percentile(ib, 0.025), A.percentile(ib, 0.975)]
    nperm = NPERM_SMALL if n <= BIG else NPERM_BIG
    m = (sum(a) + sum(b)) / (2 * n)
    den = sum((x - m) ** 2 + (y - m) ** 2 for x, y in zip(a, b))
    da = [x - m for x in a]
    db = [y - m for y in b]
    null_r = []
    for _ in range(nperm):
        rng.shuffle(db)
        null_r.append(2 * sum(x * y for x, y in zip(da, db)) / den)
    null_i = [A.gauss_mi_bits(x) for x in null_r]
    out["n_permutations"] = nperm
    out["I_G_null_mean"] = st.fmean(null_i)
    out["I_G_corrected"] = out["I_G"] - out["I_G_null_mean"]
    out["p_perm"] = (1 + sum(1 for x in null_r if x >= r)) / (1 + nperm)
    out["distinguishable_from_zero"] = out["p_perm"] < 0.05 and out["r_ci"][0] > 0
    return out


def row_from(syns, pairs, clusters, row_id, logv=None):
    lv = logv or [math.log(s["area"]) for s in syns]
    a = [lv[i] for i, _ in pairs]
    b = [lv[j] for _, j in pairs]
    return estimate(a, b, clusters, rng_for(row_id))


def ksg_one_pair(syns, conn_key, row_id):
    """E2 on one pair per connection: the two synapses with the smallest connector ids."""
    groups: dict = {}
    for s in syns:
        groups.setdefault(conn_key(s), []).append(s)
    a, b = [], []
    for k in sorted(groups, key=str):
        g = sorted(groups[k], key=lambda s: s["con"])
        if len(g) >= 2:
            a.append(math.log(g[0]["area"]))
            b.append(math.log(g[1]["area"]))
    if len(a) < A.KSG_MIN_PAIRS:
        return {"n_pairs": len(a), "not_computed": f"fewer than {A.KSG_MIN_PAIRS} pairs"}
    rng = rng_for(row_id)
    res = estimate(a, b, [[i] for i in range(len(a))], rng)
    res.update(A.ksg_block(a, b, rng))
    return res


# ---------------------------------------------------------------- gates

def weighted_ls(xs, ys, ws):
    sw = sum(ws)
    mx = sum(w * x for w, x in zip(ws, xs)) / sw
    my = sum(w * y for w, y in zip(ws, ys)) / sw
    sxy = sum(w * (x - mx) * (y - my) for w, x, y in zip(ws, xs, ys))
    sxx = sum(w * (x - mx) ** 2 for w, x in zip(ws, xs))
    slope = sxy / sxx
    icpt = my - slope * mx
    ss_res = sum(w * (y - icpt - slope * x) ** 2 for w, x, y in zip(ws, xs, ys))
    ss_tot = sum(w * (y - my) ** 2 for w, y in zip(ws, ys))
    return slope, icpt, 1 - ss_res / ss_tot


def gate_g4(rows):
    edges: dict = {}
    for r in rows:
        e = edges.setdefault((r["pre_id"], r["post_id"]), [0, 0.0])
        e[0] += 1
        e[1] += r["synaptic_area"]
    xs = [float(v[0]) for v in edges.values()]
    ys = [v[1] for v in edges.values()]
    slope, icpt, r2 = weighted_ls(xs, ys, [1 / x for x in xs])
    unit = None
    for k in (0, 3, -3, 6, -6):
        if abs(slope * 10 ** k - G4_SLOPE) <= G4_TOL:
            unit = k
            break
    return {"edges": len(edges), "slope": slope, "intercept": icpt, "R2": r2, "slope_unit_power_of_10": unit,
            "pass": len(edges) == 80 and abs(r2 - G4_R2) <= G4_TOL and unit is not None}


def g4_diagnostic():
    """Post hoc (after G4 failed): the authors' own edge table count_area.rda from the same S1 File, read without R
    (rda_read.py), and other readings of the regression. Diagnostic only; does not change the gate."""
    import zipfile
    import tempfile
    import rda_read
    with zipfile.ZipFile(F.FLY / "barnes_s1.zip") as zf, tempfile.TemporaryDirectory() as td:
        path = zf.extract("Rpackage/data/count_area.rda", td)
        ca = rda_read.frame(rda_read.read_rda(path)["count_area"])
    xs = [float(x) for x in ca["contact_number"]]
    ys = [y / 1e6 for y in ca["synaptic_area"]]  # nm^2 -> um^2
    out = {"count_area_edges": len(xs), "count_area_contacts": sum(xs)}
    for name, ws in (("w=1/n", [1 / x for x in xs]), ("w=1/n^2", [1 / x ** 2 for x in xs]), ("unweighted", [1.0] * len(xs))):
        b, a, r2 = weighted_ls(xs, ys, ws)
        b0 = sum(w * x * y for w, x, y in zip(ws, xs, ys)) / sum(w * x * x for w, x in zip(ws, xs))
        r20 = 1 - sum(w * (y - b0 * x) ** 2 for w, x, y in zip(ws, xs, ys)) / sum(w * y * y for w, y in zip(ws, ys))
        out[name] = {"slope_um2": b, "intercept_um2": a, "R2": r2, "through_origin_slope_um2": b0,
                     "through_origin_R2_uncentred": r20}
    return out


def pearson_p(r, n):
    """Two-sided p of Pearson r (t with n-2 df), by numerical integration of the t density (standard library)."""
    df = n - 2
    t = abs(r) * math.sqrt(df / (1 - r * r))
    # regularized incomplete beta via continued fraction (Numerical Recipes betacf)
    x = df / (df + t * t)
    return _betai(df / 2, 0.5, x)


def _betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def _betacf(a, b, x):
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1) < 3e-14:
            break
    return h


# ---------------------------------------------------------------- D5 branch pieces (authors' definition)

def navis_pieces(nodes, links):
    """Replicates the authors' split (Fig3.ipynb split_neuron + navis 1.10 cut_skeleton): cut at every node whose
    parent has more than one child, in node-table order; the cut node stays in both pieces; pieces ordered as navis
    returns them. nodes: list of (id, parent or None) in table order; links: list of (treenode, connector).
    Returns list of pieces, each (set of connector ids, set of linked treenode ids)."""
    parent = {n: p for n, p in nodes}
    count: dict = {}
    for _, p in nodes:
        count[p] = count.get(p, 0) + 1
    junctions = {p for p, c in count.items() if c > 1 and p is not None}
    cuts = [n for n, p in nodes if p in junctions]
    children: dict = {}
    for n, p in nodes:
        if p is not None:
            children.setdefault(p, []).append(n)
    roots = [n for n, p in nodes if p is None]
    if len(roots) != 1:
        raise ValueError(f"skeleton has {len(roots)} roots")
    res = [set(parent)]
    for cn in dict.fromkeys(cuts):
        ix = next(i for i, fr in enumerate(res) if cn in fr)
        fr = res.pop(ix)
        dist = {cn}
        stack = [cn]
        while stack:
            x = stack.pop()
            for c in children.get(x, ()):
                if c in fr and c not in dist:
                    dist.add(c)
                    stack.append(c)
        prox = (fr - dist) | {cn}
        res.insert(ix, prox)
        res.insert(ix, dist)
    out = []
    for fr in res:
        lk = [(t, c) for t, c in links if t in fr]
        out.append(({c for _, c in lk}, {t for t, _ in lk}))
    return out


def assign_pieces(rows, stage):
    """Adds 'piece' to D5 rows as the notebook does (last matching piece wins; None if no match)."""
    piece: dict = {}
    for skid in sorted({r["post_skeleton_id"] for r in rows}):
        d = json.loads(F.fetch_skeleton(stage, skid).read_text())
        nodes = [(int(n[0]), None if n[1] is None else int(n[1])) for n in d[0]]
        links = [(int(c[0]), int(c[1])) for c in d[1]]
        for i, (conns, tnodes) in enumerate(navis_pieces(nodes, links)):
            for k, r in enumerate(rows):
                if r["connector_id"] in conns and r["node2_id"] in tnodes:
                    piece[k] = (skid, i + 1)
    for k, r in enumerate(rows):
        r["piece"] = piece.get(k)
    return sum(1 for r in rows if r["piece"] is None)


def gate_g5b(rows, stage):
    groups: dict = {}
    for r in rows:
        if r["piece"] is None:
            continue
        groups.setdefault((r["pre_skeleton_id"], r["post_skeleton_id"], r["piece"][1]), []).append(r)
    xs, ys = [], []
    for k in sorted(groups):
        g = groups[k]
        if len(g) == 2:
            xs.append(math.log10(g[0]["area"]))
            ys.append(math.log10(g[1]["area"]))
    n = len(xs)
    r = A.pearson(xs, ys)
    p = pearson_p(r, n)
    ref = G5B[stage]
    paper = abs(r - ref["paper"][0]) <= R_TOL and n in ref["paper"][1]
    nb = abs(r - ref["notebook"][0]) <= R_TOL and abs(p - ref["notebook"][1]) <= P_TOL
    return {"n_pairs": n, "r": r, "p": p, "paper_reading": paper, "notebook_reading": nb, "pass": paper or nb}


def median(xs):
    return st.median(xs)


# ---------------------------------------------------------------- main

def words_wc1(row, v1_lower):
    return ("in the fly larva twins share almost nothing" if row["I_G_ci"][1] < v1_lower
            else "the fly data do not tell it apart from cortex")


def words_wc2(s, p):
    if not s["distinguishable_from_zero"]:
        return "one release site does not make the sizes of its contacts on different neurons more alike than random pairs"
    w = f"contacts of one release site on different neurons are alike in size ({s['I_G']:.3f} bits)"
    if s["I_G_ci"][0] > p["I_G_ci"][1]:
        w += "; more alike than contacts of the same presynaptic neuron at different sites - the size reads the release site"
    return w


def w1(row):
    return "distinguishable from zero" if row["distinguishable_from_zero"] else "not distinguished from zero"


def dataset_rows(prefix, syns, add, circuit_key=None, do_branch=False):
    conn = (lambda s: (s.get("circuit"), s["pre"], s["post"]))
    res = {}
    pr, cl = pairs_by(syns, conn)
    res[prefix] = add(prefix, "twins: same pre, same post (all within-connection pairs)", syns, pr, cl)
    if circuit_key:
        lv = [math.log(s["area"]) for s in syns]
        cm: dict = {}
        for s, v in zip(syns, lv):
            cm.setdefault(s["circuit"], []).append(v)
        cmean = {k: st.fmean(v) for k, v in cm.items()}
        lc = [v - cmean[s["circuit"]] for s, v in zip(syns, lv)]
        res[prefix + "a"] = add(prefix + "a", "twins, log area centred on circuit mean", syns, pr, cl, lc)
        for c in sorted(cmean):
            idx = [i for i, s in enumerate(syns) if s["circuit"] == c]
            sub = [syns[i] for i in idx]
            p2, c2 = pairs_by(sub, conn)
            res[f"{prefix}-{c}"] = add(f"{prefix}-{c}", f"twins, circuit {c} alone", sub, p2, c2)
    ps, cs = pairs_by(syns, lambda s: (s.get("circuit"), s["con"]), lambda a, b: a["post"] != b["post"])
    res[prefix + "s"] = add(prefix + "s", "control: same release site (connector), different postsynaptic neuron",
                            syns, ps, cs)
    pp, cp = pairs_by(syns, lambda s: (s.get("circuit"), s["pre"]),
                      lambda a, b: a["post"] != b["post"] and a["con"] != b["con"])
    res[prefix + "p"] = add(prefix + "p", "control: same presynaptic neuron, different postsynaptic neuron, different site",
                            syns, pp, cp)
    pq, cq = pairs_by(syns, lambda s: (s.get("circuit"), s["post"]), lambda a, b: a["pre"] != b["pre"])
    res[prefix + "q"] = add(prefix + "q", "control: different presynaptic neuron, same postsynaptic neuron",
                            syns, pq, cq)
    if do_branch:
        bs = [s for s in syns if s.get("piece") is not None]
        pb, cb = pairs_by(bs, lambda s: (s["pre"], s["post"], s["piece"]))
        res[prefix + "br"] = add(prefix + "br", "twins on the same branch piece (authors' split), all pairs", bs, pb, cb)
    return res


def main():
    summ = json.loads((A.RESULTS / "summary.json").read_text())["rows"]
    v1_lower = summ["R3"]["I_G_ci"][0]
    out: dict = {"seed": SEED, "nboot": NBOOT, "nperm_small": NPERM_SMALL, "nperm_big": NPERM_BIG, "big": BIG,
                 "V1_lower_bits": v1_lower, "rows": {}}
    flat = []

    def make_add(dataset, gate_ok):
        def add(row_id, measure, syns, pairs, clusters, logv=None):
            res = row_from(syns, pairs, clusters, row_id, logv)
            res.update({"row": row_id, "dataset": dataset, "measure": measure, "gate_passed": gate_ok})
            out["rows"][row_id] = res
            flat.append(res)
            print(f"{row_id:12} n={res['n_pairs']:6} cl={res['n_clusters']:4} r={res['r']:.3f} "
                  f"[{res['r_ci'][0]:.3f}, {res['r_ci'][1]:.3f}] I_G={res['I_G']:.3f} "
                  f"[{res['I_G_ci'][0]:.3f}, {res['I_G_ci'][1]:.3f}] p={res['p_perm']:.4f}  {measure}", flush=True)
            return res
        return add

    # ---- D4 Barnes
    brows = F.load_barnes()
    g4 = gate_g4(brows)
    out["gate_G4_barnes"] = g4
    print("G4", g4, flush=True)
    out["gate_G4_diagnostic_post_hoc"] = g4_diagnostic()
    print("G4 diagnostic (post hoc)", out["gate_G4_diagnostic_post_hoc"], flush=True)
    bad = [r for r in brows if r["synaptic_area"] <= 0]
    out["D4_nonpositive_rows_dropped"] = len(bad)
    brows = [r for r in brows if r["synaptic_area"] > 0]
    bsyn = merge_synapses(brows, "pre_id", "post_id", "connector_id", "synaptic_area", extra=("circuit",))
    add4 = make_add("Barnes 2022, Drosophila larva L1 (four circuits)", g4["pass"])
    r6 = dataset_rows("R6", bsyn, add4, circuit_key=True)
    # unmerged variant
    usyn = [{"pre": r["pre_id"], "post": r["post_id"], "con": r["connector_id"], "area": r["synaptic_area"],
             "circuit": r["circuit"]} for r in brows]
    pu, cu = pairs_by(usyn, lambda s: (s["circuit"], s["pre"], s["post"]), lambda a, b: a["con"] != b["con"])
    add4("R6u", "twins, profiles not merged, same-connector pairs excluded", usyn, pu, cu)
    k6 = ksg_one_pair(bsyn, lambda s: (s["circuit"], s["pre"], s["post"]), "R6k")
    out["rows"]["R6k"] = dict(k6, row="R6k", dataset="Barnes 2022", measure="one pair per connection; E1 and KSG",
                              gate_passed=g4["pass"])
    print("R6k", {k: k6.get(k) for k in ("n_pairs", "r", "I_G", "KSG_corrected", "KSG_p_perm", "not_computed")}, flush=True)

    # ---- D5
    d5 = {s: F.load_d5(s) for s in ("l1", "l3")}
    ratio = median([r["area"] for r in d5["l3"]]) / median([r["area"] for r in d5["l1"]])
    g5a = {"median_ratio_l3_l1": ratio, "pass": abs(ratio - G5A_RATIO) <= G5A_TOL}
    out["gate_G5a"] = g5a
    print("G5a", g5a, flush=True)
    res_d5 = {}
    for stage, rid in (("l1", "R7"), ("l3", "R8")):
        rows = d5[stage]
        unassigned = assign_pieces(rows, stage)
        g5b = gate_g5b(rows, stage)
        g5b["rows_without_piece"] = unassigned
        out[f"gate_G5b_{stage}"] = g5b
        print(f"G5b {stage}", g5b, flush=True)
        ok = g5a["pass"] and g5b["pass"]
        bad = [r for r in rows if r["area"] <= 0]
        out[f"D5_{stage}_nonpositive_rows_dropped"] = len(bad)
        rows = [r for r in rows if r["area"] > 0]
        syn = merge_synapses(rows, "pre_skeleton_id", "post_skeleton_id", "connector_id", "area", extra=("piece",))
        add5 = make_add(f"eLife RP 108643, Drosophila larva {stage.upper()} mdIV->LN", ok)
        res_d5[rid] = dataset_rows(rid, syn, add5, do_branch=True)
        us = [{"pre": r["pre_skeleton_id"], "post": r["post_skeleton_id"], "con": r["connector_id"], "area": r["area"]}
              for r in rows]
        pu, cu = pairs_by(us, lambda s: (s["pre"], s["post"]), lambda a, b: a["con"] != b["con"])
        add5(rid + "u", "twins, profiles not merged, same-connector pairs excluded", us, pu, cu)
        # authors' exact dual-branch set (unmerged rows, as the gate), E1
        groups: dict = {}
        for r in rows:
            if r["piece"] is not None:
                groups.setdefault((r["pre_skeleton_id"], r["post_skeleton_id"], r["piece"][1]), []).append(r)
        ds = []
        for k in sorted(groups):
            if len(groups[k]) == 2:
                ds += [{"area": groups[k][0]["area"]}, {"area": groups[k][1]["area"]}]
        pd_ = [(2 * i, 2 * i + 1) for i in range(len(ds) // 2)]
        add5(rid + "bd", "authors' set: branch pieces with exactly two contacts", ds, pd_, [[i] for i in range(len(pd_))])
        k = ksg_one_pair(syn, lambda s: (s["pre"], s["post"]), rid + "k")
        out["rows"][rid + "k"] = dict(k, row=rid + "k", dataset=f"eLife RP 108643 {stage.upper()}",
                                      measure="one pair per connection; E1 and KSG", gate_passed=ok)
        print(rid + "k", {x: k.get(x) for x in ("n_pairs", "r", "I_G", "KSG_corrected", "KSG_p_perm", "not_computed")},
              flush=True)

    R = out["rows"]
    words = {}
    for rid in ("R6", "R7", "R8"):
        words[f"W1_{rid}"] = w1(R[rid])
        words[f"WC1_{rid}"] = words_wc1(R[rid], v1_lower)
        words[f"WC2_{rid}"] = words_wc2(R[rid + "s"], R[rid + "p"])
        for c in ("s", "p", "q"):
            words[f"W1_{rid}{c}"] = w1(R[rid + c])
    out["words"] = words
    out["inputs"] = {"barnes_zip_sha256": F.BARNES_SHA, "allmicro_csv_sha256": F.BARNES_CSV_SHA,
                     "d5_commit": F.D5_COMMIT, "d5_pickles_sha256": {k: v[1] for k, v in F.D5_FILES.items()},
                     "catmaid_skeletons": "fetched on first run into inputs/fly/skeletons/ (see RUNLOG for hashes)"}
    out["skeleton_sha256"] = {p.name: F.sha256(p) for p in sorted((F.FLY / "skeletons").glob("*.json"))}
    (A.RESULTS / "addendum_c.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    write_rows(flat, out)
    print("words:", json.dumps(words, indent=1, ensure_ascii=False))


FIELDS = ["row", "dataset", "measure", "gate_passed", "n_pairs", "n_clusters", "r", "r_ci", "I_G", "I_G_ci",
          "I_G_null_mean", "I_G_corrected", "n_permutations", "p_perm", "distinguishable_from_zero",
          "I_history_model", "KSG", "KSG_null_mean", "KSG_corrected", "KSG_p_perm"]


def write_rows(flat, out):
    with (A.RESULTS / "addendum_c_rows.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for r in flat + [out["rows"][k] for k in ("R6k", "R7k", "R8k") if "r" in out["rows"][k]]:
            w.writerow([A.fmt(r.get(k)) for k in FIELDS])


if __name__ == "__main__":
    main()

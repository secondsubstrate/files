"""Q-086b (PROTOCOL.md, addendum B): state versus analog part of the twin information (Dorkenwald 2022),
Kasthuri controls, and Bartol's formula on the Kasthuri pairs. Python 3.9+, standard library only.

Imports analysis.py (Q-086) and, through it, the Q-085 loaders; changes no earlier row.
Usage: python3 addendum_b.py      (writes results/addendum_b.json and results/addendum_b_rows.csv)
"""
from __future__ import annotations

import csv
import json
import math
import random
import statistics as st
from itertools import combinations

import analysis as A

SEED = A.SEED
NBOOT = A.NBOOT
NPERM = A.NPERM_G
NPERM_KSG = A.NPERM_KSG
N_ORIENT = A.N_ORIENT
EM_STARTS = 20
EM_TOL = 1e-10
EM_MAXIT = 5000
SHARE_RULE = 0.80
# Dorkenwald et al. 2022, Table 3, all 160 dual connections (log10 um^3)
T3 = {"S_mean": -1.470, "S_sd": 0.216, "L_mean": -0.833, "L_sd": 0.244, "SS": 0.490, "SLLS": 0.177, "LL": 0.333}
LN10 = math.log(10)


def rng_for(row):
    return random.Random(f"{SEED}-{row}")


# ---------------------------------------------------------------- mixture

def npdf(x, m, s):
    return math.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2 * math.pi))


def loglik1(xs):
    m, s = st.fmean(xs), st.pstdev(xs)
    return sum(math.log(npdf(x, m, s)) for x in xs)


def em2(xs, start):
    """EM for a two-component 1-D Gaussian mixture. start = (w, m1, s1, m2, s2); returns params, loglik."""
    w, m1, s1, m2, s2 = start
    prev = -math.inf
    ll = prev
    for _ in range(EM_MAXIT):
        resp, ll = [], 0.0
        for x in xs:
            p1 = (1 - w) * npdf(x, m1, s1)
            p2 = w * npdf(x, m2, s2)
            tot = p1 + p2
            ll += math.log(tot)
            resp.append(p2 / tot)
        n2 = sum(resp)
        n1 = len(xs) - n2
        if n1 < 1e-6 or n2 < 1e-6:
            return None, -math.inf
        w = n2 / len(xs)
        m1 = sum((1 - r) * x for r, x in zip(resp, xs)) / n1
        m2 = sum(r * x for r, x in zip(resp, xs)) / n2
        s1 = math.sqrt(max(1e-12, sum((1 - r) * (x - m1) ** 2 for r, x in zip(resp, xs)) / n1))
        s2 = math.sqrt(max(1e-12, sum(r * (x - m2) ** 2 for r, x in zip(resp, xs)) / n2))
        if abs(ll - prev) < EM_TOL:
            break
        prev = ll
    if m1 > m2:  # component 2 = L (larger mean)
        w, m1, s1, m2, s2 = 1 - w, m2, s2, m1, s1
    return (w, m1, s1, m2, s2), ll


def fit_mixture(xs, rng):
    sd = st.pstdev(xs)
    q = sorted(xs)
    starts = [(0.5, A.percentile(q, 0.25), sd, A.percentile(q, 0.75), sd)]
    for _ in range(EM_STARTS):
        a, b = rng.sample(xs, 2)
        starts.append((rng.uniform(0.2, 0.8), min(a, b), sd * rng.uniform(0.3, 1), max(a, b), sd * rng.uniform(0.3, 1)))
    best, bll = None, -math.inf
    for s in starts:
        p, ll = em2(xs, s)
        if p is not None and ll > bll:
            best, bll = p, ll
    return best, bll


def threshold(w, m1, s1, m2, s2):
    """Root between m1 and m2 of (1-w) N(m1,s1) = w N(m2,s2), by bisection."""
    f = lambda x: math.log((1 - w) * npdf(x, m1, s1)) - math.log(w * npdf(x, m2, s2))
    lo, hi = m1, m2
    if f(lo) * f(hi) > 0:
        raise ValueError("no root between the means")
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- 2x2 information

def mi_table_bits(c):
    """c = [[n00, n01], [n10, n11]] counts; plug-in mutual information in bits."""
    n = sum(map(sum, c))
    rows = [sum(r) for r in c]
    cols = [c[0][j] + c[1][j] for j in range(2)]
    out = 0.0
    for i in range(2):
        for j in range(2):
            if c[i][j]:
                out += c[i][j] / n * math.log2(c[i][j] * n / (rows[i] * cols[j]))
    return out


def mirrored_table(s1, s2):
    c = [[0, 0], [0, 0]]
    for a, b in zip(s1, s2):
        c[a][b] += 1
        c[b][a] += 1
    return c


def mi_pairs(s1, s2):
    return mi_table_bits(mirrored_table(s1, s2))


def mi_from_joint(p):
    """p = {(i,j): prob}; bits."""
    pi = {i: sum(v for (a, _), v in p.items() if a == i) for i in (0, 1)}
    pj = {j: sum(v for (_, b), v in p.items() if b == j) for j in (0, 1)}
    return sum(v * math.log2(v / (pi[i] * pj[j])) for (i, j), v in p.items() if v > 0)


def shuffle_within(values, strata, rng):
    """Permutes values among positions of the same stratum."""
    out = list(values)
    for s in set(strata):
        idx = [i for i, t in enumerate(strata) if t == s]
        v = [values[i] for i in idx]
        rng.shuffle(v)
        for i, x in zip(idx, v):
            out[i] = x
    return out


# ---------------------------------------------------------------- B1

def state_block(dp, state_of, comp_mean, label, rng, do_ksg):
    """dp: list of (a, b) log volumes; state_of(x) -> 0/1; comp_mean[state] for residuals."""
    a = [p[0] for p in dp]
    b = [p[1] for p in dp]
    s1 = [state_of(x) for x in a]
    s2 = [state_of(x) for x in b]
    tab = mirrored_table(s1, s2)
    i_state = mi_table_bits(tab)
    null = []
    bb = list(s2)
    for _ in range(NPERM):
        rng.shuffle(bb)
        null.append(mi_pairs(s1, bb))
    bias = st.fmean(null)
    p = (1 + sum(1 for x in null if x >= i_state)) / (1 + NPERM)
    r_tot = A.sym_r(a, b)
    i_tot = A.gauss_mi_bits(r_tot)
    n = len(dp)
    boot_state, boot_share = [], []
    for _ in range(NBOOT):
        idx = [rng.randrange(n) for _ in range(n)]
        ist = mi_pairs([s1[i] for i in idx], [s2[i] for i in idx]) - bias
        rr = A.sym_r([a[i] for i in idx], [b[i] for i in idx])
        it = A.gauss_mi_bits(rr) if rr > 0 else 0.0
        boot_state.append(ist)
        if it > 0:
            boot_share.append(ist / it)
    out = {"label": label, "n_pairs": n, "table_mirrored": tab,
           "counts_unordered": {"SS": sum(1 for x, y in zip(s1, s2) if x == y == 0),
                                "LL": sum(1 for x, y in zip(s1, s2) if x == y == 1),
                                "SL": sum(1 for x, y in zip(s1, s2) if x != y)},
           "phi_mirrored": phi(tab), "I_state": i_state, "I_state_null_mean": bias,
           "I_state_corrected": i_state - bias, "I_state_p_perm": p,
           "I_state_corrected_ci": [A.percentile(boot_state, 0.025), A.percentile(boot_state, 0.975)],
           "I_total_gauss": i_tot, "r_total": r_tot, "share": (i_state - bias) / i_tot,
           "share_ci": [A.percentile(boot_share, 0.025), A.percentile(boot_share, 0.975)],
           "share_boot_n_valid": len(boot_share)}
    # analog part: same-state pairs, residual from the assigned component mean
    same = [i for i in range(n) if s1[i] == s2[i]]
    ra = [a[i] - comp_mean[s1[i]] for i in same]
    rb = [b[i] - comp_mean[s2[i]] for i in same]
    strata = [s1[i] for i in same]
    out["analog"] = analog_block(ra, rb, strata, rng, do_ksg)
    return out


def phi(tab):
    (n00, n01), (n10, n11) = tab
    return (n00 * n11 - n01 * n10) / math.sqrt((n00 + n01) * (n10 + n11) * (n00 + n10) * (n01 + n11))


def analog_block(a, b, strata, rng, do_ksg):
    n = len(a)
    r = A.sym_r(a, b)
    rs = []
    for _ in range(NBOOT):
        idx = [rng.randrange(n) for _ in range(n)]
        rs.append(A.sym_r([a[i] for i in idx], [b[i] for i in idx]))
    ib = [A.gauss_mi_bits(x) if x > 0 else 0.0 for x in rs]
    null_r = [A.sym_r(a, shuffle_within(b, strata, rng)) for _ in range(NPERM)]
    out = {"n_pairs": n, "n_SS": strata.count(0), "n_LL": strata.count(1), "r": r,
           "r_ci": [A.percentile(rs, 0.025), A.percentile(rs, 0.975)],
           "I_G": A.gauss_mi_bits(r) if r > 0 else 0.0, "r_sign": "negative" if r < 0 else "positive",
           "I_G_ci": [A.percentile(ib, 0.025), A.percentile(ib, 0.975)],
           "p_perm": (1 + sum(1 for x in null_r if x >= r)) / (1 + NPERM)}
    if do_ksg:
        sd = st.pstdev(a + b)
        ja = [x + (rng.random() * 2 - 1) * 1e-9 * sd for x in a]
        jb = [x + (rng.random() * 2 - 1) * 1e-9 * sd for x in b]

        def oriented(xs, ys):
            u, v = [], []
            for x, y in zip(xs, ys):
                if rng.random() < 0.5:
                    x, y = y, x
                u.append(x)
                v.append(y)
            return u, v

        obs = [A.ksg_bits(*oriented(ja, jb)) for _ in range(N_ORIENT)]
        null = [A.ksg_bits(*oriented(ja, shuffle_within(jb, strata, rng))) for _ in range(NPERM_KSG)]
        out.update({"KSG": st.fmean(obs), "KSG_null_mean": st.fmean(null),
                    "KSG_corrected": st.fmean(obs) - st.fmean(null),
                    "KSG_p_perm": (1 + sum(1 for x in null if x >= st.fmean(obs))) / (1 + NPERM_KSG)})
    return out


def words_b1(b1):
    an = b1["analog"]
    lo = an["r_ci"][0]
    if b1["share"] >= SHARE_RULE and lo <= 0:
        return "almost all of the shared information is the state"
    if lo > 0 and an["p_perm"] < 0.05:
        return "there is an analog part too"
    return "the data do not tell the two apart"


# ---------------------------------------------------------------- main

def main():
    q = A.load_q085()
    out: dict = {"seed": SEED, "nboot": NBOOT, "nperm": NPERM, "nperm_ksg": NPERM_KSG, "ksg_orientations": N_ORIENT}
    rows = []

    # ---------------- B1 Dorkenwald
    drows, conns = q.load_dorkenwald()
    xs = [math.log(float(r["spine_vol_um3"])) for r in drows]
    params, ll2 = fit_mixture(xs, rng_for("B1-em"))
    ll1 = loglik1(xs)
    n = len(xs)
    bic1, bic2 = 2 * math.log(n) - 2 * ll1, 5 * math.log(n) - 2 * ll2
    w, m1, s1, m2, s2 = params
    mix = {"n_synapses": n, "w_L": w, "S_mean": m1, "S_sd": s1, "L_mean": m2, "L_sd": s2,
           "S_mean_log10": m1 / LN10, "L_mean_log10": m2 / LN10, "S_sd_log10": s1 / LN10, "L_sd_log10": s2 / LN10,
           "loglik_1": ll1, "loglik_2": ll2, "BIC_1": bic1, "BIC_2": bic2, "two_states_found": bic2 < bic1}
    out["B1_mixture"] = mix
    dual = [v for v in conns.values() if len(v) == 2]
    dp = []
    for v in dual:
        vv = sorted(v, key=lambda r: int(r["id"]))
        dp.append((math.log(float(vv[0]["spine_vol_um3"])), math.log(float(vv[1]["spine_vol_um3"]))))
    if mix["two_states_found"]:
        t = threshold(w, m1, s1, m2, s2)
        mix["threshold_ln"] = t
        mix["threshold_um3"] = math.exp(t)
        b1 = state_block(dp, lambda x: int(x > t), {0: m1, 1: m2}, "B1: our mixture on all synapses of the file",
                         rng_for("B1"), do_ksg=True)
        r3 = json.loads((A.RESULTS / "summary.json").read_text())["rows"]["R3"]
        b1["share_vs_KSG_R3"] = b1["I_state_corrected"] / r3["KSG_corrected"]
        b1["R3_KSG_corrected"] = r3["KSG_corrected"]
        b1["words_WB1"] = words_b1(b1)
        out["B1"] = b1
        # B1a: authors' Table 3 parameters
        wl = T3["LL"] + T3["SLLS"] / 2
        p3 = (wl, T3["S_mean"] * LN10, T3["S_sd"] * LN10, T3["L_mean"] * LN10, T3["L_sd"] * LN10)
        t3 = threshold(*p3)
        b1a = state_block(dp, lambda x: int(x > t3), {0: p3[1], 1: p3[3]},
                          "B1a: threshold and means from Dorkenwald Table 3", rng_for("B1a"), do_ksg=False)
        b1a["threshold_ln"], b1a["threshold_um3"], b1a["w_L"] = t3, math.exp(t3), wl
        out["B1a"] = b1a
    else:
        out["B1"] = {"kill_b": "our fit does not find two states in this file"}
    # B1b: latent states of the authors' model (arithmetic on Table 3)
    half = T3["SLLS"] / 2
    out["B1b_latent_I_bits"] = mi_from_joint({(0, 0): T3["SS"], (0, 1): half, (1, 0): half, (1, 1): T3["LL"]})

    # ---------------- B2 / B3 Kasthuri
    kp = A.load_kasthuri(q.fetch)
    syn = {}
    for p in kp:
        for s, ax, de, psd, vol in ((p["syn1"], p["axon1"], p["dend1"], p["psd1"], p["vol1"]),
                                    (p["syn2"], p["axon2"], p["dend2"], p["psd2"], p["vol2"])):
            rec = (ax, de, psd, vol)
            if syn.setdefault(s, rec) != rec:
                raise SystemExit(f"synapse {s} listed with different values")
    S = sorted(syn.items())
    out["B2_pool"] = {"synapses": len(S), "axons": len({v[0] for _, v in S}), "dendrites": len({v[1] for _, v in S})}
    cats = {"R4c": ("same axon, different dendrite", lambda u, v: u[0] == v[0] and u[1] != v[1], 0),
            "R4d": ("different axon, same dendrite", lambda u, v: u[0] != v[0] and u[1] == v[1], 1)}
    ctrl_pairs = {}
    for row, (name, pred, key) in cats.items():
        prs, cl = [], {}
        for (sa, u), (sb, v) in combinations(S, 2):
            if pred(u, v):
                cl.setdefault(u[key], []).append(len(prs))
                prs.append((u, v))
        ctrl_pairs[row] = prs
        clusters = list(cl.values())
        big = len(prs) > 500
        saved = (A.N_ORIENT, A.NPERM_KSG)
        if big:
            A.N_ORIENT, A.NPERM_KSG = 50, 100
        res = A.estimate([(math.log(u[2]), math.log(v[2])) for u, v in prs], clusters, rng_for(row), do_ksg=True)
        A.N_ORIENT, A.NPERM_KSG = saved
        res.update({"row": row, "measure": f"PSD size, control: {name}", "ksg_orientations": 50 if big else saved[0],
                    "ksg_permutations": 100 if big else saved[1]})
        rows.append(res)
        resv = A.estimate([(math.log(u[3]), math.log(v[3])) for u, v in prs], clusters, rng_for(row + "v"),
                          do_ksg=False)
        resv.update({"row": row + "v", "measure": f"spine volume, control: {name}"})
        rows.append(resv)
    summ = json.loads((A.RESULTS / "summary.json").read_text())["rows"]
    r4 = summ["R4"]
    wb2 = {}
    for row, (name, _, _) in cats.items():
        c = next(r for r in rows if r["row"] == row)
        if r4["distinguishable_from_zero"] and not c["distinguishable_from_zero"]:
            wb2[row] = f"sharing only the {'axon' if row == 'R4c' else 'dendrite'} gives no information distinguishable from zero"
        elif c["distinguishable_from_zero"]:
            (xl, xh), (yl, yh) = r4["I_G_ci"], c["I_G_ci"]
            rel = "higher" if xl > yh else "lower" if xh < yl else "intervals overlap"
            wb2[row] = f"sharing only the {'axon' if row == 'R4c' else 'dendrite'} already gives {c['I_G']:.2f} bits; R4 vs control: {rel}"
        else:
            wb2[row] = "R4 itself not distinguishable; no statement"
    out["words_WB2"] = wb2

    # B3 Bartol formula
    kg, _comp = A.kasthuri_groups(kp)
    kcl = list(kg.values())
    rng = rng_for("B3")
    b3 = {}
    for meas, i1, i2, j in (("psd", "psd1", "psd2", 2), ("spine_volume", "vol1", "vol2", 3)):
        cvs = [q.pair_cv([p[i1], p[i2]]) for p in kp]
        med = st.median(cvs)
        boots = []
        for _ in range(NBOOT):
            idx = [i for _c in range(len(kcl)) for i in kcl[rng.randrange(len(kcl))]]
            boots.append(st.median(cvs[i] for i in idx))
        lo, hi = A.percentile(boots, 0.025), A.percentile(boots, 0.975)
        vals = sorted(v[j] for _, v in S)
        own = {"max_min": vals[-1] / vals[0],
               "p1_p99": q.percentile(vals, 99) / q.percentile(vals, 1)}
        rand = [q.pair_cv(rng.sample([v[j] for _, v in S], 2)) for _ in range(NBOOT)]
        rmed = st.median(rand)

        def lv(cv):
            out_ = {"R60": {"N": q.n_levels(60, cv), "bits": q.bits(q.n_levels(60, cv))}}
            for k, R in own.items():
                out_[k] = {"R": R, "N": q.n_levels(R, cv), "bits": q.bits(q.n_levels(R, cv))}
            return out_

        ctrl_cv = {row: st.median(q.pair_cv([u[j], v[j]]) for u, v in prs) for row, prs in ctrl_pairs.items()}
        b3[meas] = {"twins_median_CV": med, "twins_CV_ci": [lo, hi], "twins": lv(med),
                    "twins_bits_R60_ci": [q.bits(q.n_levels(60, hi)), q.bits(q.n_levels(60, lo))],
                    "random_median_CV": rmed, "random": lv(rmed),
                    "controls_median_CV": ctrl_cv, "controls": {k: lv(v) for k, v in ctrl_cv.items()},
                    "words_WB3": ("the twins are closer than random pairs" if rmed > hi
                                  else "by this formula the twins are not told apart from random pairs")}
    out["B3"] = b3

    out["rows"] = {r["row"]: r for r in rows}
    (A.RESULTS / "addendum_b.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    write_rows(out)
    print_summary(out)


def write_rows(out):
    with (A.RESULTS / "addendum_b_rows.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "what", "n", "estimate", "ci_low", "ci_high", "p_perm", "extra"])
        for k in ("B1", "B1a"):
            b = out.get(k)
            if b and "I_state" in b:
                w.writerow([k + "-state", b["label"] + ": I(S1;S2) bias-corrected, bits", b["n_pairs"],
                            A.fmt(b["I_state_corrected"]), *map(A.fmt, b["I_state_corrected_ci"]),
                            A.fmt(b["I_state_p_perm"]), f"phi {b['phi_mirrored']:.3f}; counts {b['counts_unordered']}"])
                w.writerow([k + "-share", b["label"] + ": share of I_G(R3)", b["n_pairs"], A.fmt(b["share"]),
                            *map(A.fmt, b["share_ci"]), "", f"I_total {b['I_total_gauss']:.4f}"])
                an = b["analog"]
                w.writerow([k + "-analog", b["label"] + ": analog residual, same-state pairs, I_G bits", an["n_pairs"],
                            A.fmt(an["I_G"]), *map(A.fmt, an["I_G_ci"]), A.fmt(an["p_perm"]),
                            f"r {an['r']:.4f} [{an['r_ci'][0]:.4f}, {an['r_ci'][1]:.4f}]"
                            + (f"; KSG {an['KSG_corrected']:.4f} p {an['KSG_p_perm']:.4f}" if "KSG" in an else "")])
        w.writerow(["B1b", "latent-state information from Dorkenwald Table 3 (arithmetic)", 160,
                    A.fmt(out["B1b_latent_I_bits"]), "", "", "", ""])
        for r in out["rows"].values():
            w.writerow([r["row"], r["measure"], r["n_pairs"], A.fmt(r["I_G"]), *map(A.fmt, r["I_G_ci"]),
                        A.fmt(r["p_perm"]), f"r {r['r']:.4f} [{r['r_ci'][0]:.4f}, {r['r_ci'][1]:.4f}]; clusters "
                        f"{r['n_clusters']}" + (f"; KSG {r['KSG_corrected']:.4f} p {r['KSG_p_perm']:.4f}" if "KSG" in r else "")])
        for meas, b in out["B3"].items():
            w.writerow([f"B3-{meas}", "Bartol formula, Kasthuri twins, R=60: bits", 124, A.fmt(b["twins"]["R60"]["bits"]),
                        *map(A.fmt, b["twins_bits_R60_ci"]), "",
                        f"median CV {b['twins_median_CV']:.4f}; random CV {b['random_median_CV']:.4f} -> "
                        f"{b['random']['R60']['bits']:.3f} bits; {b['words_WB3']}"])


def print_summary(out):
    print(json.dumps({k: out[k] for k in ("B1_mixture", "B1b_latent_I_bits", "B2_pool", "words_WB2")}, indent=1))
    for k in ("B1", "B1a"):
        b = out.get(k, {})
        if "I_state" in b:
            an = b["analog"]
            print(f"{k}: counts {b['counts_unordered']} phi {b['phi_mirrored']:.3f} I_state {b['I_state']:.4f} "
                  f"corr {b['I_state_corrected']:.4f} {fmtci(b['I_state_corrected_ci'])} p {b['I_state_p_perm']:.4f}; "
                  f"I_total {b['I_total_gauss']:.4f}; share {b['share']:.3f} {fmtci(b['share_ci'])}")
            print(f"    analog n={an['n_pairs']} (SS {an['n_SS']}, LL {an['n_LL']}) r {an['r']:.4f} {fmtci(an['r_ci'])} "
                  f"I_G {an['I_G']:.4f} {fmtci(an['I_G_ci'])} p {an['p_perm']:.4f}"
                  + (f" KSG {an['KSG_corrected']:.4f} p {an['KSG_p_perm']:.4f}" if "KSG" in an else ""))
            if "words_WB1" in b:
                print(f"    share vs KSG(R3) {b['share_vs_KSG_R3']:.3f}; WB1: {b['words_WB1']}")
    for r in out["rows"].values():
        print(f"{r['row']:5} n={r['n_pairs']:5} cl={r['n_clusters']:3} r={r['r']:.3f} {fmtci(r['r_ci'])} "
              f"I_G={r['I_G']:.3f} {fmtci(r['I_G_ci'])} p={r['p_perm']:.4f}"
              + (f" KSG {r['KSG_corrected']:.3f} (p {r['KSG_p_perm']:.3f})" if "KSG" in r else "") + f"  {r['measure']}")
    for meas, b in out["B3"].items():
        print(f"B3 {meas}: twins CV {b['twins_median_CV']:.4f} {fmtci(b['twins_CV_ci'])} -> "
              f"{b['twins']['R60']['bits']:.3f} bits {fmtci(b['twins_bits_R60_ci'])} (own range: "
              f"{b['twins']['max_min']['bits']:.2f} / {b['twins']['p1_p99']['bits']:.2f}); random CV "
              f"{b['random_median_CV']:.4f} -> {b['random']['R60']['bits']:.3f}; controls "
              + ", ".join(f"{k} {v:.3f}" for k, v in b["controls_median_CV"].items()) + f"; WB3: {b['words_WB3']}")


def fmtci(ci):
    return f"[{ci[0]:.3f}, {ci[1]:.3f}]"


if __name__ == "__main__":
    main()

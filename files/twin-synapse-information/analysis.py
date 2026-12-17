"""Q-086: mutual information between the sizes of «twin» synapses (Bartol 2015, Dorkenwald 2022, Kasthuri 2015).

Implements PROTOCOL.md (gates G1-G3, rows R1-R5). Python 3.9+, standard library only.

Inputs (downloaded on first run, SHA-256 checked):
  - Bartol et al. 2015 suppfiles.tar.gz and Dorkenwald et al. 2022 CSV: through the Q-085 code
    (research/q-085-synapse-bits-precision/analysis.py, imported), stored in that folder's inputs/
  - S1 Data of Dvorkin and Ziv 2016 (xlsx, CC BY 4.0) with the Kasthuri et al. 2015 pairs: inputs/ here

Usage: python3 analysis.py      (writes results/)
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import random
import statistics as st
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
RESULTS = HERE / "results"
SEED = 20261209
NBOOT = 10_000
NPERM_G = 2_000
NPERM_KSG = 500
N_ORIENT = 200
KSG_K = 3
KSG_MIN_PAIRS = 50

# In the repository the Q-085 code sits in the sibling folder; in the published bundle a copy is shipped
# as q085_analysis.py next to this file (it then keeps its downloads in this folder's inputs/).
Q085_PATH = next(p for p in (HERE / "q085_analysis.py",
                             HERE.parent / "q-085-synapse-bits-precision" / "analysis.py") if p.exists())
DZ_URL = ("https://journals.plos.org/plosbiology/article/file?type=supplementary"
          "&id=10.1371/journal.pbio.1002572.s001")
DZ_SHA = "24dae1e8c001efe47ba9a88510cfce6da387b0c15cafd2a80c4257e792692929"
DZ_FILE = "journal.pbio.1002572.s001.xlsx"

DORK_R, DORK_TOL = 0.418, 0.002
KAST_R, KAST_TOL = 0.23, 0.006
KAST_COMPOSITION = {2: 72, 3: 10, 4: 2, 5: 1}
CAPACITY_BITS = 4.72  # Q-085 gate value, Bartol et al. 2015


def load_q085():
    spec = importlib.util.spec_from_file_location("q085", Q085_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["q085"] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- maths

def digamma(x: float) -> float:
    if x <= 0:
        raise ValueError("digamma defined here for x > 0")
    acc = 0.0
    while x < 6:
        acc -= 1 / x
        x += 1
    x2 = 1 / (x * x)
    return acc + math.log(x) - 0.5 / x - x2 * (1 / 12 - x2 * (1 / 120 - x2 * (1 / 252 - x2 * (1 / 240 - x2 / 132))))


def pearson(xs, ys) -> float:
    mx, my = st.fmean(xs), st.fmean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    return sxy / math.sqrt(sxx * syy)


def sym_r(a, b, meas_var=None) -> float:
    """Symmetric (intraclass) correlation = Pearson r of the mirrored point set. meas_var: optional per-pair
    sum of the two measurement variances, subtracted from the denominator (PROTOCOL R1b)."""
    m = (sum(a) + sum(b)) / (2 * len(a))
    num = 2 * sum((x - m) * (y - m) for x, y in zip(a, b))
    den = sum((x - m) ** 2 + (y - m) ** 2 for x, y in zip(a, b))
    if meas_var is not None:
        den -= sum(meas_var)
    return num / den


def gauss_mi_bits(r: float) -> float:
    r = max(-0.999999, min(0.999999, r))
    return -0.5 * math.log2(1 - r * r)


def history_mi_bits(r: float):
    return -0.5 * math.log2(1 - min(r, 0.999999)) if r > 0 else None


def ksg_bits(xs, ys, k: int = KSG_K) -> float:
    """Kraskov-Stögbauer-Grassberger estimator, algorithm 1, maximum norm; bits."""
    n = len(xs)
    acc = 0.0
    for i in range(n):
        xi, yi = xs[i], ys[i]
        dx = [abs(xi - xs[j]) for j in range(n)]
        dy = [abs(yi - ys[j]) for j in range(n)]
        d = sorted(max(dx[j], dy[j]) for j in range(n) if j != i)
        eps = d[k - 1]
        nx = sum(1 for j in range(n) if j != i and dx[j] < eps)
        ny = sum(1 for j in range(n) if j != i and dy[j] < eps)
        acc += digamma(nx + 1) + digamma(ny + 1)
    return (digamma(k) + digamma(n) - acc / n) / math.log(2)


def percentile(xs, q):
    s = sorted(xs)
    pos = q * (len(s) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


# ---------------------------------------------------------------- estimators on a set of log pairs

def estimate(pairs, clusters, rng: random.Random, do_ksg: bool, meas_var=None):
    """pairs: list of (a, b) log sizes; clusters: list of lists of pair indices (bootstrap units)."""
    a = [p[0] for p in pairs]
    b = [p[1] for p in pairs]
    r = sym_r(a, b)
    out = {"n_pairs": len(pairs), "n_clusters": len(clusters), "r": r, "I_G": gauss_mi_bits(r),
           "I_history_model": history_mi_bits(r)}
    # bootstrap over clusters
    rs = []
    for _ in range(NBOOT):
        idx = [i for _c in range(len(clusters)) for i in clusters[rng.randrange(len(clusters))]]
        rs.append(sym_r([a[i] for i in idx], [b[i] for i in idx]))
    rlo, rhi = percentile(rs, 0.025), percentile(rs, 0.975)
    out["r_ci"] = [rlo, rhi]
    ib = [gauss_mi_bits(x) if x > 0 else 0.0 for x in rs]
    out["I_G_ci"] = [percentile(ib, 0.025), percentile(ib, 0.975)]
    # permutation null
    null_r = []
    bb = list(b)
    for _ in range(NPERM_G):
        rng.shuffle(bb)
        null_r.append(sym_r(a, bb))
    null_i = [gauss_mi_bits(x) for x in null_r]
    out["I_G_null_mean"] = st.fmean(null_i)
    out["I_G_corrected"] = out["I_G"] - out["I_G_null_mean"]
    out["p_perm"] = (1 + sum(1 for x in null_r if x >= r)) / (1 + NPERM_G)
    out["null_r_95"] = percentile(null_r, 0.95)
    out["distinguishable_from_zero"] = out["p_perm"] < 0.05 and rlo > 0
    if meas_var is not None:
        rc = min(0.999, sym_r(a, b, meas_var))
        out["r_meas_corrected"] = rc
        out["I_G_meas_corrected"] = gauss_mi_bits(rc)
    if do_ksg:
        out.update(ksg_block(a, b, rng))
    return out


def ksg_block(a, b, rng):
    vals = a + b
    sd = st.pstdev(vals)
    ja = [x + (rng.random() * 2 - 1) * 1e-9 * sd for x in a]
    jb = [x + (rng.random() * 2 - 1) * 1e-9 * sd for x in b]
    obs = []
    for _ in range(N_ORIENT):
        xs, ys = [], []
        for x, y in zip(ja, jb):
            if rng.random() < 0.5:
                x, y = y, x
            xs.append(x)
            ys.append(y)
        obs.append(ksg_bits(xs, ys))
    i_obs = st.fmean(obs)
    null = []
    yb = list(jb)
    for _ in range(NPERM_KSG):
        rng.shuffle(yb)
        xs, ys = [], []
        for x, y in zip(ja, yb):
            if rng.random() < 0.5:
                x, y = y, x
            xs.append(x)
            ys.append(y)
        null.append(ksg_bits(xs, ys))
    nm = st.fmean(null)
    return {"KSG": i_obs, "KSG_orientation_sd": st.pstdev(obs), "KSG_null_mean": nm,
            "KSG_corrected": i_obs - nm, "KSG_p_perm": (1 + sum(1 for x in null if x >= i_obs)) / (1 + NPERM_KSG),
            "KSG_null_95": percentile(null, 0.95)}


# ---------------------------------------------------------------- xlsx (standard library)

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def col_of(ref: str) -> str:
    return "".join(ch for ch in ref if ch.isalpha())


def row_of(ref: str) -> int:
    return int("".join(ch for ch in ref if ch.isdigit()))


def read_xlsx_sheet(path: Path, sheet: str) -> dict:
    """Returns {row: {column letter: value}} of one sheet; numbers as float, shared strings as str."""
    with zipfile.ZipFile(path) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
                ss.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        target = None
        for s in wb.find("m:sheets", NS):
            if s.get("name") == sheet:
                target = rels[s.get(RID)]
        if target is None:
            raise SystemExit(f"sheet {sheet!r} not found")
        target = target.lstrip("/")
        if not target.startswith("xl/"):
            target = "xl/" + target
        root = ET.fromstring(z.read(target))
    out: dict = {}
    for c in root.iter("{%s}c" % NS["m"]):
        v = c.find("m:v", NS)
        if v is None or v.text is None:
            continue
        x = v.text
        val = ss[int(x)] if c.get("t") == "s" else (x if c.get("t") == "str" else float(x))
        out.setdefault(row_of(c.get("r")), {})[col_of(c.get("r"))] = val
    return out


def load_kasthuri(fetch):
    p = fetch(DZ_URL, INPUTS / DZ_FILE, DZ_SHA)
    sheet = read_xlsx_sheet(p, "Figure 8")
    pairs = []
    for r in sorted(sheet):
        row = sheet[r]
        if all(isinstance(row.get(c), float) for c in "LMNOPQRSTU"):
            pairs.append({"syn1": int(row["L"]), "axon1": int(row["M"]), "dend1": int(row["N"]),
                          "psd1": row["O"], "vol1": row["P"],
                          "syn2": int(row["Q"]), "axon2": int(row["R"]), "dend2": int(row["S"]),
                          "psd2": row["T"], "vol2": row["U"]})
    return pairs


def kasthuri_groups(pairs):
    """Groups by (axon, dendrite); returns {key: [pair indices]} and the composition {group size: count}."""
    groups: dict = {}
    syns: dict = {}
    for i, p in enumerate(pairs):
        if (p["axon1"], p["dend1"]) != (p["axon2"], p["dend2"]):
            raise SystemExit(f"pair {i} is not same-axon same-dendrite")
        key = (p["axon1"], p["dend1"])
        groups.setdefault(key, []).append(i)
        syns.setdefault(key, set()).update((p["syn1"], p["syn2"]))
    comp: dict = {}
    for key, idx in groups.items():
        k = len(syns[key])
        if len(idx) != k * (k - 1) // 2:
            raise SystemExit(f"group {key}: {len(idx)} pairs for {k} synapses")
        comp[k] = comp.get(k, 0) + 1
    return groups, dict(sorted(comp.items()))


# ---------------------------------------------------------------- main

def main():
    q = load_q085()
    RESULTS.mkdir(exist_ok=True)
    out: dict = {"seed": SEED, "nboot": NBOOT, "nperm_gauss": NPERM_G, "nperm_ksg": NPERM_KSG,
                 "ksg_k": KSG_K, "ksg_orientations": N_ORIENT}
    rows = []

    def rng_for(row_id):
        # Amendment A2: one generator per row, so that adding or removing a row does not move the others
        return random.Random(f"{SEED}-{row_id}")

    def add(row_id, dataset, measure, res, gate_ok):
        res = dict(res)
        res.update({"row": row_id, "dataset": dataset, "measure": measure, "gate_passed": gate_ok})
        rows.append(res)
        out.setdefault("rows", {})[row_id] = res

    # ---- D1 Bartol
    trials, syn2ax, blend_sha = q.load_bartol()
    groups = q.find_groups(syn2ax)
    pairs, triplet, _dropped = q.select_pairs(groups, trials)

    def hv(s):
        return q.head_volume(trials, s, "mean")

    med = st.median(q.pair_cv([hv(a), hv(b)]) for _, (a, b) in pairs)
    g1 = abs(med - q.PAPER_CV) <= 0.0005
    out["gate_G1_bartol"] = {"median_CV": med, "pass": g1}

    def rel_sd(s):
        ts = trials[1:] if s == q.SIGN_ERROR[0] else trials
        v = [t[s][0] for t in ts]
        return st.stdev(v) / st.fmean(v)

    bp = [(math.log(hv(a)), math.log(hv(b))) for _, (a, b) in pairs]
    mv = [(rel_sd(a) ** 2 + rel_sd(b) ** 2) / 4 for _, (a, b) in pairs]
    r1 = estimate(bp, [[i] for i in range(len(bp))], rng_for("R1"), do_ksg=False, meas_var=mv)
    r1["pairs"] = [[ax, a, b] for ax, (a, b) in pairs]
    add("R1", "Bartol 2015, rat CA1", "spine head volume, ten pairs a-j", r1, g1)

    # Amendment A1 (post hoc, after R1 was seen): nine pairs without the far-off-diagonal pair sy048PM/sy131P
    nine = [i for i, (_, (a, b)) in enumerate(pairs) if q.SIGN_ERROR[0] not in (a, b)]
    add("R1b", "Bartol 2015, rat CA1", "spine head volume, nine pairs (a-j without sy048PM/sy131P) [A1, post hoc]",
        estimate([bp[i] for i in nine], [[j] for j in range(len(nine))], rng_for("R1b"), do_ksg=False), g1)

    ax_t, (x, y, z) = triplet
    tp = [(math.log(hv(u)), math.log(hv(v))) for u, v in ((x, z), (x, y), (y, z))]
    bp13 = bp + tp
    cl13 = [[i] for i in range(len(bp))] + [[len(bp), len(bp) + 1, len(bp) + 2]]
    add("R1a", "Bartol 2015, rat CA1", "spine head volume, 13 pairs (a-j + triplet k-m)",
        estimate(bp13, cl13, rng_for("R1a"), do_ksg=False), g1)

    # R2 control: same axon, different dendrite
    t1 = trials[0]

    def valid(s):
        if s == q.SIGN_ERROR[0]:
            return all(not t[s][1] and t[s][0] > 0 for t in trials[1:])
        return s in t1 and not t1[s][1] and t1[s][0] > 0

    by_axon: dict = {}
    for s, axs in syn2ax.items():
        if valid(s):
            by_axon.setdefault(next(iter(axs)), []).append(s)
    ctrl, ctrl_cl = [], []
    for ax in sorted(by_axon):
        ss = sorted(by_axon[ax])
        idx = []
        for i in range(len(ss)):
            for j in range(i + 1, len(ss)):
                if ss[i][:5] != ss[j][:5]:
                    idx.append(len(ctrl))
                    ctrl.append((math.log(hv(ss[i])), math.log(hv(ss[j]))))
        if idx:
            ctrl_cl.append(idx)
    if len(ctrl) >= 5:
        add("R2", "Bartol 2015, rat CA1", "control: same axon, different dendrite",
            estimate(ctrl, ctrl_cl, rng_for("R2"), do_ksg=False), g1)
    else:
        out["R2_control_pairs"] = len(ctrl)
    out["R2_control_counts"] = {"pairs": len(ctrl), "axons": len(ctrl_cl)}

    # ---- D2 Dorkenwald
    drows, conns = q.load_dorkenwald()
    dual = {k: v for k, v in conns.items() if len(v) == 2}
    multi = {k: v for k, v in conns.items() if len(v) >= 2}

    def ordered(v):
        return sorted(v, key=lambda r: int(r["id"]))

    vol = [[float(r["spine_vol_um3"]) for r in ordered(v)] for v in dual.values()]
    g2 = {"dual_connections": len(dual)}
    g2["r_vol_mirrored"] = sym_r([p[0] for p in vol], [p[1] for p in vol])
    g2["r_vol_id_order"] = pearson([p[0] for p in vol], [p[1] for p in vol])
    g2["r_logvol_mirrored"] = sym_r([math.log(p[0]) for p in vol], [math.log(p[1]) for p in vol])
    g2["r_logvol_id_order"] = pearson([math.log(p[0]) for p in vol], [math.log(p[1]) for p in vol])
    readings = ["r_vol_mirrored", "r_vol_id_order", "r_logvol_mirrored", "r_logvol_id_order"]
    g2["readings_within_tolerance"] = [k for k in readings if abs(g2[k] - DORK_R) <= DORK_TOL]
    g2["pass"] = len(dual) == 160 and bool(g2["readings_within_tolerance"])
    out["gate_G2_dorkenwald"] = g2

    dp = [(math.log(p[0]), math.log(p[1])) for p in vol]
    add("R3", "Dorkenwald 2022, mouse V1 L2/3", "spine head volume, 160 dual connections",
        estimate(dp, [[i] for i in range(len(dp))], rng_for("R3"), do_ksg=True), g2["pass"])
    cl = [[math.log(float(r["cleft_vx"])) for r in ordered(v)] for v in dual.values()]
    add("R3a", "Dorkenwald 2022, mouse V1 L2/3", "cleft size, 160 dual connections",
        estimate([tuple(p) for p in cl], [[i] for i in range(len(cl))], rng_for("R3a"), do_ksg=False), g2["pass"])
    mp, mcl = [], []
    for v in multi.values():
        vv = [math.log(float(r["spine_vol_um3"])) for r in ordered(v)]
        idx = []
        for i in range(len(vv)):
            for j in range(i + 1, len(vv)):
                idx.append(len(mp))
                mp.append((vv[i], vv[j]))
        mcl.append(idx)
    add("R3b", "Dorkenwald 2022, mouse V1 L2/3", f"spine head volume, all {len(multi)} connections with >=2 synapses",
        estimate(mp, mcl, rng_for("R3b"), do_ksg=False), g2["pass"])

    # ---- D3 Kasthuri via Dvorkin and Ziv
    kp = load_kasthuri(q.fetch)
    kg, comp = kasthuri_groups(kp)
    g3 = {"pairs": len(kp), "groups": len(kg), "composition": comp,
          "r_psd_sheet_order": pearson([p["psd1"] for p in kp], [p["psd2"] for p in kp]),
          "r_psd_mirrored": sym_r([p["psd1"] for p in kp], [p["psd2"] for p in kp]),
          "r_logpsd_sheet_order": pearson([math.log(p["psd1"]) for p in kp], [math.log(p["psd2"]) for p in kp]),
          "r_logpsd_mirrored": sym_r([math.log(p["psd1"]) for p in kp], [math.log(p["psd2"]) for p in kp])}
    g3["pass"] = (len(kp) == 124 and len(kg) == 85 and comp == KAST_COMPOSITION
                  and abs(g3["r_psd_sheet_order"] - KAST_R) <= KAST_TOL)
    out["gate_G3_kasthuri"] = g3
    kcl = list(kg.values())
    kpsd = [(math.log(p["psd1"]), math.log(p["psd2"])) for p in kp]
    add("R4", "Kasthuri 2015, mouse S1 (pairs of Dvorkin and Ziv 2016)", "PSD size, 124 pairs in 85 groups",
        estimate(kpsd, kcl, rng_for("R4"), do_ksg=True), g3["pass"])
    kvol = [(math.log(p["vol1"]), math.log(p["vol2"])) for p in kp]
    add("R4a", "Kasthuri 2015, mouse S1 (pairs of Dvorkin and Ziv 2016)", "spine volume, 124 pairs in 85 groups",
        estimate(kvol, kcl, rng_for("R4a"), do_ksg=False), g3["pass"])
    exact = [idx[0] for idx in kcl if len(idx) == 1]
    add("R4b", "Kasthuri 2015, mouse S1 (pairs of Dvorkin and Ziv 2016)",
        f"PSD size, {len(exact)} groups that are exact pairs",
        estimate([kpsd[i] for i in exact], [[j] for j in range(len(exact))], rng_for("R4b"), do_ksg=False), g3["pass"])

    out["R5_capacity_bits"] = CAPACITY_BITS
    out["inputs"] = {"bartol_tarball_sha256": q.BARTOL_SHA, "blend_trial1_sha256": blend_sha,
                     "dorkenwald_sha256": q.DORK_SHA, "dvorkin_ziv_s1_data_sha256": DZ_SHA}
    out["words"] = words(out)

    (RESULTS / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    write_rows(rows)
    print_summary(out, rows)


def words(out):
    """Applies the fixed wording rules W1-W4 of PROTOCOL.md."""
    R = out["rows"]
    w = {}
    for k in ("R1", "R3", "R4"):
        w[f"W1_{k}"] = "distinguishable from zero" if R[k]["distinguishable_from_zero"] else "not distinguished from zero"
    for k in ("R3", "R4"):
        lo, hi = R[k]["I_G_ci"]
        w[f"W2_{k}"] = "agrees" if lo <= R[k]["KSG_corrected"] <= hi else "disagrees"
    w["W3"] = ("below the capacity count" if R["R1"]["I_G_ci"][1] < CAPACITY_BITS
               else "not told apart from the capacity count")
    pairs = (("R1", "R3"), ("R1", "R4"), ("R3", "R4"))
    w["W4"] = {}
    for x, y in pairs:
        (xl, xh), (yl, yh) = R[x]["I_G_ci"], R[y]["I_G_ci"]
        w["W4"][f"{x}_vs_{y}"] = ("higher" if xl > yh else "lower" if xh < yl else "intervals overlap")
    return w


FIELDS = ["row", "dataset", "measure", "gate_passed", "n_pairs", "n_clusters", "r", "r_ci", "I_G", "I_G_ci",
          "I_G_null_mean", "I_G_corrected", "p_perm", "distinguishable_from_zero", "I_history_model",
          "r_meas_corrected", "I_G_meas_corrected", "KSG", "KSG_null_mean", "KSG_corrected", "KSG_p_perm"]


def fmt(v):
    if isinstance(v, float):
        return f"{v:.4f}"
    if isinstance(v, list):
        return "–".join(fmt(x) for x in v)
    return "" if v is None else str(v)


def write_rows(rows):
    with (RESULTS / "rows.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for r in rows:
            w.writerow([fmt(r.get(k)) for k in FIELDS])


def print_summary(out, rows):
    print("gates:", {k: out[k]["pass"] for k in ("gate_G1_bartol", "gate_G2_dorkenwald", "gate_G3_kasthuri")})
    for r in rows:
        extra = f"  KSG {r['KSG_corrected']:.3f} (p {r['KSG_p_perm']:.3f})" if "KSG" in r else ""
        print(f"{r['row']:4} n={r['n_pairs']:3} r={r['r']:.3f} [{r['r_ci'][0]:.3f}, {r['r_ci'][1]:.3f}]  "
              f"I_G={r['I_G']:.3f} [{r['I_G_ci'][0]:.3f}, {r['I_G_ci'][1]:.3f}] p={r['p_perm']:.4f}{extra}  "
              f"{r['measure']}")
    print("words:", json.dumps(out["words"]))


if __name__ == "__main__":
    main()

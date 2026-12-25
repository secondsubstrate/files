"""Q-165: the open synapse tables of Liu et al. 2022 (Zenodo 6681172) with the animal as the unit.

Everything computed here is fixed in PREREGISTRATION.md (commit ce0f3c49). The script reads the six
files from the shared cache (data_files.csv gives path and SHA-256), and writes blocks.csv,
animals.csv and results.csv next to itself. There are no random numbers.

Usage (from the repository root):
  uv run --with numpy==2.4.6 --with scipy==1.17.1 --with xlrd==2.0.1 \
      python -I research/q-165-a1-fear-synapses/analysis.py
"""
from __future__ import annotations

import csv
import hashlib
import itertools
import math
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, stats

HERE = Path(__file__).resolve().parent
KB = Path.home() / "second-substrate-kb"
GROUPS = ("control", "conditioned")
Z95 = stats.norm.ppf(0.95)


# ---------------------------------------------------------------- small-sample tools

def exact_mwu(x, y) -> float:
    """Exact two-sided Mann-Whitney p: 2 * min(lower tail, upper tail) of the rank sum, capped at 1."""
    x, y = list(x), list(y)
    ranks = stats.rankdata(x + y)
    n = len(x)
    observed = ranks[:n].sum()
    sums = np.array([sum(c) for c in itertools.combinations(ranks, n)])
    lower = np.mean(sums <= observed + 1e-9)
    upper = np.mean(sums >= observed - 1e-9)
    return float(min(1.0, 2 * min(lower, upper)))


def perm_test(a, b) -> tuple[float, float]:
    """Exact two-sided permutation p for the difference in means, and its smallest possible value."""
    a, b = list(a), list(b)
    pooled = np.array(a + b, dtype=float)
    n = len(a)
    total = pooled.sum()
    observed = abs(np.mean(b) - np.mean(a))
    count = 0
    splits = 0
    for idx in itertools.combinations(range(len(pooled)), n):
        s = pooled[list(idx)].sum()
        diff = abs((total - s) / (len(pooled) - n) - s / n)
        count += diff >= observed - 1e-12
        splits += 1
    smallest = (2 if len(a) == len(b) else 1) / splits
    return count / splits, smallest


def animal_means_interval(a, b) -> dict:
    """M2: difference of group means of animal values, pooled-variance t interval, df = G - 2."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    df = len(a) + len(b) - 2
    delta = b.mean() - a.mean()
    ss = ((a - a.mean()) ** 2).sum() + ((b - b.mean()) ** 2).sum()
    s_a = math.sqrt(ss / df) if df > 0 else float("nan")
    se = s_a * math.sqrt(1 / len(a) + 1 / len(b))
    t = stats.t.ppf(0.975, df) if df > 0 else float("nan")
    return {"delta": delta, "s_a": s_a, "se": se, "df": df, "lo": delta - t * se, "hi": delta + t * se}


def reml_random_intercept(y, group, cluster) -> dict:
    """M1: y = mu + beta*group + u_cluster + e, REML by profiling theta = var_u / var_e >= 0."""
    y = np.asarray(y, float)
    g = np.asarray(group, float)
    labels = sorted(set(cluster))
    z = np.array([[1.0 if c == lab else 0.0 for lab in labels] for c in cluster])
    x = np.column_stack([np.ones_like(y), g])
    n, p = x.shape

    def fit(theta):
        v = np.eye(n) + theta * z @ z.T
        vi = np.linalg.inv(v)
        xtvx = x.T @ vi @ x
        beta = np.linalg.solve(xtvx, x.T @ vi @ y)
        r = y - x @ beta
        s2 = float(r @ vi @ r) / (n - p)
        crit = (n - p) * math.log(s2) + np.linalg.slogdet(v)[1] + np.linalg.slogdet(xtvx)[1]
        return crit, beta, s2, xtvx

    res = optimize.minimize_scalar(lambda t: fit(math.exp(t))[0], bounds=(-14, 14), method="bounded",
                                   options={"xatol": 1e-10})
    theta = math.exp(res.x)
    boundary = False
    if fit(0.0)[0] <= res.fun + 1e-9 or theta < 1e-5:
        theta, boundary = 0.0, True
    _, beta, s2, xtvx = fit(theta)
    cov = np.linalg.inv(xtvx) * s2
    df = len(labels) - 2
    se = math.sqrt(cov[1, 1])
    t = stats.t.ppf(0.975, df)
    return {"beta": float(beta[1]), "se": se, "df": df, "lo": float(beta[1]) - t * se, "hi": float(beta[1]) + t * se,
            "sigma_u": math.sqrt(theta * s2), "sigma_e": math.sqrt(s2), "theta": theta, "boundary": boundary}


def boot_enum(a, b) -> dict:
    """Cluster bootstrap with the animal as the cluster, every resample enumerated."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ma = [np.mean(c) for c in itertools.product(a, repeat=len(a))]
    mb = [np.mean(c) for c in itertools.product(b, repeat=len(b))]
    diffs = np.sort(np.array([y - x for x in ma for y in mb]))
    return {"n": len(diffs), "mean": float(diffs.mean()),
            "lo": float(np.percentile(diffs, 2.5)), "hi": float(np.percentile(diffs, 97.5))}


def n0(delta: float):
    """Q-138 closed form, K = 2, q = 1: synapses per animal for 95% correct, no animal-level spread."""
    if delta == 0:
        return "unbounded"
    return math.ceil(2 * (Z95 / abs(delta)) ** 2)


def p_pair(delta_raw: float, tau: float, s_w: float, n: float) -> float:
    """P(naming the trained animal of a pair) with n synapses per animal and animal-level SD tau."""
    var = 2 * (tau ** 2 + (s_w ** 2 / n if math.isfinite(n) else 0.0))
    if var == 0:
        return 1.0 if delta_raw != 0 else 0.5
    return float(stats.norm.cdf(abs(delta_raw) / math.sqrt(var)))


def n1(delta_raw: float, tau: float, s_w: float):
    """Smallest n with p_pair >= 0.95, or 'unreachable'."""
    if delta_raw == 0:
        return "unbounded"
    room = delta_raw ** 2 / (2 * Z95 ** 2) - tau ** 2
    if room <= 0:
        return "unreachable"
    n = math.ceil(s_w ** 2 / room)
    while n > 1 and p_pair(delta_raw, tau, s_w, n - 1) >= 0.95:
        n -= 1
    while p_pair(delta_raw, tau, s_w, n) < 0.95:
        n += 1
    return n


def animals_for_power(effect: float, alpha: float = 0.05, power: float = 0.8, cap: int = 100000):
    """Smallest animals per group for a two-sided two-sample t test (noncentral t).

    The search starts just below the normal-approximation answer and walks up, so the noncentral t
    routine is only used near the threshold, where it is accurate.
    """
    effect = abs(effect)
    if effect == 0 or not math.isfinite(effect):
        return "unbounded"

    def pw(n):
        df = 2 * n - 2
        tc = stats.t.ppf(1 - alpha / 2, df)
        nc = effect * math.sqrt(n / 2)
        return 1 - stats.nct.cdf(tc, df, nc) + stats.nct.cdf(-tc, df, nc)

    approx = 2 * ((stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(power)) / effect) ** 2
    if approx > cap:
        return f">{cap}"
    n = max(2, math.floor(approx) - 2)
    while n > 2 and pw(n) >= power:
        n -= 1
    while pw(n) < power:
        n += 1
    return n


# ---------------------------------------------------------------- measures per block

def msb_measures(index: np.ndarray) -> dict:
    """index: MSB (or MSS) index per synapse, NaN where not a number."""
    valid = index[np.isfinite(index)]
    n = len(valid)
    ids, counts = np.unique(valid[valid != 0], return_counts=True)
    return {"n_valid": n, "n_excluded": int(len(index) - n),
            "d1": 100 * float((valid != 0).sum()) / n, "d2": 100 * len(ids) / n,
            "n_objects": len(ids), "n_in_objects": int((valid != 0).sum()),
            "n_singletons": int((counts == 1).sum()),
            "gt2_share": 100 * float((counts > 2).sum()) / len(ids) if len(ids) else float("nan")}


def size_measures(values: np.ndarray) -> dict:
    ok = np.isfinite(values) & (values > 0)
    v = values[ok]
    x = np.log(v)
    return {"n_valid": len(v), "n_excluded": int(len(values) - len(v)), "x": x,
            "mean_ln": float(x.mean()), "sd_ln": float(x.std(ddof=1)),
            "median": float(np.median(v)), "mean": float(v.mean())}


def pooled_sd(blocks: list[dict], key: str = "x") -> float:
    num = sum(((b[key] - b[key].mean()) ** 2).sum() for b in blocks)
    den = sum(len(b[key]) - 1 for b in blocks)
    return math.sqrt(num / den)


def unit_analysis(blocks: list[dict], value_key: str, weight_key: str | None = None) -> dict:
    """Block-level and animal-level comparison of one per-block number y_b.

    blocks: dicts with 'animal', 'group' and the value. Returns the pieces named in the preregistration.
    """
    out: dict = {}
    by_group = {g: [b[value_key] for b in blocks if b["group"] == g] for g in GROUPS}
    out["block_n"] = {g: len(v) for g, v in by_group.items()}
    out["block_mean"] = {g: float(np.mean(v)) for g, v in by_group.items()}
    out["block_mwu_p"] = exact_mwu(by_group["control"], by_group["conditioned"])
    animals = {}
    for b in blocks:
        animals.setdefault(b["animal"], {"group": b["group"], "values": [], "weights": []})
        animals[b["animal"]]["values"].append(b[value_key])
        animals[b["animal"]]["weights"].append(b[weight_key] if weight_key else 1.0)
    for a in animals.values():
        a["mean"] = float(np.mean(a["values"]))
        a["weighted"] = float(np.average(a["values"], weights=a["weights"]))
    out["animals"] = animals
    for kind in ("mean", "weighted"):
        ctrl = [a[kind] for a in animals.values() if a["group"] == "control"]
        cond = [a[kind] for a in animals.values() if a["group"] == "conditioned"]
        key = "m2" if kind == "mean" else "m2_weighted"
        out[key] = animal_means_interval(ctrl, cond)
        if kind == "mean":
            out["perm_p"], out["perm_p_min"] = perm_test(ctrl, cond)
            out["separated"] = ("conditioned above control" if min(cond) > max(ctrl)
                                else "conditioned below control" if max(cond) < min(ctrl) else "overlap")
            out["ctrl"], out["cond"] = ctrl, cond
    if len(blocks) > len(animals):
        out["m1"] = reml_random_intercept([b[value_key] for b in blocks],
                                          [1.0 if b["group"] == "conditioned" else 0.0 for b in blocks],
                                          [b["animal"] for b in blocks])
    else:
        out["m1"] = None
    wide = out["m2"]
    if out["m1"] and (out["m1"]["hi"] - out["m1"]["lo"]) > (wide["hi"] - wide["lo"]):
        wide = {"lo": out["m1"]["lo"], "hi": out["m1"]["hi"], "source": "M1"}
    else:
        wide = {"lo": wide["lo"], "hi": wide["hi"], "source": "M2"}
    wide["excludes_zero"] = bool(wide["lo"] > 0 or wide["hi"] < 0)
    out["wide"] = wide
    return out


def naive_synapse_tests(blocks: list[dict], key: str = "x") -> dict:
    """What a count over synapses would say: Welch t and Mann-Whitney (normal approximation, ties corrected)."""
    c = np.concatenate([b[key] for b in blocks if b["group"] == "control"])
    t = np.concatenate([b[key] for b in blocks if b["group"] == "conditioned"])
    welch = stats.ttest_ind(t, c, equal_var=False)
    ranks = stats.rankdata(np.concatenate([c, t]))
    n1_, n2_ = len(c), len(t)
    u = ranks[n1_:].sum() - n2_ * (n2_ + 1) / 2
    sigma = math.sqrt(n1_ * n2_ * (n1_ + n2_ + 1) / 12 * stats.tiecorrect(ranks))
    z = (u - n1_ * n2_ / 2) / sigma
    return {"n_control": n1_, "n_conditioned": n2_, "diff_means": float(t.mean() - c.mean()),
            "welch_t": float(welch.statistic), "welch_p": float(welch.pvalue),
            "mwu_z": float(z), "mwu_log10_p": float((stats.norm.logsf(abs(z)) + math.log(2)) / math.log(10)),
            "auc": float(u / (n1_ * n2_))}


def sorted_match(ours: list[float], table: list[float]) -> dict:
    o, t = np.sort(np.asarray(ours, float)), np.sort(np.asarray(table, float))
    return {"max_abs_dev": float(np.max(np.abs(o - t))), "ours_sorted": o.tolist(), "table_sorted": t.tolist()}


# ---------------------------------------------------------------- reading the files

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def numeric_column(sheet, col: int) -> np.ndarray:
    out = np.full(sheet.nrows - 1, np.nan)
    for r in range(1, sheet.nrows):
        t = sheet.cell_type(r, col)
        v = sheet.cell_value(r, col)
        if t == 2:
            out[r - 1] = v
        elif t == 1:
            try:
                out[r - 1] = float(v)
            except ValueError:
                pass
    return out


def load_blocks() -> list[dict]:
    import xlrd

    blocks = []
    for f in csv.DictReader(open(HERE / "data_files.csv")):
        path = KB / f["cache_path"].removeprefix("kb:")
        if sha256(path) != f["sha256"]:
            raise SystemExit(f"SHA-256 mismatch for {f['file']}")
        book = xlrd.open_workbook(str(path), on_demand=True)
        for name in book.sheet_names():
            sh = book.sheet_by_name(name)
            header = [str(sh.cell_value(0, c)) for c in range(sh.ncols)]
            header = ["surface_area" if h == "surface_are" else h for h in header]
            block = {"animal": f["animal"], "group": f["group"], "block": name, "n_rows": sh.nrows - 1}
            for col in ("surface_area", "volume", "MSB index", "MSS index", "mito_num_bouton", "inhibitory"):
                block[col] = numeric_column(sh, header.index(col)) if col in header else None
            blocks.append(block)
            book.unload_sheet(name)
    return blocks


def table_s1() -> dict:
    t: dict = {}
    for r in csv.DictReader(open(HERE / "table_s1_blocks.csv")):
        t.setdefault((r["figure"], r["item"], r["group"]), []).append(float(r["value"]))
    return t


# ---------------------------------------------------------------- output helpers

class Results:
    def __init__(self):
        self.rows: list[tuple[str, str, str]] = []

    def add(self, key: str, value, note: str = ""):
        if isinstance(value, bool):
            text = "yes" if value else "no"
        elif isinstance(value, (int, np.integer)):
            text = str(int(value))
        elif isinstance(value, (float, np.floating)):
            text = f"{float(value):.6g}"
        else:
            text = str(value)
        self.rows.append((key, text, note))
        print(f"{key:58s} {text:>16s}  {note}")

    def write(self, path: Path):
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["key", "value", "note"])
            w.writerows(self.rows)


def report_unit(res: Results, prefix: str, u: dict, unit: str):
    for g in GROUPS:
        res.add(f"{prefix}.blocks.n.{g}", u["block_n"][g])
        res.add(f"{prefix}.blocks.mean.{g}", u["block_mean"][g], unit)
    res.add(f"{prefix}.blocks.mwu_exact_p", u["block_mwu_p"], "blocks as independent units (the article's unit)")
    for name, a in sorted(u["animals"].items()):
        res.add(f"{prefix}.animal.{name}.mean_of_blocks", a["mean"], f"{a['group']}; {len(a['values'])} block(s); {unit}")
        res.add(f"{prefix}.animal.{name}.synapse_weighted", a["weighted"], unit)
    res.add(f"{prefix}.animals.order", u["separated"])
    res.add(f"{prefix}.animals.perm_p", u["perm_p"], "exact permutation test on animal values")
    res.add(f"{prefix}.animals.perm_p_smallest_possible", u["perm_p_min"])
    m2 = u["m2"]
    res.add(f"{prefix}.M2.delta", m2["delta"], f"conditioned minus control; {unit}")
    res.add(f"{prefix}.M2.s_a", m2["s_a"], "pooled SD of animal values within group")
    res.add(f"{prefix}.M2.df", m2["df"])
    res.add(f"{prefix}.M2.lo", m2["lo"])
    res.add(f"{prefix}.M2.hi", m2["hi"])
    res.add(f"{prefix}.M2_weighted.delta", u["m2_weighted"]["delta"], "animal values weighted by synapse count")
    res.add(f"{prefix}.M2_weighted.lo", u["m2_weighted"]["lo"])
    res.add(f"{prefix}.M2_weighted.hi", u["m2_weighted"]["hi"])
    if u["m1"]:
        m1 = u["m1"]
        res.add(f"{prefix}.M1.beta", m1["beta"], "REML, animal as random intercept")
        res.add(f"{prefix}.M1.se", m1["se"])
        res.add(f"{prefix}.M1.lo", m1["lo"])
        res.add(f"{prefix}.M1.hi", m1["hi"])
        res.add(f"{prefix}.M1.sigma_animal", m1["sigma_u"])
        res.add(f"{prefix}.M1.sigma_block", m1["sigma_e"])
        res.add(f"{prefix}.M1.at_boundary", m1["boundary"], "yes: between-animal variance estimated as zero")
    res.add(f"{prefix}.interval_for_text.source", u["wide"]["source"], "the wider of M1 and M2")
    res.add(f"{prefix}.interval_for_text.lo", u["wide"]["lo"])
    res.add(f"{prefix}.interval_for_text.hi", u["wide"]["hi"])
    res.add(f"{prefix}.interval_for_text.excludes_zero", u["wide"]["excludes_zero"])


def size_block(res: Results, prefix: str, blocks: list[dict], unit_note: str) -> dict:
    """Measure A and its consequences for one set of blocks carrying 'x' (log size), 'y', 'n'."""
    s_w = pooled_sd(blocks)
    u = unit_analysis(blocks, "y", "n")
    res.add(f"{prefix}.s_w", s_w, "pooled within-block SD of ln size (the between-synapse unit)")
    report_unit(res, prefix, u, unit_note)
    delta = u["m2"]["delta"]
    res.add(f"{prefix}.delta_std", delta / s_w, "standardised shift: M2 delta / s_w")
    res.add(f"{prefix}.delta_std.lo", u["wide"]["lo"] / s_w)
    res.add(f"{prefix}.delta_std.hi", u["wide"]["hi"] / s_w)
    res.add(f"{prefix}.ratio_of_geometric_means", math.exp(delta), "conditioned / control")
    res.add(f"{prefix}.ratio_of_geometric_means.lo", math.exp(u["wide"]["lo"]))
    res.add(f"{prefix}.ratio_of_geometric_means.hi", math.exp(u["wide"]["hi"]))
    tau = u["m2"]["s_a"]
    df = u["m2"]["df"]
    res.add(f"{prefix}.tau", tau, "SD of animal values within group (pooled)")
    res.add(f"{prefix}.tau_std", tau / s_w, "in between-synapse units")
    res.add(f"{prefix}.tau_std.lo", tau / s_w * math.sqrt(df / stats.chi2.ppf(0.975, df)))
    res.add(f"{prefix}.tau_std.hi", tau / s_w * math.sqrt(df / stats.chi2.ppf(0.025, df)))
    if u["m1"]:
        res.add(f"{prefix}.M1.sigma_animal_std", u["m1"]["sigma_u"] / s_w)
        res.add(f"{prefix}.M1.sigma_block_std", u["m1"]["sigma_e"] / s_w)
    return {"u": u, "s_w": s_w, "delta": delta, "tau": tau}


# ---------------------------------------------------------------- main

def main() -> int:
    res = Results()
    blocks = load_blocks()
    s1 = table_s1()

    # ---- per-block measures
    rows = []
    for b in blocks:
        row = {"animal": b["animal"], "group": b["group"], "block": b["block"], "n_rows": b["n_rows"]}
        a = size_measures(b["surface_area"])
        b["x"], b["y"], b["n"] = a["x"], a["mean_ln"], a["n_valid"]
        b["y_raw"] = a["mean"]
        row.update(n_size=a["n_valid"], n_size_excluded=a["n_excluded"], mean_ln_area=a["mean_ln"],
                   sd_ln_area=a["sd_ln"], median_area_um2=a["median"], mean_area_um2=a["mean"])
        v = size_measures(b["volume"])
        b["xv"], b["yv"], b["nv"] = v["x"], v["mean_ln"], v["n_valid"]
        row.update(n_volume=v["n_valid"], n_volume_excluded=v["n_excluded"], mean_ln_volume=v["mean_ln"],
                   sd_ln_volume=v["sd_ln"])
        if b["MSB index"] is not None:
            m = msb_measures(b["MSB index"])
            s = msb_measures(b["MSS index"])
            b["msb"], b["mss"] = m, s
            row.update(n_msb_valid=m["n_valid"], n_msb_excluded=m["n_excluded"], msb_d1=m["d1"], msb_d2=m["d2"],
                       n_msb=m["n_objects"], n_synapses_in_msb=m["n_in_objects"], n_msb_singletons=m["n_singletons"],
                       msb_gt2_share=m["gt2_share"], n_mss_valid=s["n_valid"], mss_d1=s["d1"], mss_d2=s["d2"],
                       n_mss=s["n_objects"], n_synapses_in_mss=s["n_in_objects"])
            inh = b["inhibitory"][np.isfinite(b["inhibitory"])]
            b["inhibitory_share"] = 100 * float((inh == 1).mean())
            row.update(inhibitory_share=b["inhibitory_share"])
        if b["mito_num_bouton"] is not None:
            mito = b["mito_num_bouton"]
            area = b["surface_area"]
            ok = np.isfinite(area) & (area > 0) & np.isfinite(mito)
            b["area_mito"] = float(area[ok & (mito > 0)].mean())
            b["area_nomito"] = float(area[ok & (mito == 0)].mean())
            row.update(n_with_bouton_mito=int((ok & (mito > 0)).sum()), n_without_bouton_mito=int((ok & (mito == 0)).sum()),
                       n_mito_excluded=int((~np.isfinite(mito)).sum()),
                       mean_area_with_mito_um2=b["area_mito"], mean_area_without_mito_um2=b["area_nomito"])
        rows.append(row)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(HERE / "blocks.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})

    res.add("input.blocks", len(blocks))
    res.add("input.synapses", sum(b["n_rows"] for b in blocks))
    res.add("input.size_excluded", sum(r["n_size_excluded"] for r in rows), "rows with surface_area not a number or <= 0")
    res.add("input.volume_excluded", sum(r["n_volume_excluded"] for r in rows))
    msb_blocks = [b for b in blocks if b["MSB index"] is not None]
    res.add("input.msb_excluded", sum(b["msb"]["n_excluded"] for b in msb_blocks), "rows with MSB index not a number")
    res.add("input.msb_singletons", sum(b["msb"]["n_singletons"] for b in msb_blocks),
            "nonzero MSB index values carried by one synapse only")

    # ---- reproduction of Table S1
    for fig, item, table_p in (("4F", "MSB synapse", "0.0022"), ("4G", "MSS synapse", "0.5887"),
                               ("S4D", "MSB>2 synapse", "0.0087"), ("S3J", "vesicle cloud area", "0.535"),
                               ("S6E", "shaft synapse", "0.0095")):
        p = exact_mwu(s1[(fig, item, "control")], s1[(fig, item, "conditioned")])
        res.add(f"table_s1.{fig}.mwu_exact_p", p, f"printed in the article: {table_p}")
    candidates = {}
    for d in ("d1", "d2"):
        for label, factor in (("raw", 1.0), ("div075", 1 / 0.75)):
            dev = max(sorted_match([b["msb"][d] * factor for b in msb_blocks if b["group"] == g],
                                   s1[("4F", "MSB synapse", g)])["max_abs_dev"] for g in GROUPS)
            candidates[(d, label, factor)] = dev
            res.add(f"repro.msb.{d}_{label}.max_abs_dev", dev, "percentage points, sorted within group, vs Table S1 4F")
    (best_d, best_label, best_factor), best_dev = min(candidates.items(), key=lambda kv: kv[1])
    reproduced = best_dev <= 0.15
    if not reproduced:
        best_d, best_label, best_factor = "d1", "raw", 1.0
    res.add("repro.msb.chosen_definition", f"{best_d}_{best_label}",
            "d1: share of synapses in an MSB; d2: MSBs per 100 synapses; div075: divided by 0.75")
    res.add("repro.msb.reproduced", reproduced, "max deviation <= 0.15 percentage point")
    ours = np.concatenate([np.sort([b["msb"]["d1"] for b in msb_blocks if b["group"] == g]) for g in GROUPS])
    tab = np.concatenate([np.sort(s1[("4F", "MSB synapse", g)]) for g in GROUPS])
    factor = float((ours * tab).sum() / (ours * ours).sum())
    res.add("repro.msb.d1_best_single_factor", factor, "least squares through zero, Table S1 = factor * d1")
    res.add("repro.msb.d1_best_single_factor.max_abs_residual", float(np.max(np.abs(tab - factor * ours))))
    for b in msb_blocks:
        b["msb_share"] = b["msb"][best_d] * best_factor
        b["mss_share"] = b["mss"][best_d] * best_factor
        b["msb_gt2"] = b["msb"]["gt2_share"]
        b["n_msb_valid"] = b["msb"]["n_valid"]
        b["n_msb_objects"] = b["msb"]["n_objects"]
    dev = max(sorted_match([b["mss_share"] for b in msb_blocks if b["group"] == g],
                           s1[("4G", "MSS synapse", g)])["max_abs_dev"] for g in GROUPS)
    res.add("repro.mss.max_abs_dev", dev, "same definition as chosen for MSB, vs Table S1 4G")
    res.add("repro.mss.reproduced", dev <= 0.15)
    dev = max(sorted_match([b["msb_gt2"] for b in msb_blocks if b["group"] == g],
                           s1[("S4D", "MSB>2 synapse", g)])["max_abs_dev"] for g in GROUPS)
    res.add("repro.msb_gt2.max_abs_dev", dev, "share of MSBs with more than two synapses, vs Table S1 S4D")
    res.add("repro.msb_gt2.reproduced", dev <= 0.15)
    mito_blocks = [b for b in blocks if b["mito_num_bouton"] is not None]
    dev = max(sorted_match([b["area_mito"] for b in mito_blocks],
                           s1[("3D", "PSD area with presynaptic mitochondria", "pooled")])["max_abs_dev"],
              sorted_match([b["area_nomito"] for b in mito_blocks],
                           s1[("3D", "PSD area without presynaptic mitochondria", "pooled")])["max_abs_dev"])
    res.add("repro.psd_area_3D.max_abs_dev", dev, "um2, ten blocks, vs Table S1 3D")
    res.add("repro.psd_area_3D.reproduced", dev <= 0.003)
    dev = max(sorted_match([b["inhibitory_share"] for b in mito_blocks if b["group"] == g],
                           s1[("S6E", "shaft synapse", g)])["max_abs_dev"] for g in GROUPS)
    res.add("repro.shaft_S6E.max_abs_dev", dev, "share of rows with inhibitory = 1 vs Table S1 S6E shaft, ten blocks")
    res.add("repro.shaft_S6E.reproduced", dev <= 0.15)

    # ---- MSB share and its companions: synapse, block, animal
    u_msb = unit_analysis(msb_blocks, "msb_share", "n_msb_valid")
    report_unit(res, "msb", u_msb, "% of synapses")
    table = [[sum(b["msb"]["n_in_objects"] for b in msb_blocks if b["group"] == g),
              sum(b["msb"]["n_valid"] - b["msb"]["n_in_objects"] for b in msb_blocks if b["group"] == g)] for g in GROUPS]
    chi = stats.chi2_contingency(np.array(table), correction=False)
    res.add("msb.synapses.share_d1.control", 100 * table[0][0] / sum(table[0]), "pooled synapses, definition d1, no correction")
    res.add("msb.synapses.share_d1.conditioned", 100 * table[1][0] / sum(table[1]))
    res.add("msb.synapses.chi2", float(chi.statistic), "2 x 2, synapses as independent units")
    res.add("msb.synapses.chi2_log10_p", float(stats.chi2.logsf(chi.statistic, 1) / math.log(10)))
    res.add("msb.animals_for_power_0.8", animals_for_power(u_msb["m2"]["delta"] / u_msb["m2"]["s_a"])
            if u_msb["m2"]["s_a"] > 0 else "s_a = 0", "per group, two-sided t test, alpha 0.05; planning number")
    report_unit(res, "mss", unit_analysis(msb_blocks, "mss_share", "n_msb_valid"), "% of synapses")
    report_unit(res, "msb_gt2", unit_analysis(msb_blocks, "msb_gt2", "n_msb_objects"), "% of MSBs")

    # ---- PSD size: synapse, block, animal
    naive = naive_synapse_tests(blocks)
    for k, v in naive.items():
        res.add(f"size.synapses.{k}", v, "ln PSD area, all synapses as independent units")
    main_size = size_block(res, "size", blocks, "mean ln PSD area (um2)")
    boot = boot_enum(main_size["u"]["ctrl"], main_size["u"]["cond"])
    res.add("size.bootstrap.resamples", boot["n"], "animal as cluster, all resamples enumerated")
    res.add("size.bootstrap.delta_std.lo", boot["lo"] / main_size["s_w"], "2.5th percentile; too narrow with 3 clusters")
    res.add("size.bootstrap.delta_std.hi", boot["hi"] / main_size["s_w"], "97.5th percentile")

    # ---- numbers of synapses and animals
    s_w, delta, tau = main_size["s_w"], main_size["delta"], main_size["tau"]
    wide = main_size["u"]["wide"]
    ends = {"point": delta, "lo": wide["lo"], "hi": wide["hi"]}
    covers_zero = not wide["excludes_zero"]
    for label, d in ends.items():
        res.add(f"size.N0.{label}", n0(d / s_w), "synapses per animal, Q-138 closed form (K = 2), no animal-level spread")
        res.add(f"size.P_ceiling.{label}", p_pair(d, tau, s_w, math.inf), "P(correct) for a pair of animals with unlimited synapses")
        res.add(f"size.N1.{label}", n1(d, tau, s_w), "synapses per animal for 95% with the measured animal-level spread")
    res.add("size.interval_covers_zero", covers_zero, "if yes, the end nearest zero is 'unbounded' in the text")
    res.add("size.N0.at_zero", n0(0.0))
    res.add("size.effect_over_s_a", delta / tau if tau > 0 else "s_a = 0")
    res.add("size.animals_for_power_0.8", animals_for_power(delta / tau) if tau > 0 else "s_a = 0",
            "per group, two-sided t test, alpha 0.05; planning number")
    res.add("design.smallest_p.2v2", 2 / math.comb(4, 2))
    res.add("design.smallest_p.3v3", 2 / math.comb(6, 3))
    res.add("design.smallest_p.4v4", 2 / math.comb(8, 4))

    # ---- sensitivity
    s1_blocks = [b for b in blocks if b["animal"] not in ("C8", "E0")]
    size_block(res, "size_S1_without_C8_E0", s1_blocks, "mean ln PSD area")
    vol_blocks = [dict(b, x=b["xv"], y=b["yv"], n=b["nv"]) for b in blocks]
    size_block(res, "size_S2_volume", vol_blocks, "mean ln PSD volume (um3)")
    res.add("size_S3_weighted.delta_std", main_size["u"]["m2_weighted"]["delta"] / s_w, "animal values weighted by synapse count")
    res.add("size_S3_weighted.delta_std.lo", main_size["u"]["m2_weighted"]["lo"] / s_w)
    res.add("size_S3_weighted.delta_std.hi", main_size["u"]["m2_weighted"]["hi"] / s_w)
    report_unit(res, "size_S4_um2", unit_analysis(blocks, "y_raw", "n"), "mean PSD area, um2")

    # ---- per-animal table
    with open(HERE / "animals.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["animal", "group", "blocks", "synapses", "mean_ln_area", "geometric_mean_area_um2",
                    "mean_ln_area_synapse_weighted", "mean_area_um2", "msb_share", "msb_share_synapse_weighted",
                    "mss_share", "msb_gt2_share"])
        um2 = unit_analysis(blocks, "y_raw", "n")["animals"]
        mss = unit_analysis(msb_blocks, "mss_share", "n_msb_valid")["animals"]
        gt2 = unit_analysis(msb_blocks, "msb_gt2", "n_msb_objects")["animals"]
        for name, a in sorted(main_size["u"]["animals"].items(), key=lambda kv: (GROUPS.index(kv[1]["group"]), kv[0])):
            m = u_msb["animals"].get(name)
            w.writerow([name, a["group"], len(a["values"]), int(sum(a["weights"])), f"{a['mean']:.6g}",
                        f"{math.exp(a['mean']):.6g}", f"{a['weighted']:.6g}", f"{um2[name]['mean']:.6g}",
                        f"{m['mean']:.6g}" if m else "", f"{m['weighted']:.6g}" if m else "",
                        f"{mss[name]['mean']:.6g}" if m else "", f"{gt2[name]['mean']:.6g}" if m else ""])
    res.write(HERE / "results.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Q-078: what prediction error do the ten connections of Holler et al. (Nature 2021) support?

Standard library only. Follows PROTOCOL.md of this folder, section numbers in comments.
Usage: python3 analysis.py            # downloads the two Source Data files, checks SHA-256, writes results/
"""
import csv
import hashlib
import json
import math
import os
import random
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
INPUTS = os.path.join(HERE, "inputs")
RESULTS = os.path.join(HERE, "results")
BASE = "https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-020-03134-2/MediaObjects/"
FILES = {
    "41586_2020_3134_MOESM4_ESM.xlsx": "c0e7c1d76df8f6a1542bd4642830fe6ffd61fa679499c420d184cfe183e3681c",
    "41586_2020_3134_MOESM9_ESM.xlsx": "2240de167a39d15301bce687f6e8e7a3edaa131378d15547c2a39c0e7a58f6ff",
}
SEED = 20261208
N_BOOT = 10000
TOL = 0.05  # relative tolerance of the reproduction (protocol, section 3)

# Journal values: Fig. 3 legend and image, Extended Data Fig. 6 legend (protocol, section 3).
JOURNAL = {
    "fig3c": {"n": 10, "slope": 7.97, "slope_se": 2.44, "spearman_r": 0.73, "p": "0.02"},
    "fig3f": {"n": 16, "slope": 1.09, "slope_se": 0.19, "spearman_r": 0.79, "p": "0.0005"},
    "efig6a": {"n": 10, "slope": 1.04, "slope_se": 0.27},
}


# ---------- inputs ----------

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_inputs(folder=INPUTS, files=FILES, base=BASE):
    """Download each file if absent; stop if a SHA-256 differs from the pinned one."""
    os.makedirs(folder, exist_ok=True)
    paths = {}
    for name, want in files.items():
        path = os.path.join(folder, name)
        if not os.path.exists(path):
            req = urllib.request.Request(base + name, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
        got = sha256(path)
        if got != want:
            raise SystemExit(f"SHA-256 mismatch for {name}: got {got}, want {want}. Not running.")
        paths[name] = path
    return paths


_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def read_xlsx(path):
    """{sheet name: {cell reference: text}} from an .xlsx, using zip + XML only."""
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(_NS + "si"):
            shared.append("".join(t.text or "" for t in si.iter(_NS + "t")))
    names = [s.get("name") for s in ET.fromstring(z.read("xl/workbook.xml")).find(_NS + "sheets")]
    sheet_files = sorted((n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
                         key=lambda n: int(re.findall(r"\d+", n)[0]))
    out = {}
    for name, f in zip(names, sheet_files):
        cells = {}
        for c in ET.fromstring(z.read(f)).iter(_NS + "c"):
            v = c.find(_NS + "v")
            if v is None:
                continue
            cells[c.get("r")] = shared[int(v.text)] if c.get("t") == "s" else v.text
        out[name] = cells
    return out


def column(cells, col, first, last):
    return [float(cells[f"{col}{i}"]) for i in range(first, last + 1)]


def load_data(paths):
    f3 = read_xlsx(paths["41586_2020_3134_MOESM4_ESM.xlsx"])
    e6 = read_xlsx(paths["41586_2020_3134_MOESM9_ESM.xlsx"])
    c, f, e = f3["Fig. 3c"], f3["Fig. 3f"], e6["eFig. 6a"]
    assert c["M2"].startswith("cPSD area") and c["N2"].startswith("mean EPSP"), "unexpected layout of sheet Fig. 3c"
    assert f["C1"].startswith("PSD area") and f["D1"].startswith("estimated Isyn"), "unexpected layout of sheet Fig. 3f"
    assert e["B1"].startswith("cPSD area") and e["C1"].startswith("cumulative Isyn"), "unexpected layout of eFig. 6a"
    labels = [c[f"L{i}"] for i in range(3, 13)]
    # mean of each column of single-trial EPSPs must equal the tabulated mean (consistency of the file)
    trial_means, n_trials = [], []
    for col in "ABCDEFGHIJ":
        v = [float(c[k]) for k in c if re.fullmatch(col + r"\d+", k) and int(k[1:]) >= 3]
        trial_means.append(sum(v) / len(v))
        n_trials.append(len(v))
    return {
        "labels": labels,
        "P": (column(c, "M", 3, 12), column(c, "N", 3, 12)),
        "S": (column(e, "B", 2, 11), column(e, "C", 2, 11)),
        "R": (column(f, "C", 2, 17), column(f, "D", 2, 17)),
        "trial_means": trial_means,
        "n_trials": n_trials,
    }


# ---------- statistics ----------

def mean(v):
    return sum(v) / len(v)


def ols(x, y):
    """Least-squares line y = a + b x. Returns dict with a, b, se_b, s (residual s.d., n-2), sxx, mx, n."""
    n = len(x)
    mx, my = mean(x), mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    b = sxy / sxx
    a = my - b * mx
    sse = sum((yy - a - b * xx) ** 2 for xx, yy in zip(x, y))
    s = math.sqrt(sse / (n - 2)) if n > 2 else float("nan")
    return {"a": a, "b": b, "se_b": s / math.sqrt(sxx) if n > 2 else float("nan"), "s": s, "sxx": sxx, "mx": mx, "n": n}


def pearson(x, y):
    mx, my = mean(x), mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sxx * syy)


def ranks(v):
    """Average ranks (1-based), ties share the mean rank."""
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    return pearson(ranks(x), ranks(y))


def _betacf(a, b, x):
    # continued fraction for the incomplete beta function (modified Lentz)
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 500):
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
        if abs(delta - 1) < 1e-15:
            break
    return h


def betainc(a, b, x):
    """Regularised incomplete beta function I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def t_two_tailed_p(t, df):
    return betainc(df / 2, 0.5, df / (df + t * t))


def t_quantile(p, df):
    """Quantile of Student's t for 0.5 < p < 1, by bisection on the two-tailed P."""
    lo, hi = 0.0, 1e3
    target = 2 * (1 - p)
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_two_tailed_p(mid, df) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def spearman_p_t(r, n):
    if abs(r) >= 1:
        return 0.0
    return t_two_tailed_p(r * math.sqrt((n - 2) / (1 - r * r)), n - 2)


def spearman_p_exact(x, y):
    """Exact two-tailed permutation P of the Spearman correlation, no ties allowed (else None).

    Counts permutations pi of 1..n by T = sum_i i*pi(i); the distribution of T is symmetric about its mean,
    two-tailed P = share of permutations with |T - mean| >= |T_obs - mean|.
    The counts for all subsets are kept as big integers (one 64-bit field per value of T)."""
    n = len(x)
    rx, ry = ranks(x), ranks(y)
    if len(set(rx)) < n or len(set(ry)) < n:
        return None
    t_obs = round(sum(a * b for a, b in zip(rx, ry)))
    field = 64
    counts = [0] * (1 << n)
    counts[0] = 1
    # process masks in increasing order: every superset is larger than its subset
    for mask in range(1 << n):
        cur = counts[mask]
        if not cur:
            continue
        k = bin(mask).count("1") + 1  # position that gets the next value
        for j in range(n):
            if not mask & (1 << j):
                counts[mask | (1 << j)] += cur << (field * k * (j + 1))
        if mask != (1 << n) - 1:
            counts[mask] = 0
    full = counts[(1 << n) - 1]
    t_mean = n * (n + 1) ** 2 / 4
    dev = abs(t_obs - t_mean)
    total = hits = 0
    t = 0
    m = (1 << field) - 1
    while full:
        cnt = full & m
        if cnt:
            total += cnt
            if abs(t - t_mean) >= dev - 1e-9:
                hits += cnt
        full >>= field
        t += 1
    assert total == math.factorial(n)
    return hits / total


def percentile(sorted_v, q):
    """Linear interpolation between order statistics (the default of numpy.percentile); q in [0, 100]."""
    pos = (len(sorted_v) - 1) * q / 100
    lo = math.floor(pos)
    hi = min(lo + 1, len(sorted_v) - 1)
    return sorted_v[lo] + (sorted_v[hi] - sorted_v[lo]) * (pos - lo)


def bootstrap_correlations(x, y, n_boot=N_BOOT, seed=SEED):
    """Section 4.1: resample connections with replacement; percentile intervals for Spearman and Pearson r."""
    rng = random.Random(seed)
    n = len(x)
    out = {"spearman": [], "pearson": []}
    degenerate = 0
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        xs, ys = [x[i] for i in idx], [y[i] for i in idx]
        rs, rp = spearman(xs, ys), pearson(xs, ys)
        if rs is None or rp is None:
            degenerate += 1
            continue
        out["spearman"].append(rs)
        out["pearson"].append(rp)
    res = {"n_boot": n_boot, "seed": seed, "degenerate_resamples": degenerate}
    for k, v in out.items():
        v.sort()
        res[k] = {"ci95_low": percentile(v, 2.5), "ci95_high": percentile(v, 97.5),
                  "share_r_le_0": sum(1 for r in v if r <= 0) / len(v)}
    return res


def fisher_z_interval(r, n):
    z, half = math.atanh(r), 1.959963984540054 / math.sqrt(n - 3)
    return math.tanh(z - half), math.tanh(z + half)


def loo_predictions(x, y):
    """Section 4.2: leave-one-out predictions of three predictors: line, mean of the others, proportional rule."""
    rows = []
    for i in range(len(x)):
        xt, yt = x[:i] + x[i + 1:], y[:i] + y[i + 1:]
        fit = ols(xt, yt)
        k = sum(a * b for a, b in zip(xt, yt)) / sum(a * a for a in xt)
        rows.append({"line": fit["a"] + fit["b"] * x[i], "no_size": mean(yt), "proportional": k * x[i]})
    return rows


def error_summary(pred, y):
    rel = sorted(abs(p - m) / m for p, m in zip(pred, y))
    ab = sorted(abs(p - m) for p, m in zip(pred, y))
    ratio = [p / m for p, m in zip(pred, y)]
    return {"median_rel_error": percentile(rel, 50), "max_rel_error": rel[-1],
            "median_abs_error": percentile(ab, 50),
            "rmse": math.sqrt(sum((p - m) ** 2 for p, m in zip(pred, y)) / len(y)),
            "within_factor_2": sum(1 for r in ratio if 0.5 <= r <= 2), "n": len(y)}


def prediction_interval(x, y, x0, level=0.95):
    """Section 4.3: OLS prediction interval for one new observation at x0."""
    fit = ols(x, y)
    n = fit["n"]
    tq = t_quantile(1 - (1 - level) / 2, n - 2)
    yhat = fit["a"] + fit["b"] * x0
    half = tq * fit["s"] * math.sqrt(1 + 1 / n + (x0 - fit["mx"]) ** 2 / fit["sxx"])
    return {"x0": x0, "predicted": yhat, "low": yhat - half, "high": yhat + half, "half_width": half,
            "half_width_over_predicted": half / yhat, "t_quantile": tq, "residual_sd": fit["s"]}


def jackknife_correlations(x, y, labels):
    """Section 4.4: correlations with each connection left out in turn."""
    rows = []
    for i in range(len(x)):
        xt, yt = x[:i] + x[i + 1:], y[:i] + y[i + 1:]
        rows.append({"left_out": labels[i], "spearman": spearman(xt, yt), "pearson": pearson(xt, yt)})
    return rows


# ---------- reproduction (section 3) ----------

def round_like(value, printed):
    digits = len(printed.split(".")[1]) if "." in printed else 0
    return f"{value:.{digits}f}"


def reproduce(name, x, y, journal):
    fit = ols(x, y)
    rs = spearman(x, y)
    p_t = spearman_p_t(rs, len(x))
    p_exact = spearman_p_exact(x, y)
    rows = []

    def add(item, ours, target):
        ok = None if target is None else abs(ours - target) <= TOL * abs(target)
        rows.append({"figure": name, "item": item, "journal": target, "ours": ours, "reproduced": ok})

    add("n", len(x), journal.get("n"))
    add("slope", fit["b"], journal.get("slope"))
    add("slope_se", fit["se_b"], journal.get("slope_se"))
    add("spearman_r", rs, journal.get("spearman_r"))
    printed = journal.get("p")
    for label, p in (("spearman_p_t_approx", p_t), ("spearman_p_exact", p_exact)):
        if p is None:
            continue
        ok = None if printed is None else round_like(p, printed) == printed
        rows.append({"figure": name, "item": label, "journal": printed, "ours": p, "reproduced": ok})
    return rows, fit, rs


def new_rows(x, y, labels, unit):
    """Sections 4.1-4.4 for one data set."""
    fit = ols(x, y)
    rp, rs = pearson(x, y), spearman(x, y)
    boot = bootstrap_correlations(x, y)
    loo = loo_predictions(x, y)
    summ = {k: error_summary([r[k] for r in loo], y) for k in ("line", "no_size", "proportional")}
    press = sum((r["line"] - m) ** 2 for r, m in zip(loo, y))
    base = sum((r["no_size"] - m) ** 2 for r, m in zip(loo, y))
    jack = jackknife_correlations(x, y, labels)
    return {
        "unit": unit, "n": len(x),
        "fit": {"intercept": fit["a"], "slope": fit["b"], "slope_se": fit["se_b"], "residual_sd": fit["s"],
                "r_squared": rp * rp},
        "pearson_r": rp, "spearman_r": rs,
        "pearson_fisher_z_ci95": fisher_z_interval(rp, len(x)),
        "bootstrap": boot,
        "loo": summ, "loo_r_squared": 1 - press / base,
        "loo_per_connection": [dict(connection=l, x=a, measured=m, **r,
                                    ratio_line=r["line"] / m, rel_error_line=abs(r["line"] - m) / m)
                               for l, a, m, r in zip(labels, x, y, loo)],
        "prediction_interval": {"at_mean_x": prediction_interval(x, y, mean(x)),
                                "at_min_x": prediction_interval(x, y, min(x)),
                                "at_max_x": prediction_interval(x, y, max(x))},
        "y_range": [min(y), max(y)], "y_mean": mean(y),
        "jackknife": {"rows": jack,
                      "spearman_min": min(jack, key=lambda r: r["spearman"]),
                      "spearman_max": max(jack, key=lambda r: r["spearman"]),
                      "pearson_min": min(jack, key=lambda r: r["pearson"]),
                      "pearson_max": max(jack, key=lambda r: r["pearson"])},
    }


def main():
    paths = fetch_inputs()
    d = load_data(paths)
    os.makedirs(RESULTS, exist_ok=True)
    max_dev = max(abs(a - b) for a, b in zip(d["trial_means"], d["P"][1]))
    assert max_dev < 1e-9, "column means of single-trial EPSPs differ from the tabulated mean EPSP"

    rep = []
    for name, key in (("fig3c", "P"), ("fig3f", "R"), ("efig6a", "S")):
        rows, _, _ = reproduce(name, *d[key], JOURNAL[name])
        rep += rows
    with open(os.path.join(RESULTS, "reproduction.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["figure", "item", "journal", "ours", "reproduced"])
        w.writeheader()
        w.writerows(rep)

    def ok(fig, item):
        return next(r["reproduced"] for r in rep if r["figure"] == fig and r["item"] == item)

    primary_ok = all(ok("fig3c", i) for i in ("n", "slope", "slope_se", "spearman_r"))
    summary = {"task": "Q-078", "inputs": FILES, "tolerance": TOL, "reproduction": rep,
               "fig3c_reproduced": primary_ok,
               "trials_per_connection": d["n_trials"],
               "max_abs_diff_trial_mean_vs_tabulated_mV": max_dev}
    if not primary_ok:
        # kill criterion (c): the discrepancy is published, no new rows are computed
        summary["new_rows"] = None
    else:
        summary["new_rows"] = {
            "P_mean_EPSP_mV": new_rows(*d["P"], d["labels"], "mV"),
            "S_cumulative_Isyn_nA": new_rows(*d["S"], d["labels"], "nA"),
        }
        for key, res in summary["new_rows"].items():
            with open(os.path.join(RESULTS, f"loo_{key[0]}.csv"), "w", newline="") as f:
                rows = res["loo_per_connection"]
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
    with open(os.path.join(RESULTS, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
        f.write("\n")
    for r in rep:
        print(f"{r['figure']:7s} {r['item']:20s} journal {r['journal']!s:7s} ours {r['ours']:.4g}  reproduced: {r['reproduced']}")
    if summary["new_rows"]:
        for key, res in summary["new_rows"].items():
            b, lo, pi = res["bootstrap"], res["loo"], res["prediction_interval"]["at_mean_x"]
            print(f"{key}: Spearman {res['spearman_r']:.2f} [{b['spearman']['ci95_low']:.2f}, {b['spearman']['ci95_high']:.2f}]; "
                  f"LOO relative error median {lo['line']['median_rel_error']:.2f}, largest {lo['line']['max_rel_error']:.2f} "
                  f"(no-size baseline median {lo['no_size']['median_rel_error']:.2f}); "
                  f"95% prediction interval at mean size {pi['low']:.3g} to {pi['high']:.3g} {res['unit']}")
    print("written:", RESULTS)
    return 0


if __name__ == "__main__":
    sys.exit(main())

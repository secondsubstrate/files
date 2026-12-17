"""Q-082: synapse count x one constant (the Shiu et al. 2024 fly-brain model) against the mean single-connection
EPSPs of 135 PN -> LHN connection types (Liu et al., Curr Biol 2022, Table S3). Protocol: PROTOCOL.md.

python3 analysis.py   # downloads two journal files into inputs/ (hash-checked), writes results/

Standard library only, plus the `pdftotext` program (poppler) to read Table S3 from the Supplemental PDF.
If results/flywire_counts.csv exists (written by flywire_counts.py), the FlyWire rows of section 5 are added.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import re
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
RESULTS = HERE / "results"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

ELS = "https://ars.els-cdn.com/content/image/1-s2.0-S0960982221016420-"
SHIU_COMMIT = "91bdd1e7dcf193f3e7ca5a8933497fcef63b7960"
FILES = {
    "liu2022_mmc1.pdf": (ELS + "mmc1.pdf", "f7c693deb13c8f7522a0ee58cd39e703d40661ee3c59fd090f2cc08a85afbf28"),
    "liu2022_mmc2.xlsx": (ELS + "mmc2.xlsx", "c1797bb29fa7aa2a9617b623aabf0e6debf453c4b35fd4b1005a22f6bede4e87"),
    "shiu_model.py": ("https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/" + SHIU_COMMIT + "/model.py",
                      "fc45837d7122c6ce2a7f3f2f23c515992e4b232aadb919efabb72337fac88e4e"),
}

SEED = 20261208
N_BOOT = 10_000
R2_LIU = 0.77
R2_TOL = 0.03
SIGMA_Q080 = 0.7132          # Q-080 PROTOCOL, "Size"
SIGMA_Q080_ROUNDED = 0.71    # the twofold band of the task text uses 0.71
DETECT_MV = None             # set from the data: smallest non-zero amplitude in Table S3


# ---------------------------------------------------------------- inputs

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(name: str) -> Path:
    url, digest = FILES[name]
    path = INPUTS / name
    if not path.exists():
        INPUTS.mkdir(exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            path.write_bytes(r.read())
    got = sha256(path)
    if got != digest:
        sys.exit(f"SHA-256 of {name} is {got}, expected {digest}; stopping")
    return path


ROW = re.compile(r"\s*'([A-Za-z0-9]+)/([A-Za-z0-9]+)'\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+|NaN)\s*$")


def parse_table_s3(text: str) -> list[dict]:
    """Rows of Table S3 from `pdftotext -layout` output: PN glomerulus, LHN type, mean synapses, area, density, amplitude.

    Amplitude None = 'NaN' in the table (excluded by the authors)."""
    rows = []
    for line in text.splitlines():
        m = ROW.match(line)
        if m:
            pn, lhn, n, area, dens, amp = m.groups()
            rows.append({"pn": pn, "lhn": lhn, "n": float(n), "area": float(area), "density": float(dens),
                         "amp": None if amp == "NaN" else float(amp)})
    return rows


def read_table_s3(pdf: Path) -> list[dict]:
    text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], check=True, capture_output=True, text=True).stdout
    return parse_table_s3(text)


def read_xlsx_rows(path: Path) -> list[dict]:
    """First sheet of an .xlsx as a list of {column letter: value} (shared strings resolved)."""
    z = zipfile.ZipFile(path)
    shared = [re.sub(r"<[^>]+>", "", s) for s in
              re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    xml = z.read("xl/worksheets/sheet1.xml").decode()
    out = []
    for row in re.findall(r"<row[^>]*>(.*?)</row>", xml, re.S):
        cells = {}
        for ref, attrs, inner in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            v = re.search(r"<v>(.*?)</v>", inner or "")
            val = v.group(1) if v else ""
            if 't="s"' in attrs and val:
                val = shared[int(val)]
            cells[ref] = val.strip()
        out.append(cells)
    return out


def lhn_hemibrain_types(xlsx: Path) -> dict[str, list[str]]:
    """Table S2: Jeanne LHN type -> hemibrain types of the body IDs listed for it (rows with a body ID)."""
    types: dict[str, list[str]] = {}
    for c in read_xlsx_rows(xlsx):
        if c.get("C", "").isdigit() and c.get("D"):
            lst = types.setdefault(c["A"], [])
            if c["D"] not in lst:
                lst.append(c["D"])
    return types


def model_params(model_py: Path) -> dict:
    src = model_py.read_text()

    def grab(key, unit):
        m = re.search(r"'" + key + r"'\s*:\s*([\d.]+)\s*\*\s*" + unit, src)
        if not m:
            sys.exit(f"parameter {key} not found in model.py")
        return float(m.group(1))
    p = {"t_mbr_ms": grab("t_mbr", "ms"), "tau_ms": grab("tau", "ms"), "w_syn_mV": grab("w_syn", "mV")}
    if (p["t_mbr_ms"], p["tau_ms"], p["w_syn_mV"]) != (20.0, 5.0, 0.275):
        sys.exit(f"unexpected model parameters {p}")
    return p


# ---------------------------------------------------------------- statistics

def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def median(xs):
    s = sorted(xs)
    k = len(s)
    return s[k // 2] if k % 2 else 0.5 * (s[k // 2 - 1] + s[k // 2])


def pearson_r2(x, y):
    mx, my = mean(x), mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return float("nan")
    return sxy * sxy / (sxx * syy)


def slope_origin(x, y):
    """Least-squares slope of a line through the origin."""
    return sum(a * b for a, b in zip(x, y)) / sum(a * a for a in x)


def loo_origin(x, y):
    """Leave-one-out predictions of y from x by a line through the origin."""
    sxy = sum(a * b for a, b in zip(x, y))
    sxx = sum(a * a for a in x)
    out = []
    for a, b in zip(x, y):
        rest = sxx - a * a
        out.append((sxy - a * b) / rest * a if rest > 0 else 0.0)
    return out


def loo_mean(y):
    s, n = sum(y), len(y)
    return [(s - b) / (n - 1) for b in y]


def loo_r2(y, pred):
    my = mean(y)
    return 1 - sum((b - p) ** 2 for b, p in zip(y, pred)) / sum((b - my) ** 2 for b in y)


def rmse(y, pred):
    return math.sqrt(mean([(b - p) ** 2 for b, p in zip(y, pred)]))


def percentile(sorted_xs, q):
    """Linear-interpolation percentile (q in [0, 1]) of an already sorted list."""
    pos = q * (len(sorted_xs) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(sorted_xs) - 1)
    return sorted_xs[lo] + (sorted_xs[hi] - sorted_xs[lo]) * (pos - lo)


def bootstrap(items, stat, n_boot=N_BOOT, seed=SEED):
    """Percentile 95% interval of stat over resamples of items with replacement. Undefined resamples are skipped
    and counted."""
    rng = random.Random(seed)
    k = len(items)
    vals, skipped = [], 0
    for _ in range(n_boot):
        sample = [items[rng.randrange(k)] for _ in range(k)]
        v = stat(sample)
        if v is None or (isinstance(v, float) and math.isnan(v)):
            skipped += 1
        else:
            vals.append(v)
    vals.sort()
    return {"lo": percentile(vals, 0.025), "hi": percentile(vals, 0.975), "n_boot": n_boot, "skipped": skipped,
            "seed": seed}


# ---------------------------------------------------------------- model PSP

def psp_peak_closed(w, t_m, tau):
    """Peak of v - v0 after g jumps by w, for dv/dt = (v0 - v + g)/t_m, dg/dt = -g/tau. Returns (peak, time)."""
    t_star = t_m * tau / (t_m - tau) * math.log(t_m / tau)
    peak = w * tau / (t_m - tau) * (math.exp(-t_star / t_m) - math.exp(-t_star / tau))
    return peak, t_star


def psp_peak_euler(w, t_m, tau, dt=0.0001, t_end=30.0):
    v = g = 0.0
    g = w
    best = 0.0
    for _ in range(int(t_end / dt)):
        v += dt * (g - v) / t_m
        g -= dt * g / tau
        best = max(best, v)
    return best


# ---------------------------------------------------------------- analysis

def sigma_block(rows, count_key, detect=None):
    """Question 1 on one set of counts: LOO predictors, sigma, twofold share, the rows a ratio cannot score."""
    n = [r[count_key] for r in rows]
    y = [r["amp"] for r in rows]
    d = [r["density"] for r in rows]
    pred_c = loo_origin(n, y)
    out = {
        "rows": len(rows),
        "r2_count_in_sample": pearson_r2(n, y),
        "loo": {
            "count_x_c": {"loo_r2": loo_r2(y, pred_c), "rmse_mV": rmse(y, pred_c)},
            "mean_only": {"loo_r2": loo_r2(y, loo_mean(y)), "rmse_mV": rmse(y, loo_mean(y))},
        },
        "c_mV_per_synapse_all_rows": slope_origin(n, y),
    }
    if count_key == "n":
        pred_d = loo_origin(d, y)
        out["loo"]["density_x_c"] = {"loo_r2": loo_r2(y, pred_d), "rmse_mV": rmse(y, pred_d)}
        out["r2_density_in_sample"] = pearson_r2(d, y)
        out["r2_density_ci"] = bootstrap(list(zip(d, y)), lambda s: pearson_r2([a for a, _ in s], [b for _, b in s]))
    out["r2_count_ci"] = bootstrap(list(zip(n, y)), lambda s: pearson_r2([a for a, _ in s], [b for _, b in s]))
    pos = [i for i in range(len(rows)) if y[i] > 0 and n[i] > 0]
    e = [math.log(y[i] / pred_c[i]) for i in pos]
    out["positive_rows"] = len(pos)
    out["sigma_loo"] = sd(e)
    out["mean_e_loo"] = mean(e)
    out["share_off_more_than_twofold"] = sum(abs(v) > math.log(2) for v in e) / len(e)
    out["n_off_more_than_twofold"] = sum(abs(v) > math.log(2) for v in e)
    pairs = [(y[i], n[i]) for i in pos]
    out["sigma_in_sample"] = sd([math.log(a / b) for a, b in pairs])
    out["sigma_ci"] = bootstrap(pairs, lambda s: sd([math.log(a / b) for a, b in s]) if len(set(s)) > 1 else None)
    if count_key == "n":
        pred_d = loo_origin(d, y)
        e_d = [math.log(y[i] / pred_d[i]) for i in pos]
        out["sigma_loo_density"] = sd(e_d)
        out["share_off_more_than_twofold_density"] = sum(abs(v) > math.log(2) for v in e_d) / len(e_d)
    q = [a / b for a, b in pairs]
    # exploratory (PROTOCOL.md, change 3): twofold share with the constant set to the median of y/n of these rows
    out["exploratory_share_off_twofold_constant_at_median"] = (sum(abs(math.log(v / median(q))) > math.log(2)
                                                                   for v in q) / len(q))
    out["psp_per_synapse_median_mV"] = median(q)
    out["psp_per_synapse_median_ci"] = bootstrap(q, median)
    out["psp_per_synapse_range_mV"] = [min(q), max(q)]
    out["c_ci"] = bootstrap(list(zip(n, y)), lambda s: slope_origin([a for a, _ in s], [b for _, b in s])
                            if any(a for a, _ in s) else None)
    if detect is None:   # protocol section 4: smallest non-zero amplitude of the whole of Table S3
        detect = min(v for v in y if v > 0)
    silent = [i for i in range(len(rows)) if n[i] > 0 and y[i] == 0]
    out["silent_rows_with_synapses"] = len(silent)
    out["detect_threshold_mV"] = detect
    out["silent_rows_predicted_above_threshold"] = sum(pred_c[i] > detect for i in silent)
    out["response_without_synapse"] = [f"{rows[i]['pn']}/{rows[i]['lhn']}" for i in range(len(rows))
                                       if n[i] == 0 and y[i] > 0]
    out["_pred_c"] = pred_c
    return out


def twofold_verdict(sigma, ci):
    lo_band, hi_band = SIGMA_Q080_ROUNDED / 2, SIGMA_Q080_ROUNDED * 2
    point = "outside" if (sigma > hi_band or sigma < lo_band) else "inside"
    whole_ci_outside = ci["lo"] > hi_band or ci["hi"] < lo_band
    return {"band": [lo_band, hi_band], "point_estimate": point, "whole_ci_outside_band": whole_ci_outside,
            "q080_line_due": whole_ci_outside}


def psp_verdict(median_q, ci, model_peak, w_syn):
    inside = ci["lo"] <= model_peak <= ci["hi"]
    return {"model_peak_inside_ci": inside, "ratio_median_to_model_peak": median_q / model_peak,
            "ratio_median_to_w_syn": median_q / w_syn,
            "side": "inside" if inside else ("data above model" if ci["lo"] > model_peak else "data below model")}


def strip_private(d):
    return {k: (strip_private(v) if isinstance(v, dict) else v) for k, v in d.items() if not k.startswith("_")}


def main():
    pdf = fetch("liu2022_mmc1.pdf")
    fetch("liu2022_mmc2.xlsx")
    params = model_params(fetch("shiu_model.py"))
    table = read_table_s3(pdf)
    if len(table) != 156:
        sys.exit(f"Table S3: {len(table)} rows read, expected 156")
    rows = [r for r in table if r["amp"] is not None]
    if len(rows) != 135:
        sys.exit(f"Table S3: {len(rows)} rows with an amplitude, expected 135")

    y = [r["amp"] for r in rows]
    r2_density = pearson_r2([r["density"] for r in rows], y)
    r2_density_recomputed = pearson_r2([r["n"] / r["area"] for r in rows], y)
    gate = abs(r2_density - R2_LIU) <= R2_TOL
    reproduction = {"r2_density_table": r2_density, "r2_density_recomputed": r2_density_recomputed,
                    "paper": R2_LIU, "tolerance": R2_TOL, "passed": gate,
                    "zero_zero_rows": sum(1 for r in rows if r["n"] == 0 and r["amp"] == 0)}
    if not gate:
        sys.exit(f"reproduction gate failed: r2 = {r2_density:.4f}")

    peak, t_star = psp_peak_closed(params["w_syn_mV"], params["t_mbr_ms"], params["tau_ms"])
    peak_euler = psp_peak_euler(params["w_syn_mV"], params["t_mbr_ms"], params["tau_ms"])
    if abs(peak - peak_euler) > 1e-6:
        sys.exit(f"closed-form peak {peak} and Euler peak {peak_euler} disagree")
    model = {**params, "psp_peak_per_synapse_mV": peak, "peak_time_ms": t_star, "psp_peak_euler_mV": peak_euler,
             "peak_over_w_syn": peak / params["w_syn_mV"]}

    hb = sigma_block(rows, "n")
    summary = {"task": "Q-082", "reproduction": reproduction, "model": model, "hemibrain": strip_private(hb)}
    summary["hemibrain"]["twofold_vs_q080"] = twofold_verdict(hb["sigma_loo"], hb["sigma_ci"])
    summary["hemibrain"]["psp_vs_model"] = psp_verdict(hb["psp_per_synapse_median_mV"],
                                                       hb["psp_per_synapse_median_ci"], peak, params["w_syn_mV"])

    fw_path = RESULTS / "flywire_counts.csv"
    fw = None
    fw_by_pair, fw_pred = {}, {}
    if fw_path.exists():
        fw_counts = {(r["pn"], r["lhn"]): r for r in csv.DictReader(fw_path.open())}
        kept = []
        for r in rows:
            f = fw_counts.get((r["pn"], r["lhn"]))
            if f and f["n_flywire"] != "":
                kept.append({**r, "n_fw": float(f["n_flywire"])})
        fw = sigma_block(kept, "n_fw", detect=hb["detect_threshold_mV"])   # same threshold as hemibrain (independent finding 4)
        summary["flywire"] = strip_private(fw)
        summary["flywire"]["retained_rows"] = len(kept)
        summary["flywire"]["ratio_flywire_to_hemibrain_total"] = (sum(r["n_fw"] for r in kept)
                                                                  / sum(r["n"] for r in kept))
        summary["flywire"]["usable_for_headline"] = len(kept) >= 90
        summary["flywire"]["twofold_vs_q080"] = twofold_verdict(fw["sigma_loo"], fw["sigma_ci"])
        summary["flywire"]["psp_vs_model"] = psp_verdict(fw["psp_per_synapse_median_mV"],
                                                         fw["psp_per_synapse_median_ci"], peak, params["w_syn_mV"])
        fw_by_pair = {(r["pn"], r["lhn"]): r["n_fw"] for r in kept}
        fw_pred = {(r["pn"], r["lhn"]): p for r, p in zip(kept, fw["_pred_c"])}
    head = "flywire" if fw and summary["flywire"]["usable_for_headline"] else "hemibrain"
    summary["question2_headline_counts"] = head

    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "connections.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["pn", "lhn", "n_hemibrain", "lhn_area_um2", "density_per_um2", "amp_mV", "loo_pred_count_mV",
                    "ln_ratio_count", "n_flywire", "loo_pred_flywire_mV"])
        for r, p in zip(rows, hb["_pred_c"]):
            key = (r["pn"], r["lhn"])
            lr = math.log(r["amp"] / p) if r["amp"] > 0 and r["n"] > 0 else ""
            nf = fw_by_pair.get(key, "") if fw else ""
            pf = fw_pred.get(key, "") if fw else ""
            w.writerow([r["pn"], r["lhn"], r["n"], r["area"], r["density"], r["amp"], f"{p:.6g}",
                        f"{lr:.6g}" if lr != "" else "", f"{nf:.6g}" if nf != "" else "",
                        f"{pf:.6g}" if pf != "" else ""])
    with (RESULTS / "reproduction.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["quantity", "paper", "ours", "tolerance", "reproduced"])
        w.writerow(["Pearson r2, synapse density vs uEPSP amplitude, 135 pairs (Fig. 3A)", R2_LIU,
                    f"{r2_density:.4f}", R2_TOL, gate])
        w.writerow(["pairs with an amplitude (Table S3 rows not NaN)", 135, len(rows), 0, True])
        w.writerow(["pairs with 0 synapses and 0 mV (73/135 in STAR Methods)", 73,
                    reproduction["zero_zero_rows"], 0, reproduction["zero_zero_rows"] == 73])
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")

    h = summary["hemibrain"]
    print(f"reproduction r2 density {r2_density:.4f} (paper 0.77): {'pass' if gate else 'FAIL'}")
    print(f"hemibrain: r2 count {h['r2_count_in_sample']:.3f}; LOO R2 count {h['loo']['count_x_c']['loo_r2']:.3f}, "
          f"density {h['loo']['density_x_c']['loo_r2']:.3f}, mean {h['loo']['mean_only']['loo_r2']:.3f}")
    print(f"hemibrain: sigma {h['sigma_loo']:.3f} [{h['sigma_ci']['lo']:.3f}, {h['sigma_ci']['hi']:.3f}] on "
          f"{h['positive_rows']} rows; density sigma {h['sigma_loo_density']:.3f}; >2x {h['n_off_more_than_twofold']}")
    print(f"hemibrain: PSP/synapse median {h['psp_per_synapse_median_mV']:.4f} mV "
          f"[{h['psp_per_synapse_median_ci']['lo']:.4f}, {h['psp_per_synapse_median_ci']['hi']:.4f}]; model peak "
          f"{peak:.5f} mV")
    if fw:
        f = summary["flywire"]
        print(f"flywire: {f['retained_rows']} rows, ratio fw/hb {f['ratio_flywire_to_hemibrain_total']:.3f}, r2 "
              f"{f['r2_count_in_sample']:.3f}, sigma {f['sigma_loo']:.3f} [{f['sigma_ci']['lo']:.3f}, "
              f"{f['sigma_ci']['hi']:.3f}] on {f['positive_rows']}; PSP/syn {f['psp_per_synapse_median_mV']:.4f} "
              f"[{f['psp_per_synapse_median_ci']['lo']:.4f}, {f['psp_per_synapse_median_ci']['hi']:.4f}]")


if __name__ == "__main__":
    main()

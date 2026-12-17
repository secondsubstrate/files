"""Q-083b analysis (PROTOCOL.md, sections 3-6). Writes results/. Deterministic; minutes on one core (run with nice).

Inputs: data/synapses_subset.csv.gz (made by fetch_synapses.py, SHA-256 checked here), the ID map of ids.py
(annotation tables of Q-083), and Q-032's types, labels, model scores and P2. Metrics and bootstrap: Q-032's
metrics.py, loaded by path, unchanged (same seed, same draws).
"""

import csv
import datetime as dt
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ids  # noqa: E402
import overlap  # noqa: E402

metrics = ids._load("q032_metrics", ids.Q032 / "metrics.py")
q083_distance = ids._load("q083_distance", ids.Q083 / "distance.py")

DATA = HERE / "data" / "synapses_subset.csv.gz"
RES = HERE / "results"
DELTA = metrics.DELTA

R_PRIMARY = 5.0           # µm (protocol section 3)
RADII = (2.0, 5.0, 10.0)  # µm; 2 and 10 secondary
SIGMA = 5.0               # µm, Gaussian overlap (secondary)
EXCLUDE_UM = 1.0          # µm, output sites this close to the type's own synapses onto MN9 are removed
STRICT_UM = 3.0           # µm, wider exclusion (secondary)
MERGED_TYPES = ("gnome", "OinkT", "weaver")  # thought merged between 630 and 783 before the ID fix of 2026-12-09; run kept as fixed (protocol, changes)

PRIMARY = "O_frac_5"
SECONDARY = ("O_frac_2", "O_frac_10", "O_count_5", "O_gauss_5", "O_frac_5_strict")
DESCRIPTIVE_ONLY = ("O_frac_5_with_direct", "direct_links")


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except OSError:
        return "unknown"


def check_subset():
    want = (HERE / "data" / "synapses_subset.sha256").read_text().split()[0]
    with gzip.open(DATA, "rb") as f:
        got = hashlib.sha256(f.read()).hexdigest()
    if got != want:
        raise SystemExit(f"SHA-256 mismatch for the synapse subset: {got} != {want}")
    return got


def per_type(data, rows, m, mn9):
    out = {}
    all_ref = overlap.mn9_reference(data, mn9)
    for r in rows:
        t = {m[i] for i in r["root_ids"]}
        ref = overlap.mn9_reference(data, mn9, exclude_pre=t)
        s = overlap.type_sites(data, t, mn9, exclude_um=EXCLUDE_UM)
        sc = overlap.scores(s["sites"], ref, RADII, SIGMA)
        strict = overlap.type_sites(data, t, mn9, exclude_um=STRICT_UM)
        sc_strict = overlap.scores(strict["sites"], ref, (R_PRIMARY,), SIGMA)
        # descriptive only: no exclusion at all (all output sites, all MN9 inputs) -> contains wiring
        tmask = np.isin(data["pre"], np.fromiter(t, dtype=np.int64))
        all_sites = overlap.unique_points(data["xyz"][tmask]) if tmask.any() else np.zeros((0, 3))
        sc_all = overlap.scores(all_sites, all_ref, (R_PRIMARY,), SIGMA)
        out[r["type"]] = {
            "O_frac_2": sc["frac_2"], "O_frac_5": sc["frac_5"], "O_frac_10": sc["frac_10"],
            "O_count_5": sc["count_5"], "O_gauss_5": sc["gauss_5"],
            "O_frac_5_strict": sc_strict["frac_5"], "O_frac_5_with_direct": sc_all["frac_5"],
            "direct_links": float(s["n_direct_links"]),
            "n_links": s["n_links"], "n_sites_before": s["n_sites_before"], "n_sites": s["n_sites"],
            "n_sites_strict": strict["n_sites"], "n_ref": int(len(ref)),
            "median_nearest_um": sc["median_nearest_um"],
        }
    return out, int(len(all_ref))


def point(scores, y):
    return {"AP": metrics.average_precision(scores, y), "AUROC": metrics.auroc(scores, y),
            "precision_top11": metrics.precision_at_k(scores, y, 11)}


def boot(a, b, y):
    d_ap, d_auc = metrics.paired_stratified_bootstrap(a, b, y)
    return {"dAP": float(metrics.average_precision(a, y) - metrics.average_precision(b, y)),
            "dAP_ci": metrics.interval(d_ap),
            "dAUROC": float(metrics.auroc(a, y) - metrics.auroc(b, y)),
            "dAUROC_ci": metrics.interval(d_auc)}


def verdict(b_model, b_chance):
    """Section 5, first rule that holds."""
    if b_model["dAP_ci"][1] < DELTA and b_model["dAUROC_ci"][1] < DELTA:
        return 1, "Overlap ranks the screen no worse than the model"
    if b_model["dAP_ci"][0] > 0 and b_model["dAUROC_ci"][0] > 0:
        return 2, "The model ranks the screen better than overlap"
    if b_chance["dAUROC_ci"][0] > 0:
        return 3, "Overlap ranks above chance; the model is not distinguishable from it"
    return 4, "Not distinguishable on this sample"


def run_set(rows, ov, label, with_boot=SECONDARY):
    y = np.array([int(r["label"]) for r in rows])
    model = np.array([float(r["model"]) for r in rows])
    p2 = np.array([float(r["P2"]) for r in rows])
    const = np.zeros(len(rows))
    out = {"set": label, "n_types": len(rows), "n_pos": int(y.sum()), "point": {}, "boot": {}}
    out["point"]["model"] = point(model, y)
    out["point"]["P2"] = point(p2, y)
    for name in (PRIMARY,) + SECONDARY + DESCRIPTIVE_ONLY:
        s = np.array([ov[r["type"]][name] for r in rows])
        out["point"][name] = point(s, y)
        if name == PRIMARY or name in with_boot:
            out["boot"][name] = {"model_minus": boot(model, s, y), "P2_minus": boot(p2, s, y),
                                 "minus_chance": boot(s, const, y)}
    out["point"]["n_neurons"] = point(np.array([float(r["n_neurons"]) for r in rows]), y)
    b = out["boot"][PRIMARY]
    out["verdict_rule"], out["verdict"] = verdict(b["model_minus"], b["minus_chance"])
    v = lambda lo_hi: metrics.verdict(*lo_hi)
    out["P2_vs_overlap"] = {"AP": v(b["P2_minus"]["dAP_ci"]), "AUROC": v(b["P2_minus"]["dAUROC_ci"]),
                            "note": "Q-032 wording: 'model' = P2, 'P2' = overlap"}
    return out


def main():
    digest = check_subset()
    m, how, missing, rows = ids.build_map()
    assert not missing and len(rows) == 106 and sum(int(r["label"]) for r in rows) == 14
    mn9 = {m[i] for i in ids.MN9_630}
    data = overlap.load_subset(DATA)
    ov, n_ref_all = per_type(data, rows, m, mn9)

    RES.mkdir(exist_ok=True)
    cols = ["O_frac_5", "O_frac_2", "O_frac_10", "O_count_5", "O_gauss_5", "O_frac_5_strict",
            "O_frac_5_with_direct", "direct_links", "n_links", "n_sites_before", "n_sites", "n_sites_strict",
            "n_ref", "median_nearest_um"]
    with open(RES / "overlap_by_type.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["table_order", "type", "label", "n_neurons"] + cols + ["model", "P1", "P2"])
        for r in rows:
            o = ov[r["type"]]
            w.writerow([r["table_order"], r["type"], r["label"], r["n_neurons"]]
                       + [f"{o[c]:.6g}" if isinstance(o[c], float) else o[c] for c in cols]
                       + [r["model"], r["P1"], r["P2"]])

    main_set = run_set(rows, ov, "106 types (primary)")
    with_sites = [r for r in rows if ov[r["type"]]["n_sites"] > 0]
    sens = run_set(with_sites, ov, f"{len(with_sites)} types with at least one output site", with_boot=())
    unmerged = [r for r in rows if r["type"] not in MERGED_TYPES]
    sens2 = run_set(unmerged, ov, f"{len(unmerged)} types without gnome, OinkT, weaver", with_boot=())

    y = np.array([int(r["label"]) for r in rows])
    o5 = np.array([ov[r["type"]][PRIMARY] for r in rows])
    with open(ids.Q083 / "results" / "distances_by_type.csv", newline="") as f:
        dmin = {r["type"]: float(r["D_min_um"]) for r in csv.DictReader(f)}
    sp = q083_distance.spearman
    col = lambda k: [float(r[k]) for r in rows]
    desc = {
        "spearman_O5_model": sp(o5, col("model")),
        "spearman_O5_P1": sp(o5, col("P1")),
        "spearman_O5_P2": sp(o5, col("P2")),
        "spearman_O5_n_neurons": sp(o5, col("n_neurons")),
        "spearman_O5_minus_Dmin_q083": sp(o5, [-dmin[r["type"]] for r in rows]),
        "spearman_direct_links_P1": sp([ov[r["type"]]["direct_links"] for r in rows], col("P1")),
        "O5_positives": {r["type"]: round(ov[r["type"]][PRIMARY], 4) for r in rows if int(r["label"]) == 1},
        "O5_negatives_median": float(np.median(o5[y == 0])),
        "O5_positives_median": float(np.median(o5[y == 1])),
        "top11_by_O5": [r["type"] for r in sorted(rows, key=lambda r: -ov[r["type"]][PRIMARY])[:11]],
        "types_without_sites": [r["type"] for r in rows if ov[r["type"]]["n_sites"] == 0],
        "types_with_direct_links": int(sum(ov[r["type"]]["direct_links"] > 0 for r in rows)),
        "n_mn9_input_points": n_ref_all,
        "n_rows_subset": int(len(data["pre"])),
        "id_map": {"neurons": len(m), "by_nucleus": sorted(str(k) for k, v in how.items() if v == "nucleus"),
                   "changed_ids": sum(1 for k, v in m.items() if k != v),
                   "distinct_783_ids": len(set(m.values()))},
    }

    summary = {"time_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "commit": git_commit(), "subset_sha256": digest,
               "scripts": {p: hashlib.sha256((HERE / p).read_bytes()).hexdigest()
                           for p in ("analysis.py", "overlap.py", "ids.py", "fetch_synapses.py")},
               "q032_metrics_sha256": hashlib.sha256((ids.Q032 / "metrics.py").read_bytes()).hexdigest(),
               "constants": {"r_primary_um": R_PRIMARY, "radii_um": RADII, "sigma_um": SIGMA,
                             "exclude_um": EXCLUDE_UM, "strict_um": STRICT_UM, "merged_types": MERGED_TYPES},
               "bootstrap": {"n": metrics.N_BOOT, "seed": metrics.SEED, "delta": DELTA},
               "primary": main_set, "sensitivity_types_with_sites": sens, "sensitivity_without_merged": sens2,
               "descriptive": desc}
    (RES / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")

    with open(RES / "metrics.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set", "predictor", "AP", "AUROC", "precision_top11"])
        for s in (main_set, sens, sens2):
            for k, v in s["point"].items():
                w.writerow([s["set"], k, f"{v['AP']:.4f}", f"{v['AUROC']:.4f}", f"{v['precision_top11']:.4f}"])
    with open(RES / "bootstrap.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set", "predictor", "comparison", "dAP", "dAP_lo", "dAP_hi", "dAUROC", "dAUROC_lo", "dAUROC_hi"])
        for s in (main_set, sens, sens2):
            for k, comps in s["boot"].items():
                for c, b in comps.items():
                    w.writerow([s["set"], k, c, f"{b['dAP']:+.4f}", f"{b['dAP_ci'][0]:+.4f}", f"{b['dAP_ci'][1]:+.4f}",
                                f"{b['dAUROC']:+.4f}", f"{b['dAUROC_ci'][0]:+.4f}", f"{b['dAUROC_ci'][1]:+.4f}"])
    print(json.dumps({"verdict": main_set["verdict"], "rule": main_set["verdict_rule"],
                      "sensitivity_with_sites": sens["verdict"], "sensitivity_without_merged": sens2["verdict"]},
                     indent=1))


if __name__ == "__main__":
    main()

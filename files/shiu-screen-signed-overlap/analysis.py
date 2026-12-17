"""Q-083c analysis (PROTOCOL.md, sections 3-6). Writes results/. Deterministic; minutes on one core (run with nice).

Inputs: Q-083b's synapse subset and ID map, data/neuron_sign.csv (made by signs.py), Q-083b's per-type O_frac_5,
Q-032's types, labels, model scores and P2. Metrics and bootstrap: Q-032's metrics.py, unchanged.
"""

import csv
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Q083B = HERE.parent / "q-083b-shiu-screen-overlap"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(Q083B))

import ids  # noqa: E402  (Q-083b)
import overlap  # noqa: E402  (Q-083b)
import signed  # noqa: E402

metrics = ids._load("q032_metrics", ids.Q032 / "metrics.py")
q083b = ids._load("q083b_analysis", Q083B / "analysis.py")
spearman = ids._load("q083_distance", ids.Q083 / "distance.py").spearman

RES = HERE / "results"
DELTA = metrics.DELTA
R = 5.0
SIGMA = 5.0
EXCLUDE_UM = 1.0
PRIMARY = "S_frac_5"
SECONDARY = ("S_frac_5_nt", "S_count_5", "S_gauss_5")


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except OSError:
        return "unknown"


def load_signs():
    model, nt = {}, {}
    with open(HERE / "data" / "neuron_sign.csv", newline="") as f:
        for r in csv.DictReader(f):
            i = int(r["root_id_630"])
            model[i] = int(r["model_sign"]) if r["model_sign"] else None
            nt[i] = int(r["top_nt_sign"]) if r["top_nt_sign"] else None
    return model, nt


def point(s, y):
    return {"AP": metrics.average_precision(s, y), "AUROC": metrics.auroc(s, y),
            "precision_top11": metrics.precision_at_k(s, y, 11)}


def boot(a, b, y):
    d_ap, d_auc = metrics.paired_stratified_bootstrap(a, b, y)
    return {"dAP": float(metrics.average_precision(a, y) - metrics.average_precision(b, y)),
            "dAP_ci": metrics.interval(d_ap),
            "dAUROC": float(metrics.auroc(a, y) - metrics.auroc(b, y)),
            "dAUROC_ci": metrics.interval(d_auc)}


def verdict(b_model, b_chance):
    """Section 5, part B: first rule that holds."""
    if b_model["dAP_ci"][1] < DELTA and b_model["dAUROC_ci"][1] < DELTA:
        return 1, "Signed overlap ranks the screen no worse than the model"
    if b_model["dAP_ci"][0] > 0 and b_model["dAUROC_ci"][0] > 0:
        return 2, "The model ranks the screen better than signed overlap"
    if b_chance["dAUROC_ci"][0] > 0:
        return 3, "Signed overlap ranks above chance; the model is not distinguishable from it"
    return 4, "Not distinguishable on this sample"


def hypothesis(b_sign):
    """Section 5, part A: does the sign raise AP over unsigned overlap?"""
    lo = b_sign["dAP_ci"][0]
    if lo > 0:
        return "supported", "Adding the sign raises AP over unsigned overlap"
    if b_sign["dAP_ci"][1] < 0:
        return "contradicted", "Adding the sign lowers AP"
    return "not_shown", "The sign's effect on AP is not distinguishable from zero on this sample"


def run_set(rows, sc, o5, label, with_boot=SECONDARY):
    y = np.array([int(r["label"]) for r in rows])
    model = np.array([float(r["model"]) for r in rows])
    p2 = np.array([float(r["P2"]) for r in rows])
    ob = np.array([o5[r["type"]] for r in rows])
    const = np.zeros(len(rows))
    out = {"set": label, "n_types": len(rows), "n_pos": int(y.sum()), "point": {}, "boot": {}}
    out["point"]["model"] = point(model, y)
    out["point"]["P2"] = point(p2, y)
    out["point"]["O_frac_5 (Q-083b)"] = point(ob, y)
    for name in (PRIMARY,) + SECONDARY + ("U_frac_5_check",):
        s = np.array([sc[r["type"]][name] for r in rows])
        out["point"][name] = point(s, y)
        if name == PRIMARY or name in with_boot:
            out["boot"][name] = {"model_minus": boot(model, s, y), "P2_minus": boot(p2, s, y),
                                 "minus_chance": boot(s, const, y), "minus_unsigned": boot(s, ob, y)}
    b = out["boot"][PRIMARY]
    out["hypothesis"], out["hypothesis_text"] = hypothesis(b["minus_unsigned"])
    out["verdict_rule"], out["verdict"] = verdict(b["model_minus"], b["minus_chance"])
    v = lambda lo_hi: metrics.verdict(*lo_hi)
    out["P2_vs_signed"] = {"AP": v(b["P2_minus"]["dAP_ci"]), "AUROC": v(b["P2_minus"]["dAUROC_ci"]),
                           "note": "Q-032 wording: 'model' = P2, 'P2' = signed overlap"}
    return out


def main():
    digest = q083b.check_subset()
    m, how, missing, rows = ids.build_map()
    assert not missing and len(rows) == 106 and sum(int(r["label"]) for r in rows) == 14
    mn9 = {m[i] for i in ids.MN9_630}
    data = overlap.load_subset(q083b.DATA)
    model_sign, nt_sign = load_signs()
    with open(Q083B / "results" / "overlap_by_type.csv", newline="") as f:
        o5 = {r["type"]: float(r["O_frac_5"]) for r in csv.DictReader(f)}

    sc = {}
    for r in rows:
        t783 = {m[i] for i in r["root_ids"]}
        ref = overlap.mn9_reference(data, mn9, exclude_pre=t783)
        s_model = signed.neuron_signs_783(r["root_ids"], m, model_sign)
        s_nt = signed.neuron_signs_783(r["root_ids"], m, nt_sign)
        a = signed.signed_scores(data, s_model, mn9, ref, (R,), SIGMA, EXCLUDE_UM)
        b = signed.signed_scores(data, s_nt, mn9, ref, (R,), SIGMA, EXCLUDE_UM)
        u = signed.signed_scores(data, {n: 1 for n in s_model}, mn9, ref, (R,), SIGMA, EXCLUDE_UM)
        sc[r["type"]] = {"S_frac_5": a["S_frac_5"], "S_count_5": a["S_count_5"], "S_gauss_5": a["S_gauss_5"],
                         "S_frac_5_nt": b["S_frac_5"], "U_frac_5_check": u["S_frac_5"],
                         "n_sites": a["n_sites"], "n_sites_pos": a["n_sites_pos"], "n_sites_neg": a["n_sites_neg"],
                         "n_sites_zero": a["n_sites_zero"],
                         "type_sign_model": sorted(set(s_model.values())), "type_sign_nt": sorted(set(s_nt.values()))}

    RES.mkdir(exist_ok=True)
    cols = ["S_frac_5", "S_frac_5_nt", "S_count_5", "S_gauss_5", "U_frac_5_check", "n_sites", "n_sites_pos",
            "n_sites_neg", "n_sites_zero"]
    with open(RES / "signed_by_type.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["table_order", "type", "label", "n_neurons"] + cols
                   + ["signs_model", "signs_top_nt", "O_frac_5_q083b", "model", "P1", "P2"])
        for r in rows:
            s = sc[r["type"]]
            w.writerow([r["table_order"], r["type"], r["label"], r["n_neurons"]]
                       + [f"{s[c]:.6g}" if isinstance(s[c], float) else s[c] for c in cols]
                       + [" ".join(map(str, s["type_sign_model"])), " ".join(map(str, s["type_sign_nt"])),
                          o5[r["type"]], r["model"], r["P1"], r["P2"]])

    main_set = run_set(rows, sc, o5, "106 types (primary)")
    unmerged = [r for r in rows if r["type"] not in q083b.MERGED_TYPES]
    sens = run_set(unmerged, sc, o5, f"{len(unmerged)} types without gnome, OinkT, weaver",
                   with_boot=())

    y = np.array([int(r["label"]) for r in rows])
    s5 = np.array([sc[r["type"]][PRIMARY] for r in rows])
    col = lambda k: [float(r[k]) for r in rows]
    desc = {
        "check_unsigned_vs_q083b_max_abs_diff": max(abs(sc[r["type"]]["U_frac_5_check"] - o5[r["type"]])
                                                     for r in rows),
        "spearman_S5_model": spearman(s5, col("model")),
        "spearman_S5_P1": spearman(s5, col("P1")),
        "spearman_S5_P2": spearman(s5, col("P2")),
        "top11_by_S5": [{"type": r["type"], "label": int(r["label"]), "S_frac_5": round(sc[r["type"]][PRIMARY], 4)}
                        for r in sorted(rows, key=lambda r: -sc[r["type"]][PRIMARY])[:11]],
        "S5_positives": {r["type"]: round(sc[r["type"]][PRIMARY], 4) for r in rows if int(r["label"]) == 1},
        "types_mixed_sign_model": [r["type"] for r in rows if len(sc[r["type"]]["type_sign_model"]) > 1],
        "types_negative_model": [r["type"] for r in rows if sc[r["type"]]["type_sign_model"] == [-1]],
        "positives_negative_model": [r["type"] for r in rows
                                     if sc[r["type"]]["type_sign_model"] == [-1] and int(r["label"]) == 1],
        "neurons_sign_disagree": sum(1 for i in model_sign if model_sign[i] != nt_sign[i]),
    }
    desc["top11_positives"] = sum(t["label"] for t in desc["top11_by_S5"])

    summary = {"time_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "commit": git_commit(), "subset_sha256": digest,
               "neuron_sign_sha256": hashlib.sha256((HERE / "data" / "neuron_sign.csv").read_bytes()).hexdigest(),
               "scripts": {p: hashlib.sha256((HERE / p).read_bytes()).hexdigest()
                           for p in ("analysis.py", "signed.py", "signs.py")},
               "constants": {"r_um": R, "sigma_um": SIGMA, "exclude_um": EXCLUDE_UM},
               "bootstrap": {"n": metrics.N_BOOT, "seed": metrics.SEED, "delta": DELTA},
               "primary": main_set, "sensitivity_without_merged": sens, "descriptive": desc}
    (RES / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    with open(RES / "metrics.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set", "predictor", "AP", "AUROC", "precision_top11"])
        for s in (main_set, sens):
            for k, v in s["point"].items():
                w.writerow([s["set"], k, f"{v['AP']:.4f}", f"{v['AUROC']:.4f}", f"{v['precision_top11']:.4f}"])
    with open(RES / "bootstrap.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set", "predictor", "comparison", "dAP", "dAP_lo", "dAP_hi", "dAUROC", "dAUROC_lo", "dAUROC_hi"])
        for s in (main_set, sens):
            for k, comps in s["boot"].items():
                for c, b in comps.items():
                    w.writerow([s["set"], k, c, f"{b['dAP']:+.4f}", f"{b['dAP_ci'][0]:+.4f}", f"{b['dAP_ci'][1]:+.4f}",
                                f"{b['dAUROC']:+.4f}", f"{b['dAUROC_ci'][0]:+.4f}", f"{b['dAUROC_ci'][1]:+.4f}"])
    print(json.dumps({"hypothesis": main_set["hypothesis_text"], "verdict": main_set["verdict"],
                      "rule": main_set["verdict_rule"], "sensitivity": [sens["hypothesis"], sens["verdict"]]},
                     indent=1))


if __name__ == "__main__":
    main()

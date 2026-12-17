"""Q-083 analysis (PROTOCOL.md, sections 3-6). Writes results/. Deterministic; a few minutes on one core."""

import csv
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Q032 = HERE.parent / "q-032-shiu-screen-baselines"
sys.path.insert(0, str(HERE))

import distance  # noqa: E402
import inputs  # noqa: E402  (this folder's inputs.py, not Q-032's)


def _load_q032_metrics():
    """Q-032 metrics.py, unchanged, loaded by path so that no other Q-032 module shadows ours."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("q032_metrics", Q032 / "metrics.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


metrics = _load_q032_metrics()
assert Path(inputs.__file__).resolve().parent == HERE

RES = HERE / "results"
PREDICTORS = ("D_min", "D_mean", "A_min", "A_mean")
DELTA = metrics.DELTA


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except OSError:
        return "unknown"


def load_rows():
    with open(Q032 / "data" / "screen_types.csv", newline="") as f:
        table = {r["type"]: r for r in csv.DictReader(f)}
    with open(Q032 / "results" / "scores_by_type.csv", newline="") as f:
        scores = list(csv.DictReader(f))
    scores.sort(key=lambda r: int(r["table_order"]))
    for r in scores:
        r["root_ids"] = [int(x) for x in table[r["type"]]["root_ids"].split()]
    return scores


def ci(samples):
    return metrics.interval(samples)


def point(scores, y):
    return {"AP": metrics.average_precision(scores, y), "AUROC": metrics.auroc(scores, y),
            "precision_top11": metrics.precision_at_k(scores, y, 11)}


def boot(a, b, y):
    d_ap, d_auc = metrics.paired_stratified_bootstrap(a, b, y)
    return {"dAP": float(metrics.average_precision(a, y) - metrics.average_precision(b, y)),
            "dAP_ci": ci(d_ap),
            "dAUROC": float(metrics.auroc(a, y) - metrics.auroc(b, y)),
            "dAUROC_ci": ci(d_auc)}


def verdict(b_model, b_chance):
    """Section 5, first rule that holds."""
    if b_model["dAP_ci"][1] < DELTA and b_model["dAUROC_ci"][1] < DELTA:
        return 1, "Distance ranks the screen no worse than the model"
    if b_model["dAP_ci"][0] > 0 and b_model["dAUROC_ci"][0] > 0:
        return 2, "The model ranks the screen better than distance"
    if b_chance["dAUROC_ci"][0] > 0:
        return 3, "Distance ranks above chance; the model is not distinguishable from it"
    return 4, "Not distinguishable on this sample"


def run_set(rows, dist, label):
    y = np.array([int(r["label"]) for r in rows])
    model = np.array([float(r["model"]) for r in rows])
    p2 = np.array([float(r["P2"]) for r in rows])
    const = np.zeros(len(rows))
    out = {"set": label, "n_types": len(rows), "n_pos": int(y.sum()), "point": {}, "boot": {}}
    out["point"]["model"] = point(model, y)
    out["point"]["P2"] = point(p2, y)
    for name in PREDICTORS:
        s = -np.array([dist[r["type"]][name] for r in rows])
        out["point"][name] = point(s, y)
        out["boot"][name] = {"model_minus": boot(model, s, y), "P2_minus": boot(p2, s, y),
                             "minus_chance": boot(s, const, y)}
    nn = np.array([float(r["n_neurons"]) for r in rows])
    out["point"]["n_neurons"] = point(nn, y)
    b = out["boot"]["D_min"]
    out["verdict_rule"], out["verdict"] = verdict(b["model_minus"], b["minus_chance"])
    # per-metric Q-032 verdict wording, with 'model' read as P2 and 'P2' as distance
    v = lambda lo_hi: metrics.verdict(*lo_hi)
    out["P2_vs_D_min"] = {"AP": v(b["P2_minus"]["dAP_ci"]), "AUROC": v(b["P2_minus"]["dAUROC_ci"]),
                          "note": "Q-032 wording: 'model' = P2, 'P2' = distance"}
    return out


def main():
    digests = inputs.fetch()
    ann = distance.load_annotations(inputs.path(inputs.ANN630))
    rows = load_rows()
    assert len(rows) == 106 and sum(int(r["label"]) for r in rows) == 14
    dist = {r["type"]: distance.type_distances(r["root_ids"], ann) for r in rows}

    RES.mkdir(exist_ok=True)
    with open(RES / "distances_by_type.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["table_order", "type", "label", "n_neurons", "n_soma", "soma_fallback",
                    "D_min_um", "D_mean_um", "A_min_um", "A_mean_um", "model", "P2"])
        for r in rows:
            d = dist[r["type"]]
            w.writerow([r["table_order"], r["type"], r["label"], d["n_neurons"], d["n_soma"], int(d["soma_fallback"]),
                        f"{d['D_min']:.3f}", f"{d['D_mean']:.3f}", f"{d['A_min']:.3f}", f"{d['A_mean']:.3f}",
                        r["model"], r["P2"]])

    main_set = run_set(rows, dist, "106 types (primary)")
    no_fb = [r for r in rows if not dist[r["type"]]["soma_fallback"]]
    sens = run_set(no_fb, dist, f"{len(no_fb)} types with soma coordinates")

    y = np.array([int(r["label"]) for r in rows])
    dmin = np.array([dist[r["type"]]["D_min"] for r in rows])
    desc = {
        "spearman_Dmin_model": distance.spearman(dmin, [float(r["model"]) for r in rows]),
        "spearman_Dmin_P2": distance.spearman(dmin, [float(r["P2"]) for r in rows]),
        "spearman_Dmin_n_neurons": distance.spearman(dmin, [float(r["n_neurons"]) for r in rows]),
        "D_min_positives_um": sorted(round(float(x), 1) for x in dmin[y == 1]),
        "D_min_negatives_median_um": float(np.median(dmin[y == 0])),
        "D_min_negatives_range_um": [float(dmin[y == 0].min()), float(dmin[y == 0].max())],
        "D_min_positives_median_um": float(np.median(dmin[y == 1])),
        "soma_fallback_types": [r["type"] for r in rows if dist[r["type"]]["soma_fallback"]],
    }

    # Section 6, item 4: coordinates against the 783 file, matched by supervoxel_id
    ann783 = distance.load_annotations(inputs.path(inputs.ANN783), key="supervoxel_id")
    ids = sorted({i for r in rows for i in r["root_ids"]} | set(distance.MN9))
    matched, diffs, soma_both = 0, [], 0
    for i in ids:
        sv = ann[i]["supervoxel_id"]
        if sv is not None and sv in ann783:
            matched += 1
            a, b = ann[i]["soma"], ann783[sv]["soma"]
            if a is not None and b is not None:
                soma_both += 1
                diffs.append(float(np.linalg.norm(a - b)))
    desc["check_783"] = {"neurons": len(ids), "matched_by_supervoxel": matched, "soma_in_both": soma_both,
                         "max_soma_diff_um": max(diffs) if diffs else None,
                         "n_soma_diff_over_1um": sum(d > 1 for d in diffs)}

    summary = {"time_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "commit": git_commit(), "inputs": digests,
               "scripts": {p: hashlib.sha256((HERE / p).read_bytes()).hexdigest()
                           for p in ("analysis.py", "distance.py", "inputs.py")},
               "q032_metrics_sha256": hashlib.sha256((Q032 / "metrics.py").read_bytes()).hexdigest(),
               "bootstrap": {"n": metrics.N_BOOT, "seed": metrics.SEED, "delta": DELTA},
               "primary": main_set, "sensitivity_without_fallback": sens, "descriptive": desc}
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
    print(json.dumps({"verdict": main_set["verdict"], "rule": main_set["verdict_rule"],
                      "sensitivity": sens["verdict"]}, indent=1))


if __name__ == "__main__":
    main()

"""Q-032 main analysis, run once after the preregistration was published.

python3 analysis.py                  (Q032_REPLAY=1: accept the published control rates instead of spike files)
  reads data/screen_types.csv (build_table.py) and the model's FlyWire v630 connectivity,
  computes P1-P3, all metrics, the paired bootstrap and the verdict, and writes results/.
Every run appends a line to runs/log.jsonl (UTC time, git commit, input hashes, outputs).
"""

import csv
import datetime as dt
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

import build_table
import inputs
import metrics
import predictors

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
LOG = HERE / "runs" / "log.jsonl"
PREREG_URL = "https://secondsubstrate.scarlabs.work/articles/shiu-screen-preregistration/"


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def script_hashes():
    return {p.name: inputs.sha256(p) for p in sorted(HERE.glob("*.py"))}


def log(step, **extra):
    LOG.parent.mkdir(exist_ok=True)
    rec = {"utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "step": step,
           "commit": git_commit(), "scripts_sha256": script_hashes(), **extra}
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def load_table():
    with open(build_table.OUT, newline="") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r["table_order"]))
    return rows


def load_connectome():
    """Model neuron index (completeness file order) and the signed, normalised W."""
    ids = []
    with open(inputs.path("2023_03_23_completeness_630_final.csv"), newline="") as f:
        for row in csv.reader(f):
            if row and row[0].isdigit():
                ids.append(int(row[0]))
    index = {fid: i for i, fid in enumerate(ids)}
    t = pq.read_table(inputs.path("2023_03_23_connectivity_630_final.parquet"),
                      columns=["Presynaptic_ID", "Postsynaptic_ID", "Connectivity", "Excitatory"])
    pre_id = t["Presynaptic_ID"].to_numpy()
    post_id = t["Postsynaptic_ID"].to_numpy()
    pre = np.array([index[int(x)] for x in pre_id])
    post = np.array([index[int(x)] for x in post_id])
    contacts = t["Connectivity"].to_numpy().astype(float)
    sign = t["Excitatory"].to_numpy().astype(float)
    w = predictors.build_w(pre, post, contacts, sign, len(ids))
    return index, w, {"neurons": len(ids), "rows": len(pre), "nonzero": int(w.nnz),
                      "contacts": float(contacts.sum())}


def shortest_path_score(value):
    """Published shortest path: shorter = higher score; 'No path' lowest."""
    return -99.0 if str(value).strip().lower() == "no path" else -float(value)


def scores_table(rows, index, w):
    sets = [[index[int(x)] for x in r["root_ids"].split()] for r in rows]
    targets = [index[m] for m in build_table.MN9]
    p1, p2 = predictors.p1_p2(w, sets, targets)
    p3, a, terms = predictors.p3(w, sets, targets)
    out = {
        "model": np.array([float(r["model_score"]) for r in rows]),
        "P1": p1, "P2": p2, "P3": p3,
        "model_200hz": np.array([(float(r["mn9_200hz_left"]) + float(r["mn9_200hz_right"])) / 2 for r in rows]),
        "published_shortest_path": np.array([shortest_path_score(r["published_shortest_path"]) for r in rows]),
    }
    return out, {"p3_scale_a": a, "p3_spectral_radius": predictors.P3_RADIUS / a, "p3_terms": terms}


def point_metrics(scores, y):
    return {"AP": metrics.average_precision(scores, y), "AUROC": metrics.auroc(scores, y),
            "precision_top11": metrics.precision_at_k(scores, y, 11)}


def control_passed():
    """The positive control passed on exactly the current table, inputs and accepted outputs."""
    p = HERE / "results" / "positive_control_manifest.json"
    if not p.exists():
        return False
    m = json.loads(p.read_text())
    if not m.get("passed") or m["screen_types_sha256"] != inputs.sha256(build_table.OUT):
        return False
    if any(inputs.sha256(HERE / n) != h for n, h in m["control_scripts_sha256"].items()):
        return False
    if any(inputs.sha256(inputs.path(n)) != h for n, h in m["inputs_sha256"].items()):
        return False
    rows = {r["type"]: r for r in load_table()}
    if os.environ.get("Q032_REPLAY") == "1":
        # replay: the accepted control rates (published) stand in for the spike files
        rates = HERE / "results" / "positive_control_rates.csv"
        return rates.exists() and inputs.sha256(rates) == m["rates_sha256"] and len(m["outputs_sha256"]) == len(rows)
    spikes = inputs.EXTERNAL / "pc_spikes"
    return len(m["outputs_sha256"]) == len(rows) and all(
        inputs.sha256(spikes / f"50_Hz_{rows[t]['pickle_name']}.parquet") == h
        for t, h in m["outputs_sha256"].items())


def main():
    if not control_passed():
        raise SystemExit("positive control has not passed on the current table, inputs and outputs "
                         "(results/positive_control_manifest.json): no comparison")
    start = log("analysis start", prereg=PREREG_URL)
    digests = inputs.fetch()
    rows = load_table()
    y = np.array([int(r["label"]) for r in rows])
    index, w, cinfo = load_connectome()
    s, p3info = scores_table(rows, index, w)
    RES.mkdir(exist_ok=True)

    with open(RES / "scores_by_type.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["table_order", "type", "label", "observed_fraction", "n_neurons"] + list(s))
        for i, r in enumerate(rows):
            wr.writerow([r["table_order"], r["type"], y[i], r["observed_fraction"], r["n_neurons"]]
                        + [repr(float(s[k][i])) for k in s])

    pm = {k: point_metrics(v, y) for k, v in s.items()}
    with open(RES / "metrics.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["predictor", "role", "AP", "AUROC", "precision_top11"])
        roles = {"model": "model (published 50 Hz MN9 rate)", "P2": "primary anatomical predictor",
                 "P1": "secondary", "P3": "secondary", "model_200hz": "descriptive",
                 "published_shortest_path": "descriptive; seen before preregistration"}
        for k, v in pm.items():
            wr.writerow([k, roles[k], repr(v["AP"]), repr(v["AUROC"]), repr(v["precision_top11"])])

    boot = {}
    for other in ("P2", "P1", "P3"):
        d_ap, d_auc = metrics.paired_stratified_bootstrap(s["model"], s[other], y)
        boot[other] = {"dAP": pm["model"]["AP"] - pm[other]["AP"],
                       "dAUROC": pm["model"]["AUROC"] - pm[other]["AUROC"],
                       "dAP_ci": metrics.interval(d_ap), "dAUROC_ci": metrics.interval(d_auc)}
    v_ap = metrics.verdict(*boot["P2"]["dAP_ci"])
    v_auc = metrics.verdict(*boot["P2"]["dAUROC_ci"])
    overall = metrics.overall_verdict(v_ap, v_auc)

    with open(RES / "bootstrap.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["comparison", "role", "dAP", "dAP_lo", "dAP_hi", "dAUROC", "dAUROC_lo", "dAUROC_hi"])
        for k, b in boot.items():
            wr.writerow([f"model - {k}", "primary" if k == "P2" else "secondary",
                         repr(b["dAP"]), *map(repr, b["dAP_ci"]), repr(b["dAUROC"]), *map(repr, b["dAUROC_ci"])])

    lines = [
        f"Q-032 analysis, {start['utc']}, commit {start['commit']}",
        f"types: {len(rows)}, positives: {int(y.sum())}, negatives: {int(len(y) - y.sum())}",
        f"connectome: {cinfo}",
        f"P3: {p3info}",
        "",
        "point metrics (AP / AUROC / precision among top 11):",
    ]
    for k, v in pm.items():
        lines.append(f"  {k:24s} {v['AP']:.4f}  {v['AUROC']:.4f}  {v['precision_top11']:.4f}")
    lines += ["", f"paired stratified bootstrap, {metrics.N_BOOT} replicates, seed {metrics.SEED}, 95% percentile intervals:"]
    for k, b in boot.items():
        lines.append(f"  model - {k}: dAP {b['dAP']:+.4f} [{b['dAP_ci'][0]:+.4f}, {b['dAP_ci'][1]:+.4f}]  "
                     f"dAUROC {b['dAUROC']:+.4f} [{b['dAUROC_ci'][0]:+.4f}, {b['dAUROC_ci'][1]:+.4f}]")
    lines += ["", f"delta = {metrics.DELTA}", f"verdict AP: {v_ap}", f"verdict AUROC: {v_auc}",
              f"overall verdict (model vs P2): {overall}"]
    (RES / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    log("analysis done", inputs=digests, verdict=overall, outputs=sorted(p.name for p in RES.iterdir()))


if __name__ == "__main__":
    main()

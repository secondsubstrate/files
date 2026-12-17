"""Q-043 main analysis: linear predictors on the Shiu model's own weights against the model's
published rates, on the 106-type screen. Run only after the preregistration is published and
an archive snapshot of it exists (release/prereg-manifest.json; see release.py).

python3 linear_analysis.py
  reuses the type table, labels, metrics, bootstrap and positive control of Q-032
  (folder q032/ next to this file, or ../q-032-shiu-screen-baselines in the repository),
  computes L1-L3 (linear.py), and writes results/. Every run appends to runs/log.jsonl.
"""

import csv
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from scipy.stats import rankdata, spearmanr

HERE = Path(__file__).resolve().parent
Q032 = HERE / "q032" if (HERE / "q032").exists() else HERE.parent / "q-032-shiu-screen-baselines"
sys.path.insert(0, str(Q032))

import analysis as q032  # noqa: E402
import build_table  # noqa: E402
import inputs  # noqa: E402
import metrics  # noqa: E402
import predictors  # noqa: E402

import linear  # noqa: E402

RES = HERE / "results"
LOG = HERE / "runs" / "log.jsonl"
RELEASE = HERE / "release" / "prereg-manifest.json"
PREREG_URL = "https://secondsubstrate.scarlabs.work/articles/shiu-linear-preregistration/"
SCORING_CODE = {"linear.py": HERE / "linear.py", "linear_analysis.py": HERE / "linear_analysis.py",
                **{f"q032/{n}": Q032 / n for n in ("metrics.py", "predictors.py", "analysis.py", "build_table.py")}}


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def log(step, **extra):
    LOG.parent.mkdir(exist_ok=True)
    hashes = {p.name: inputs.sha256(p) for p in sorted(HERE.glob("*.py"))}
    hashes.update({k: inputs.sha256(p) for k, p in SCORING_CODE.items() if k.startswith("q032/")})
    rec = {"utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "step": step,
           "commit": git_commit(), "scripts_sha256": hashes, **extra}
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def released():
    """The preregistration was released, the address of an archive snapshot is recorded (the snapshot
    itself is not fetched or compared here), and the analysis code has the hashes recorded at release."""
    if not RELEASE.exists():
        return "no release manifest (the preregistration has not been published)"
    m = json.loads(RELEASE.read_text())
    if not m.get("snapshot", {}).get("url"):
        return "no archive snapshot of the preregistration is recorded"
    for name, p in SCORING_CODE.items():
        if inputs.sha256(p) != m["scoring_code_sha256"][name]:
            return f"{name} differs from the released version"
    return None


def load_connectome():
    """Neuron index (completeness file order), the model's signed integer weights U, and the
    input-normalised W of Q-032."""
    ids = []
    with open(inputs.path("2023_03_23_completeness_630_final.csv"), newline="") as f:
        for row in csv.reader(f):
            if row and row[0].isdigit():
                ids.append(int(row[0]))
    index = {fid: i for i, fid in enumerate(ids)}
    t = pq.read_table(inputs.path("2023_03_23_connectivity_630_final.parquet"),
                      columns=["Presynaptic_ID", "Postsynaptic_ID", "Presynaptic_Index", "Postsynaptic_Index",
                               "Connectivity", "Excitatory", "Excitatory x Connectivity"])
    pre = np.array([index[int(x)] for x in t["Presynaptic_ID"].to_numpy()])
    post = np.array([index[int(x)] for x in t["Postsynaptic_ID"].to_numpy()])
    contacts = t["Connectivity"].to_numpy()
    sign = t["Excitatory"].to_numpy()
    signed = t["Excitatory x Connectivity"].to_numpy()
    # the model reads the index columns and the product column; they must agree with ours
    if not (np.array_equal(pre, t["Presynaptic_Index"].to_numpy())
            and np.array_equal(post, t["Postsynaptic_Index"].to_numpy())
            and np.array_equal(signed, contacts * sign)):
        raise SystemExit("connectivity file: index or product columns disagree with IDs, contacts and sign")
    u = linear.build_u(pre, post, signed, len(ids))
    w = predictors.build_w(pre, post, contacts.astype(float), sign.astype(float), len(ids))
    return index, u, w, {"neurons": len(ids), "rows": len(pre), "nonzero": int(u.nnz),
                         "contacts": int(contacts.sum())}


def scores_table(rows, index, u, w):
    sets = [[index[int(x)] for x in r["root_ids"].split()] for r in rows]
    targets = [index[m] for m in build_table.MN9]
    a1, a2 = linear.path_counts(u, sets, targets)
    l3, a, terms = predictors.p3(u.astype(float), sets, targets)
    p1, p2 = predictors.p1_p2(w, sets, targets)
    s = {"model": np.array([float(r["model_score"]) for r in rows]),
         "L1": linear.l1(a1)}
    for name, g in linear.GAINS.items():
        s[name] = linear.l2(a1, a2, g)
    s["L3"] = l3
    s["two_step_only"] = linear.two_step_only(a2)
    s["P2"] = p2
    return s, a1, a2, {"l3_scale_a": a, "spectral_radius_U": predictors.P3_RADIUS / a, "l3_terms": terms,
                       "gain_K": linear.K, "K_times_radius": linear.K * predictors.P3_RADIUS / a}


def check_p2_against_q032(rows, p2):
    """P2 recomputed here must equal the published Q-032 scores."""
    with open(Q032 / "results" / "scores_by_type.csv", newline="") as f:
        pub = {r["type"]: float(r["P2"]) for r in csv.DictReader(f)}
    if any(pub[r["type"]] != float(p2[i]) for i, r in enumerate(rows)):
        raise SystemExit("P2 recomputed here differs from the published Q-032 scores")


def verdict(lo, hi):
    return metrics.verdict(lo, hi).replace("P2", "L2")


ROLES = {"model": "model (published 50 Hz MN9 rate)", "L2": "primary linear predictor (gain K)",
         "L1": "secondary", "L3": "secondary", "L2_gain_quarter": "descriptive (gain K/4)",
         "L2_gain_x4": "descriptive (gain 4K)", "two_step_only": "descriptive (large-gain limit)",
         "P2": "Q-032 primary predictor (input-normalised), recomputed"}
COMPARISONS = [("model", "L2", "primary"), ("model", "L1", "secondary"), ("model", "L3", "secondary"),
               ("L2", "P2", "secondary"), ("model", "L2_gain_quarter", "descriptive"),
               ("model", "L2_gain_x4", "descriptive"), ("model", "two_step_only", "descriptive")]


def main():
    why = released()
    if why:
        raise SystemExit(f"{why}: no comparison")
    os.environ["Q032_REPLAY"] = "1"
    if not q032.control_passed():
        raise SystemExit("the Q-032 positive control does not match the current table and inputs: no comparison")
    start = log("analysis start", prereg=PREREG_URL, release=json.loads(RELEASE.read_text()))
    digests = inputs.fetch()
    rows = q032.load_table()
    y = np.array([int(r["label"]) for r in rows])
    index, u, w, cinfo = load_connectome()
    s, a1, a2, info = scores_table(rows, index, u, w)
    check_p2_against_q032(rows, s["P2"])
    RES.mkdir(exist_ok=True)

    ranks = {k: rankdata(-v, method="average") for k, v in s.items()}
    with open(RES / "scores_by_type.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["table_order", "type", "label", "observed_fraction", "n_neurons", "A1", "A2"] + list(s)
                    + ["rank_model", "rank_L2", "rank_P2"])
        for i, r in enumerate(rows):
            wr.writerow([r["table_order"], r["type"], y[i], r["observed_fraction"], r["n_neurons"],
                         int(a1[i]), int(a2[i])] + [repr(float(s[k][i])) for k in s]
                        + [repr(float(ranks[k][i])) for k in ("model", "L2", "P2")])

    pm = {k: q032.point_metrics(v, y) for k, v in s.items()}
    with open(RES / "metrics.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["predictor", "role", "AP", "AUROC", "precision_top11"])
        for k, v in pm.items():
            wr.writerow([k, ROLES[k], repr(v["AP"]), repr(v["AUROC"]), repr(v["precision_top11"])])

    boot = {}
    for a, b, role in COMPARISONS:
        d_ap, d_auc = metrics.paired_stratified_bootstrap(s[a], s[b], y)
        boot[(a, b)] = {"role": role, "dAP": pm[a]["AP"] - pm[b]["AP"], "dAUROC": pm[a]["AUROC"] - pm[b]["AUROC"],
                        "dAP_ci": metrics.interval(d_ap), "dAUROC_ci": metrics.interval(d_auc)}
    v_ap = verdict(*boot[("model", "L2")]["dAP_ci"])
    v_auc = verdict(*boot[("model", "L2")]["dAUROC_ci"])
    overall = metrics.overall_verdict(v_ap, v_auc)

    with open(RES / "bootstrap.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["comparison", "role", "dAP", "dAP_lo", "dAP_hi", "dAUROC", "dAUROC_lo", "dAUROC_hi"])
        for (a, b), r in boot.items():
            wr.writerow([f"{a} - {b}", r["role"], repr(r["dAP"]), *map(repr, r["dAP_ci"]),
                         repr(r["dAUROC"]), *map(repr, r["dAUROC_ci"])])

    rho_p2 = float(spearmanr(s["L2"], s["P2"]).statistic)
    rho_model = float(spearmanr(s["L2"], s["model"]).statistic)
    lines = [
        f"Q-043 analysis, {start['utc']}, commit {start['commit']}",
        f"types: {len(rows)}, positives: {int(y.sum())}, negatives: {int(len(y) - y.sum())}",
        f"connectome: {cinfo}",
        f"linear: {info}",
        f"L2: negative for {int((s['L2'] < 0).sum())} types, zero for {int((s['L2'] == 0).sum())}; "
        f"Spearman with P2 {rho_p2:.4f}, with the model's rates {rho_model:.4f}",
        "ranks of the positive types (1 = highest; ties share the average rank), model / L2 / P2:",
    ]
    for i, r in enumerate(rows):
        if y[i]:
            lines.append(f"  {r['type']:14s} {ranks['model'][i]:6.1f} {ranks['L2'][i]:6.1f} {ranks['P2'][i]:6.1f}")
    lines += ["", "point metrics (AP / AUROC / precision among top 11):"]
    for k, v in pm.items():
        lines.append(f"  {k:18s} {v['AP']:.4f}  {v['AUROC']:.4f}  {v['precision_top11']:.4f}")
    lines += ["", f"paired stratified bootstrap, {metrics.N_BOOT} replicates, seed {metrics.SEED}, 95% percentile intervals:"]
    for (a, b), r in boot.items():
        lines.append(f"  {a} - {b} ({r['role']}): dAP {r['dAP']:+.4f} [{r['dAP_ci'][0]:+.4f}, {r['dAP_ci'][1]:+.4f}]  "
                     f"dAUROC {r['dAUROC']:+.4f} [{r['dAUROC_ci'][0]:+.4f}, {r['dAUROC_ci'][1]:+.4f}]")
    for k in ("L2_gain_quarter", "L2_gain_x4"):
        d = pm[k]["AP"] - pm["L2"]["AP"]
        if abs(d) > 0.10:
            lines.append(f"  FLAG: the AP of L2 depends on the gain: AP({k}) - AP(L2) = {d:+.4f}")
    lines += ["", f"delta = {metrics.DELTA}", f"verdict AP: {v_ap}", f"verdict AUROC: {v_auc}",
              f"overall verdict (model vs L2): {overall}"]
    (RES / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    log("analysis done", inputs=digests, verdict=overall, outputs=sorted(p.name for p in RES.iterdir()))


if __name__ == "__main__":
    main()

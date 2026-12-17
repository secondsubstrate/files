"""Q-088 analysis (PROTOCOL.md). Writes results/. Deterministic; a few minutes on one core (run with nice).

Per noise draw of Q-080 (MN9 spikes per screened type) and for the two reference scores, the paired stratified
bootstrap of Q-032's metrics.py (loaded by path, unchanged) of the model against the geometric baselines of Q-083b
(O_frac_5 primary, O_gauss_5 secondary), P2 (secondary) and S_frac_5 of Q-083c (reference only); Q-083b's verdict rule.
Inputs are committed files of Q-080, Q-083b, Q-083c and Q-032; no network.
"""

import csv
import datetime as dt
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
RES = HERE / "results"


def _pick(repo, bundle):
    """Folder in the repository (research/), else the copy in the published bundle (files/shiu-weight-noise/q088/)."""
    return repo if repo.exists() else bundle


Q032 = _pick(RESEARCH / "q-032-shiu-screen-baselines", HERE / "inputs" / "q032")
Q080 = _pick(RESEARCH / "q-080-shiu-weight-noise", HERE.parent)
Q083B = _pick(RESEARCH / "q-083b-shiu-screen-overlap", HERE / "inputs" / "q083b")
Q083C = _pick(RESEARCH / "q-083c-shiu-screen-signed-overlap", HERE / "inputs" / "q083c")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


metrics = _load("q032_metrics", Q032 / "metrics.py")
DELTA = metrics.DELTA

PRIMARY = "O_frac_5"
SECONDARY = ("O_gauss_5", "P2")
REFERENCE_ONLY = ("S_frac_5",)
COMPARISONS = (PRIMARY,) + SECONDARY + REFERENCE_ONLY
GATE = {"AP": 0.7215, "AUROC": 0.8494}  # Q-083's model row (Q-083b metrics.csv, primary set)
GATE_TOL = 0.01
ARMS = ("A", "B", "C", "F", "H")


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_table():
    """Rows in Q-083b's table order with label, baselines, published model score and all Q-080 spike columns."""
    base = read_csv(Q083B / "results" / "overlap_by_type.csv")
    signed = {r["type"]: r for r in read_csv(Q083C / "results" / "signed_by_type.csv")}
    noise = {r["type"]: r for r in read_csv(Q080 / "results" / "by_type.csv")}
    draws = [c[len("spikes_"):] for c in read_csv(Q080 / "results" / "by_type.csv")[0] if c.startswith("spikes_")]
    common = [r for r in base if r["type"] in noise and r["type"] in signed]
    rows = []
    for r in common:
        n = noise[r["type"]]
        rows.append({
            "type": r["type"], "label": int(r["label"]),
            "O_frac_5": float(r["O_frac_5"]), "O_gauss_5": float(r["O_gauss_5"]), "P2": float(r["P2"]),
            "S_frac_5": float(signed[r["type"]]["S_frac_5"]),
            "published": float(r["model"]), "reference": float(n["reference_spikes"]),
            **{d: float(n["spikes_" + d]) for d in draws},
        })
    return rows, draws, len(base)


def check_draw_files(draws):
    """spikes_<draw> in by_type.csv equals the sum of the two MN9 columns in draws/<draw>.csv."""
    by_type = {r["type"]: r for r in read_csv(Q080 / "results" / "by_type.csv")}
    bad = []
    for d in draws:
        for r in read_csv(Q080 / "results" / "draws" / f"{d}.csv"):
            s = int(r["spikes_mn9_720575940645521262"]) + int(r["spikes_mn9_720575940660219265"])
            if s != int(by_type[r["type"]]["spikes_" + d]):
                bad.append((d, r["type"]))
    return bad


def boot(a, b, y):
    d_ap, d_auc = metrics.paired_stratified_bootstrap(a, b, y)
    return {"dAP": float(metrics.average_precision(a, y) - metrics.average_precision(b, y)),
            "dAP_ci": metrics.interval(d_ap),
            "dAUROC": float(metrics.auroc(a, y) - metrics.auroc(b, y)),
            "dAUROC_ci": metrics.interval(d_auc)}


def verdict(b_model, b_chance):
    """Q-083b section 5, first rule that holds (as in Q-083b analysis.py; "overlap" read as the baseline compared)."""
    if b_model["dAP_ci"][1] < DELTA and b_model["dAUROC_ci"][1] < DELTA:
        return 1, "The baseline ranks the screen no worse than the model"
    if b_model["dAP_ci"][0] > 0 and b_model["dAUROC_ci"][0] > 0:
        return 2, "The model ranks the screen better than the baseline"
    if b_chance["dAUROC_ci"][0] > 0:
        return 3, "The baseline ranks above chance; the model is not distinguishable from it"
    return 4, "Not distinguishable on this sample"


def score_rows(rows, draws):
    y = np.array([r["label"] for r in rows])
    col = lambda k: np.array([r[k] for r in rows])
    # rule 3 asks whether the baseline itself ranks above chance: its own interval against a constant score
    chance = {c: boot(col(c), np.zeros(len(rows)), y) for c in COMPARISONS}
    out = []
    for name in ("published", "reference") + tuple(draws):
        m = col(name)
        arm = name[0] if name in draws else "ref"
        ap, auc = metrics.average_precision(m, y), metrics.auroc(m, y)
        for comp in COMPARISONS:
            b = boot(m, col(comp), y)
            row = {"score": name, "arm": arm, "comparison": comp,
                   "model_AP": ap, "model_AUROC": auc,
                   "base_AP": metrics.average_precision(col(comp), y), "base_AUROC": metrics.auroc(col(comp), y),
                   "dAP": b["dAP"], "dAP_lo": b["dAP_ci"][0], "dAP_hi": b["dAP_ci"][1],
                   "dAUROC": b["dAUROC"], "dAUROC_lo": b["dAUROC_ci"][0], "dAUROC_hi": b["dAUROC_ci"][1]}
            rule, text = verdict(b, chance[comp])
            row["verdict_rule"], row["verdict"] = rule, text
            out.append(row)
    return out, chance


def by_arm(per):
    out = []
    for comp in COMPARISONS:
        for arm in ARMS:
            xs = [r for r in per if r["arm"] == arm and r["comparison"] == comp]
            out.append({
                "comparison": comp, "arm": arm, "n_draws": len(xs),
                "dAP_lo_above_0": sum(r["dAP_lo"] > 0 for r in xs),
                "dAUROC_hi_below_0": sum(r["dAUROC_hi"] < 0 for r in xs),
                "dAUROC_lo_above_0": sum(r["dAUROC_lo"] > 0 for r in xs),
                **{f"verdict_{k}": sum(r["verdict_rule"] == k for r in xs) for k in (1, 2, 3, 4)},
                "model_AP_min": min(r["model_AP"] for r in xs), "model_AP_max": max(r["model_AP"] for r in xs),
                "model_AUROC_min": min(r["model_AUROC"] for r in xs),
                "model_AUROC_max": max(r["model_AUROC"] for r in xs),
                "dAP_lo_min": min(r["dAP_lo"] for r in xs),
                "dAUROC_hi_min": min(r["dAUROC_hi"] for r in xs),
            })
    return out


def words(arm_rows):
    """Sentences by the wording rule of PROTOCOL.md section 5 (A, F, H; C as control; B numbers only)."""
    names = {PRIMARY: "overlap", "O_gauss_5": "Gaussian overlap (O_gauss_5)", "P2": "P2"}
    lines = []
    for comp in (PRIMARY,) + SECONDARY:
        for arm in ARMS:
            a = next(r for r in arm_rows if r["arm"] == arm and r["comparison"] == comp)
            n, k = a["n_draws"], a["dAP_lo_above_0"]
            j, i = a["dAUROC_hi_below_0"], a["dAUROC_lo_above_0"]
            if arm in ("B", "C"):
                what = "draws, numbers only" if arm == "B" else "reruns without weight noise, control"
                lines.append(f"{comp}, arm {arm} [{what}]: ΔAP interval above 0 in {k} of {n}; "
                             f"ΔAUROC interval below 0 in {j} of {n}, above 0 in {i} of {n}.")
                continue
            ap = (f"the model's advantage over {names[comp]} by AP survives noise of this size" if k == n
                  else f"the model's advantage over {names[comp]} by AP holds in {k} of {n} draws")
            auc = (f"in {j} draw{'s' if j > 1 else ''} {names[comp]} ranks better by AUROC" if j
                   else f"by AUROC the model and {names[comp]} are not distinguishable")
            if i:
                auc += f"; in {i} of {n} draws the model ranks better by AUROC"
            lines.append(f"{comp}, arm {arm}: {ap}; {auc}.")
    return lines


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except OSError:
        return "unknown"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    rows, draws, n_base = load_table()
    n_pos = sum(r["label"] for r in rows)
    if len(rows) < n_base and (len(rows) < 100 or n_pos < 12):
        raise SystemExit(f"kill criterion (b): {len(rows)} common types, {n_pos} positives")
    bad = check_draw_files(draws)
    if bad:
        raise SystemExit(f"by_type.csv does not match draws/: {bad[:5]}")

    y = np.array([r["label"] for r in rows])
    ref = np.array([r["reference"] for r in rows])
    gate = {"AP": metrics.average_precision(ref, y), "AUROC": metrics.auroc(ref, y)}
    gate_pass = all(abs(gate[k] - GATE[k]) <= GATE_TOL for k in GATE)

    per, chance = score_rows(rows, draws)
    arms = by_arm(per)

    RES.mkdir(exist_ok=True)
    fields = list(per[0])
    with open(RES / "per_draw.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in per:
            w.writerow({k: (f"{v:+.4f}" if k.startswith("d") else f"{v:.4f}") if isinstance(v, float) else v
                        for k, v in r.items()})
    with open(RES / "by_arm.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(arms[0]))
        w.writeheader()
        for r in arms:
            w.writerow({k: f"{v:.4f}" if isinstance(v, float) else v for k, v in r.items()})
    lines = words(arms)
    summary = {
        "time_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "commit": git_commit(),
        "n_types": len(rows), "n_pos": n_pos, "n_types_q083b": n_base, "draws": draws,
        "gate": {"reference_run": gate, "q083_model": GATE, "tolerance": GATE_TOL, "pass": gate_pass},
        "baseline_minus_chance": chance,
        "bootstrap": {"n": metrics.N_BOOT, "seed": metrics.SEED, "delta": DELTA},
        "sha256": {"analysis.py": sha(HERE / "analysis.py"), "q032_metrics.py": sha(Q032 / "metrics.py"),
                   "q080_by_type.csv": sha(Q080 / "results" / "by_type.csv"),
                   "q083b_overlap_by_type.csv": sha(Q083B / "results" / "overlap_by_type.csv"),
                   "q083c_signed_by_type.csv": sha(Q083C / "results" / "signed_by_type.csv")},
        "wording": lines,
    }
    (RES / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({"gate": summary["gate"], "wording": lines}, indent=1))


if __name__ == "__main__":
    main()

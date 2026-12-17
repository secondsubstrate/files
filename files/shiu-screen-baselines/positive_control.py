"""Positive control: rerun the Shiu et al. model (its own code, external/model.py at the pinned
commit) on the 106 screened types at 50 Hz, 30 one-second trials each, and compare with the
published per-type MN9 rates.

python3 positive_control.py run [--types a,b] [--n-proc N]   simulate (skips types already done)
python3 positive_control.py check                             compare with the published rates
python3 positive_control.py replay                            same check from our accepted rates CSV (no simulation)

Spike files go to external/pc_spikes/ (not in git); per-type MN9 rates to results/positive_control_rates.csv.
Pass criteria (preregistration): all 106 types simulated; Spearman rank correlation with the published
50 Hz rates >= 0.9; the same direction (rate > 0 or = 0) for >= 102 of 106 types; and the published rates
give the paper's matrix 10/1/4/91 under our reconstruction of the paper's count. Exit code 1 if not passed.
The model's input is stochastic and unseeded (as in the original code); the first completed output per type
counts (run_exp skips a type whose output file exists).
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import analysis
import build_table
import inputs

HERE = Path(__file__).resolve().parent
SPIKES = inputs.EXTERNAL / "pc_spikes"
RATES = HERE / "results" / "positive_control_rates.csv"
INVALID = inputs.EXTERNAL / "pc_invalid"
CONTROL_SCRIPTS = ("positive_control.py", "build_table.py", "inputs.py")
SUMMARY = HERE / "results" / "positive_control_summary.txt"
MANIFEST = HERE / "results" / "positive_control_manifest.json"
PAPER_ZERO = ("peacock", "peahen")
PAPER_MATRIX = (10, 1, 4, 91)
FREQ_HZ = 50
N_RUN = 30


def simulate(types, n_proc):
    sys.path.insert(0, str(inputs.EXTERNAL))
    from brian2 import Hz  # noqa: E402
    from model import default_params, run_exp  # noqa: E402  (Shiu et al. code, unmodified)
    params = dict(default_params)
    params["r_poi"] = FREQ_HZ * Hz
    assert params["n_run"] == N_RUN
    SPIKES.mkdir(parents=True, exist_ok=True)
    rows = {r["type"]: r for r in analysis.load_table()}
    for t in types:
        ids = [int(x) for x in rows[t]["root_ids"].split()]
        out = output_path(rows[t])
        if out.exists():
            if readable(out):
                analysis.log("positive control cache hit (first output kept)", type=t)
                continue
            keep = INVALID / f"{out.stem}.{analysis.dt.datetime.now(analysis.dt.timezone.utc):%Y%m%dT%H%M%S}.parquet"
            INVALID.mkdir(parents=True, exist_ok=True)
            analysis.log("positive control invalid output moved aside, rerun", type=t,
                         sha256=inputs.sha256(out), moved_to=keep.name)
            out.rename(keep)
        analysis.log("positive control simulate start", type=t, n_proc=n_proc)
        run_exp(exp_name=f"{FREQ_HZ}_Hz_{rows[t]['pickle_name']}", neu_exc=ids, params=params,
                path_res=SPIKES, path_comp=inputs.path("2023_03_23_completeness_630_final.csv"),
                path_con=inputs.path("2023_03_23_connectivity_630_final.parquet"), n_proc=n_proc)
        analysis.log("positive control simulate done", type=t)


def readable(path):
    import pandas as pd
    try:
        pd.read_parquet(path, columns=["flywire_id", "trial"])
        return True
    except Exception:  # noqa: BLE001
        return False


def output_path(row):
    return SPIKES / f"{FREQ_HZ}_Hz_{row['pickle_name']}.parquet"


def mn9_rates():
    """MN9 rates per type from the accepted outputs; an unreadable output is an error (delete it, log, rerun)."""
    import pandas as pd
    out = {}
    for r in analysis.load_table():
        p = output_path(r)
        if not p.exists():
            continue
        try:
            df = pd.read_parquet(p)
        except Exception as e:  # noqa: BLE001
            raise SystemExit(f"invalid output for {r['type']}: {p} ({e})")
        per_side = []
        for m in build_table.MN9:
            counts = np.zeros(N_RUN)
            sel = df[df["flywire_id"] == m]
            for trial, n in sel.groupby("trial").size().items():
                counts[int(trial)] = n
            per_side.append(counts.mean())  # spikes per 1 s trial = Hz
        out[r["type"]] = per_side
    return out


def rates_from_csv():
    """Accepted per-type MN9 rates as published in results/positive_control_rates.csv (for replay)."""
    with open(RATES, newline="") as f:
        return {r["type"]: [float(r[c]) for c in list(r)[3:5]] for r in csv.DictReader(f)}


def check(replay=False):
    rows = analysis.load_table()
    if replay:
        m = json.loads(MANIFEST.read_text())
        if inputs.sha256(RATES) != m["rates_sha256"]:
            raise SystemExit("results/positive_control_rates.csv does not match the manifest")
        rates = rates_from_csv()
    else:
        rates = mn9_rates()
    RATES.parent.mkdir(exist_ok=True)
    with open(RATES if not replay else HERE / "results" / "positive_control_rates_replay.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["type", "label", "published_mean_hz", "ours_mn9_720575940645521262_hz", "ours_mn9_720575940660219265_hz", "ours_mean_hz"])
        for r in rows:
            if r["type"] in rates:
                left, right = rates[r["type"]]
                w.writerow([r["type"], r["label"], r["model_score"], repr(float(left)), repr(float(right)),
                            repr(float((left + right) / 2))])
    matched = [r for r in rows if r["type"] in rates]
    pub = np.array([float(r["model_score"]) for r in matched])
    ours = np.array([sum(rates[r["type"]]) / 2 for r in matched])
    rho = spearmanr(pub, ours).statistic if len(matched) > 2 else float("nan")
    same = int(np.sum((pub > 0) == (ours > 0)))
    need = int(np.ceil(0.96 * len(rows)))
    y = np.array([int(r["label"]) for r in matched])

    def matrix(pred):
        return (int(np.sum(pred & (y == 1))), int(np.sum(pred & (y == 0))),
                int(np.sum(~pred & (y == 1))), int(np.sum(~pred & (y == 0))))

    literal = matrix(pub > 0)
    # our reconstruction of the paper's count (Results: 11 predicted positive): the two types whose only
    # non-zero published value is 0.033 Hz on one side (one spike in 30 trials) count as 0
    paper = matrix((pub > 0) & ~np.isin([r["type"] for r in matched], PAPER_ZERO))
    passed = (len(matched) == len(rows) and rho >= 0.9 and same >= need and paper == PAPER_MATRIX)
    lines = [
        f"matched types: {len(matched)} of {len(rows)}  (need all)",
        f"Spearman (ours vs published 50 Hz mean): {rho:.4f}  (need >= 0.9)",
        f"same direction (rate > 0 or not): {same} of {len(matched)}  (need >= {need})",
        f"confusion matrix from published rates, paper's count reconstructed (TP/FP/FN/TN): "
        f"{'/'.join(map(str, paper))}  (need {'/'.join(map(str, PAPER_MATRIX))})",
        f"confusion matrix from published rates, literal 'mean > 0': {'/'.join(map(str, literal))}",
        f"PASSED: {passed}",
        "types where the directions differ: " + ", ".join(
            f"{r['type']} (published {float(r['model_score']):.4f}, ours {o:.4f})"
            for r, o in zip(matched, ours) if (float(r["model_score"]) > 0) != (o > 0)),
    ]
    text = "\n".join(lines) + "\n"
    print(text, end="")
    if replay:
        return passed
    SUMMARY.write_text(text)
    MANIFEST.write_text(json.dumps({
        "utc": analysis.dt.datetime.now(analysis.dt.timezone.utc).isoformat(timespec="seconds"),
        "passed": bool(passed),
        "spearman": float(rho), "same_direction": same, "paper_matrix": list(paper),
        "screen_types_sha256": inputs.sha256(build_table.OUT),
        "inputs_sha256": {n: inputs.sha256(inputs.path(n)) for n in inputs.FILES},
        "control_scripts_sha256": {n: inputs.sha256(HERE / n) for n in CONTROL_SCRIPTS},
        "rates_sha256": inputs.sha256(RATES),
        "outputs_sha256": {r["type"]: inputs.sha256(output_path(r)) for r in matched},
    }, indent=1) + "\n")
    analysis.log("positive control check", matched=len(matched), spearman=float(rho), same_direction=same,
                 paper_matrix=paper, passed=bool(passed))
    return passed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "check", "replay"])
    ap.add_argument("--types", default="")
    ap.add_argument("--n-proc", type=int, default=8)
    a = ap.parse_args()
    if a.cmd == "run":
        all_types = [r["type"] for r in analysis.load_table()]
        types = a.types.split(",") if a.types else all_types
        simulate(types, a.n_proc)
    else:
        sys.exit(0 if check(replay=a.cmd == "replay") else 1)


if __name__ == "__main__":
    main()

"""Run the Q-089 runs with the authors' unmodified model code (PROTOCOL.md, section 3).

python run_runs.py --only R0 [--n-proc 9]

Each run: three experiments (P1 sugar 100 Hz; P2 sugar 100 Hz + bitter 100 Hz; P3 sugar 100 Hz + Ir94e 100 Hz), 30
trials of 1 s, run_exp of Shiu et al.'s model.py, on the connectivity file of the run (R0, C1-C3: the original;
A, B, F, H: the weight draws of Q-080, regenerated from its noise.py and checked against its log).
Heavy files live outside the repository in $Q089_RUN (default ~/second-substrate-runs/q089); the model inputs are
Q-080's copies in $Q080_RUN/external (default ~/second-substrate-runs/q080/external), checked by SHA-256.
Writes results/runs/<run>.csv (experiment, trial, MN9 spikes per neuron) and runs/log.jsonl.
A run whose CSV exists is skipped; no run starts after STOP_UTC or after CEILING_S seconds of logged computation,
or after a failed gate (PROTOCOL.md, sections 4 and 8).
"""

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
# In the repository Q-080 and Q-032 are sibling folders; in the published bundle this folder (q089/) sits inside
# Q-080's bundle, which has noise.py, runs/log.jsonl and q032/ (path lookup only; added after the runs).
Q080 = HERE.parent if (HERE.parent / "noise.py").exists() else HERE.parent / "q-080-shiu-weight-noise"
Q032 = HERE.parent / "q032" if (HERE.parent / "q032").exists() else HERE.parent / "q-032-shiu-screen-baselines"
sys.path.insert(0, str(Q080))
import noise  # noqa: E402  (Q-080, unchanged)

RUN = Path(os.environ.get("Q089_RUN", Path.home() / "second-substrate-runs" / "q089"))
EXTERNAL = Path(os.environ.get("Q080_RUN", Path.home() / "second-substrate-runs" / "q080")) / "external"
OUT = HERE / "results" / "runs"
LOG = HERE / "runs" / "log.jsonl"
SCHEDULE = ["R0", "C1", "C2", "C3", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "B1", "B2", "B3",
            "F1", "H1", "F2", "H2", "F3", "H3", "F4", "H4"]
# Q-092 (PROTOCOL.md, change 3): eight more arm-A draws, not made by Q-080; own stopping time and 2-hour ceiling.
Q092 = [f"A{k}" for k in range(9, 17)]
SCHEDULE = SCHEDULE + Q092
STOP_UTC = dt.datetime(2026, 12, 11, 12, 0, tzinfo=dt.timezone.utc)
CEILING_S = 6 * 3600
STOP_UTC_Q092 = dt.datetime(2026, 12, 13, 12, 0, tzinfo=dt.timezone.utc)
CEILING_S_Q092 = 2 * 3600
MN9 = (720575940660219265, 720575940645521262)  # the authors' id_mn9 ("# left" in figures.ipynb) first
EXPERIMENTS = {"P1": None, "P2": "neu_bitter", "P3": "neu_ir94e"}
RATE_HZ = 100
N_RUN = 30
CON = "2023_03_23_connectivity_630_final.parquet"
COMP = "2023_03_23_completeness_630_final.csv"
GATE_SUGAR = (0.8 * 67, 1.2 * 67)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def log(step, **kw):
    LOG.parent.mkdir(exist_ok=True)
    rec = {"utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "step": step, **kw}
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(rec, flush=True)


def read_log():
    if not LOG.exists():
        return []
    return [json.loads(x) for x in LOG.read_text().splitlines() if x.strip()]


def check_inputs():
    sys.path.insert(0, str(Q032))
    import inputs  # Q-032: sources and pinned SHA-256
    out = {}
    for name in (CON, COMP, "model.py", "utils.py"):
        out[name] = sha256(EXTERNAL / name)
        if out[name] != inputs.FILES[name][1]:
            raise SystemExit(f"SHA-256 mismatch for {name}")
    return out


def neurons():
    d = json.loads((HERE / "data" / "neurons.json").read_text())
    assert d["id_mn9"] == MN9[0]
    return d["groups"]


def q080_record(run):
    """The 'draw start' record of the same draw in Q-080's log."""
    for line in (Q080 / "runs" / "log.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("step") == "draw start" and r.get("draw") == run:
            return r
    raise SystemExit(f"draw {run} not in Q-080's log")


def same_factors(rec, ref, rtol=1e-12):
    keys = ("factor_mean", "factor_sd_log", "factor_min", "factor_max")
    return all(abs(rec[k] - ref[k]) <= rtol * abs(ref[k]) for k in keys)


def connectivity(run):
    """Path of the run's connectivity file (written if needed), its log record and whether it may be used."""
    arm, k = run[0], int(run[1:])
    if arm in "RC":
        return EXTERNAL / CON, {"arm": arm, "k": k, "connectivity_sha256": sha256(EXTERNAL / CON)}, True
    sig = noise.arm_sigma(arm)
    df, f = noise.perturb(pd.read_parquet(EXTERNAL / CON), arm, k, sig)
    path = RUN / "con" / f"{run}.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path)
    lf = np.log(f)
    rec = {"arm": arm, "k": k, "seed": noise.seed(arm, k), "sigma": sig, "connectivity_sha256": sha256(path),
           "factor_mean": float(f.mean()), "factor_sd_log": float(lf.std()), "factor_min": float(f.min()),
           "factor_max": float(f.max())}
    if run in Q092:  # no Q-080 record exists for these draws; seed and factor statistics are logged instead
        return path, rec, True
    ref = q080_record(run)
    rec["q080_connectivity_sha256"] = ref["connectivity_sha256"]
    rec["sha256_matches_q080"] = rec["connectivity_sha256"] == ref["connectivity_sha256"]
    rec["factors_match_q080"] = same_factors(rec, ref)
    return path, rec, rec["sha256_matches_q080"] or rec["factors_match_q080"]


def mn9_counts(path):
    """Per trial, spikes of each MN9 neuron (two arrays of length N_RUN)."""
    df = pd.read_parquet(path, columns=["flywire_id", "trial"])
    out = []
    for m in MN9:
        c = np.zeros(N_RUN, dtype=int)
        for trial, n in df[df["flywire_id"] == m].groupby("trial").size().items():
            c[int(trial)] += n
        out.append(c)
    return out


def rates(rows):
    """{experiment: rate of the primary MN9 in Hz} from CSV rows of one run."""
    out = {}
    for e in EXPERIMENTS:
        out[e] = sum(int(r[f"mn9_{MN9[0]}"]) for r in rows if r["experiment"] == e) / N_RUN
    return out


def gate(r):
    """PROTOCOL.md section 4: (passed, reason)."""
    ok_sugar = GATE_SUGAR[0] <= r["P1"] <= GATE_SUGAR[1]
    p2, p3 = r["P2"] / r["P1"] if r["P1"] else float("inf"), r["P3"] / r["P1"] if r["P1"] else float("inf")
    return ok_sugar and p2 <= 0.5 and p3 <= 0.5, {"sugar_hz": r["P1"], "P2/P1": p2, "P3/P1": p3}


def run_one(run, n_proc):
    sys.path.insert(0, str(EXTERNAL))
    from brian2 import Hz
    from model import default_params, run_exp  # Shiu et al., unmodified
    groups = neurons()
    con, rec, usable = connectivity(run)
    if not usable:
        log("run skipped: weight draw differs from Q-080's (SHA-256 and factor statistics)", run=run, **rec)
        con.unlink()
        return
    log("run start", run=run, n_proc=n_proc, **rec)
    spikes = RUN / "spikes" / run
    spikes.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rows = []
    for e, g2 in EXPERIMENTS.items():
        params = dict(default_params)
        params["r_poi"] = RATE_HZ * Hz
        params["r_poi2"] = (RATE_HZ if g2 else 0) * Hz
        assert params["n_run"] == N_RUN
        out = spikes / f"{run}_{e}.parquet"
        if out.exists():
            try:
                pd.read_parquet(out, columns=["trial"])
            except Exception:  # noqa: BLE001  (a file cut off by an interrupted run)
                out.unlink()
        run_exp(exp_name=out.stem, neu_exc=groups["neu_sugar"], neu_exc2=groups[g2] if g2 else [], params=params,
                path_res=spikes, path_comp=EXTERNAL / COMP, path_con=con, n_proc=n_proc)
        a, b = mn9_counts(out)
        rows += [[e, t, int(a[t]), int(b[t])] for t in range(N_RUN)]
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / f"{run}.csv.part"
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["experiment", "trial", f"mn9_{MN9[0]}", f"mn9_{MN9[1]}"])
        w.writerows(rows)
    tmp.rename(OUT / f"{run}.csv")
    if run[0] not in "RC":
        con.unlink()
    log("run done", run=run, seconds=round(time.time() - t0), csv_sha256=sha256(OUT / f"{run}.csv"))
    if run == "R0":
        with open(OUT / "R0.csv", newline="") as f:
            passed, vals = gate(rates(list(csv.DictReader(f))))
        log("gate " + ("passed" if passed else "FAILED: no further run (PROTOCOL.md section 4)"), **vals)


def blocked(run):
    """Reason not to start a run, or None."""
    recs = read_log()
    if run in Q092:
        if dt.datetime.now(dt.timezone.utc) > STOP_UTC_Q092:
            return "Q-092 stopping time 2026-12-13 12:00 UTC passed"
        if sum(r.get("seconds", 0) for r in recs if r.get("step") == "run done" and r.get("run") in Q092) >= CEILING_S_Q092:
            return "Q-092 2-hour ceiling reached"
        if not any(r["step"] == "gate passed" for r in recs):
            return "gate not passed"
        return None
    if dt.datetime.now(dt.timezone.utc) > STOP_UTC:
        return "stopping time 2026-12-11 12:00 UTC passed"
    if sum(r.get("seconds", 0) for r in recs if r.get("step") == "run done") >= CEILING_S:
        return "6-hour ceiling reached"
    if run != "R0" and not any(r["step"] == "gate passed" for r in recs):
        return "gate not passed"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--n-proc", type=int, default=9)
    a = ap.parse_args()
    log("process start", inputs_sha256=check_inputs(),
        scripts_sha256={n: sha256(HERE / n) for n in ("run_runs.py", "neurons.py")} | {"q080/noise.py": sha256(Q080 / "noise.py")},
        neurons_sha256=sha256(HERE / "data" / "neurons.json"))
    for run in (a.only.split(",") if a.only else SCHEDULE):
        if (OUT / f"{run}.csv").exists():
            continue
        why = blocked(run)
        if why:
            log("stop: " + why, next_run=run)
            log("process end")
            sys.exit(3)
        run_one(run, a.n_proc)
    log("process end")


if __name__ == "__main__":
    main()

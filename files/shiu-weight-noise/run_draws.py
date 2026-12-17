"""Run the draws of the Q-080 protocol with the authors' unmodified model code.

python run_draws.py [--only C1,A1] [--n-proc 9]

Each draw: the 106 screen types at 50 Hz, 30 trials of 1 s (run_exp of Shiu et al.'s model.py), with the
connectivity file of the draw (arm C: the original; A, B: weights times the factors of noise.py).
Heavy files live outside the repository in $Q080_RUN (default ~/second-substrate-runs/q080): external/
(inputs, checked against the SHA-256 pinned in q032/inputs.py), con/ (perturbed connectivity, deleted
after the draw; reproducible from the seed), spikes/<draw>/ (all spikes). Per draw this script writes
results/draws/<draw>.csv: per type the MN9 spike counts per neuron and the per-trial counts.
A draw whose CSV exists is skipped; inside a draw, run_exp skips types whose output exists.
No new draw starts after STOP_UTC (planned draws) or ADDENDUM_STOP_UTC (arms F and H, PROTOCOL.md change 2).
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

import noise

HERE = Path(__file__).resolve().parent
Q032 = HERE / "q032" if (HERE / "q032").exists() else HERE.parent / "q-032-shiu-screen-baselines"
RUN = Path(os.environ.get("Q080_RUN", Path.home() / "second-substrate-runs" / "q080"))
EXTERNAL = RUN / "external"
DRAWS = HERE / "results" / "draws"
LOG = HERE / "runs" / "log.jsonl"
SCHEDULE = ["C1", "A1", "A2", "B1", "A3", "A4", "C2", "A5", "B2", "A6", "A7", "C3", "A8", "B3"]
ADDENDUM = ["F1", "H1", "F2", "H2", "F3", "H3", "F4", "H4"]
STOP_UTC = dt.datetime(2026, 12, 10, 6, 0, tzinfo=dt.timezone.utc)
ADDENDUM_STOP_UTC = dt.datetime(2026, 12, 11, 12, 0, tzinfo=dt.timezone.utc)
MN9 = (720575940645521262, 720575940660219265)  # the authors label them right and left (figures.ipynb, Suppl. Table 3)
FREQ_HZ = 50
N_RUN = 30
CON = "2023_03_23_connectivity_630_final.parquet"
COMP = "2023_03_23_completeness_630_final.csv"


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


def check_inputs():
    sys.path.insert(0, str(Q032))
    import inputs  # Q-032: sources and pinned SHA-256
    if not EXTERNAL.exists():
        inputs.EXTERNAL = EXTERNAL
        inputs.fetch([CON, COMP, "model.py", "utils.py"])
    out = {}
    for name in (CON, COMP, "model.py", "utils.py"):
        out[name] = sha256(EXTERNAL / name)
        if out[name] != inputs.FILES[name][1]:
            raise SystemExit(f"SHA-256 mismatch for {name}")
    return out


def types():
    with open(Q032 / "data" / "screen_types.csv", newline="") as f:
        return list(csv.DictReader(f))


def connectivity(draw, sig):
    """Path of the connectivity file of the draw (written if needed) and its log record."""
    arm, k = draw[0], int(draw[1:])
    if arm == "C":
        return EXTERNAL / CON, {"arm": arm, "k": k, "connectivity_sha256": sha256(EXTERNAL / CON)}
    path = RUN / "con" / f"{draw}.parquet"
    sig = noise.arm_sigma(arm)
    df, f = noise.perturb(pd.read_parquet(EXTERNAL / CON), arm, k, sig)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path)
    lf = np.log(f)
    return path, {"arm": arm, "k": k, "seed": noise.seed(arm, k), "sigma": sig,
                  "connectivity_sha256": sha256(path), "factor_mean": float(f.mean()),
                  "factor_sd_log": float(lf.std()), "factor_min": float(f.min()), "factor_max": float(f.max())}


def mn9_counts(path):
    """(spikes per MN9 neuron, per-trial counts summed over the two neurons) from one spike file."""
    df = pd.read_parquet(path, columns=["flywire_id", "trial"])
    per_neuron, per_trial = [], np.zeros(N_RUN, dtype=int)
    for m in MN9:
        sel = df[df["flywire_id"] == m]
        per_neuron.append(len(sel))
        for trial, n in sel.groupby("trial").size().items():
            per_trial[int(trial)] += n
    return per_neuron, per_trial


def run_draw(draw, sig, n_proc):
    sys.path.insert(0, str(EXTERNAL))
    from brian2 import Hz
    from model import default_params, run_exp  # Shiu et al., unmodified
    params = dict(default_params)
    params["r_poi"] = FREQ_HZ * Hz
    assert params["n_run"] == N_RUN
    con, rec = connectivity(draw, sig)
    log("draw start", draw=draw, n_proc=n_proc, **rec)
    spikes = RUN / "spikes" / draw
    spikes.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rows = []
    for r in types():
        out = spikes / f"{FREQ_HZ}_Hz_{r['pickle_name']}.parquet"
        if out.exists():
            try:
                pd.read_parquet(out, columns=["trial"])
            except Exception:  # noqa: BLE001  (a file cut off by an interrupted run)
                out.unlink()
        run_exp(exp_name=out.stem, neu_exc=[int(x) for x in r["root_ids"].split()], params=params,
                path_res=spikes, path_comp=EXTERNAL / COMP, path_con=con, n_proc=n_proc)
        (n1, n2), per_trial = mn9_counts(out)
        rows.append([r["type"], n1, n2, " ".join(map(str, per_trial))])
    DRAWS.mkdir(parents=True, exist_ok=True)
    tmp = DRAWS / f"{draw}.csv.part"
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["type"] + [f"spikes_mn9_{m}" for m in MN9] + ["spikes_per_trial"])
        w.writerows(rows)
    tmp.rename(DRAWS / f"{draw}.csv")
    if draw[0] != "C":
        con.unlink()
    log("draw done", draw=draw, seconds=round(time.time() - t0), csv_sha256=sha256(DRAWS / f"{draw}.csv"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--addendum", action="store_true", help="the eight draws of arms F and H (PROTOCOL.md change 2)")
    ap.add_argument("--n-proc", type=int, default=9)
    a = ap.parse_args()
    sig = noise.sigma()
    log("run start", sigma=sig, inputs_sha256=check_inputs(),
        scripts_sha256={n: sha256(HERE / n) for n in ("run_draws.py", "noise.py")})
    for draw in (a.only.split(",") if a.only else ADDENDUM if a.addendum else SCHEDULE):
        if (DRAWS / f"{draw}.csv").exists():
            continue
        if dt.datetime.now(dt.timezone.utc) > (ADDENDUM_STOP_UTC if draw[0] in "FH" else STOP_UTC):
            log("stop: no new draw after the stopping time", next_draw=draw)
            break
        run_draw(draw, sig, a.n_proc)
    log("run end")


if __name__ == "__main__":
    main()

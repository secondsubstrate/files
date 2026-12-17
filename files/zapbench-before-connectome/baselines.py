#!/usr/bin/env python3
"""Recompute ZAPBench's two naive baselines on the official test split (Q-031, PROTOCOL.md §3).

Inputs (fetch_data.py): data/traces.npy, data/stimulus_evoked_response.npy, data/combined.json.
Outputs:
  results/baselines.csv        MAE per baseline, context, condition and step ahead (ours)
  results/baseline_check.csv   ours against the authors' dataframe, per condition and step
  results/baseline_summary.json  largest differences and the reproduced / not reproduced verdicts

Baselines (window t = first context step, context C, targets = steps t+C … t+C+31):
  mean      per-neuron mean of the last W context steps, repeated for 32 steps.
            C = 4: W = 4.  C = 256: W = 4 for steps 1–10 and W = 128 for steps 11–32 (paper, App. A).
  stimulus  the released stimulus-evoked response at the target steps (benchmark: ReturnCovariates).
  last      (ours, not in the benchmark) the last context value repeated: the mean baseline with W = 1.

Because the test part of a condition starts at the same step for every context length (the context is
taken from before it), the target windows are the same for C = 4 and C = 256, and a baseline that
looks at W <= 4 steps gives the same numbers for both contexts.

Split bounds and window counts come from the installed `zapbench` package if it imports, otherwise
from zapbench_splits.py (a verbatim copy of the same functions); the summary records which.

Usage: python3 baselines.py            (about 2 minutes, 5 GB of RAM mapped from disk)
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RESULTS = HERE / "results"
TOLERANCE = 1e-4      # PROTOCOL.md §3, fixed before the run
EXACT = 1e-6
H = 32

try:  # the benchmark's own functions when the package is installed
    from zapbench import constants as zc
    from zapbench import data_utils as zd
    SPLIT_SOURCE = "zapbench package"
except Exception:  # noqa: BLE001 - any import problem falls back to the verbatim copy
    import zapbench_splits as zd
    zc = zd.constants
    SPLIT_SOURCE = "zapbench_splits.py (verbatim copy)"


def test_windows(condition: int, context: int) -> tuple[int, int]:
    """(first window start, number of windows) of a condition's test part, as the benchmark indexes it."""
    split = "test_holdout" if condition in zc.CONDITIONS_HOLDOUT else "test"
    lo, hi = zd.adjust_condition_bounds_for_split(split, *zd.get_condition_bounds(condition),
                                                  num_timesteps_context=context)
    return lo, zd.get_num_windows(lo, hi, context)


def mean_baseline_mae(traces: np.ndarray, start: int, n_windows: int, context: int, w: int) -> np.ndarray:
    """MAE per step ahead (length 32) of 'mean of the last w context steps', averaged over windows and neurons."""
    total = np.zeros(H, dtype=np.float64)
    for k in range(n_windows):
        t = start + k
        ctx_end = t + context
        pred = traces[ctx_end - w:ctx_end].mean(axis=0, dtype=np.float64)
        target = traces[ctx_end:ctx_end + H]
        total += np.abs(target - pred[None, :]).mean(axis=1, dtype=np.float64)
    return total / n_windows


def lookup_baseline_mae(traces: np.ndarray, lookup: np.ndarray, start: int, n_windows: int, context: int) -> np.ndarray:
    """MAE per step ahead of 'return lookup at the target steps' (the stimulus baseline)."""
    first, last = start + context, start + n_windows - 1 + context + H   # target steps touched: [first, last)
    per_step = np.abs(traces[first:last] - lookup[first:last]).mean(axis=1, dtype=np.float64)
    return np.array([per_step[h:h + n_windows].mean() for h in range(H)])


def compute(traces: np.ndarray, stim: np.ndarray) -> list[dict]:
    rows = []
    for cond, name in enumerate(zc.CONDITION_NAMES):
        per_context = {}
        for context in (4, 256):
            start, n = test_windows(cond, context)
            per_context[context] = (start, n)
        (s4, n4), (s256, n256) = per_context[4], per_context[256]
        assert n4 == n256 and s4 + 4 == s256 + 256, "target windows must not depend on the context"
        m1 = mean_baseline_mae(traces, s4, n4, 4, 1)
        m4 = mean_baseline_mae(traces, s4, n4, 4, 4)
        m128 = mean_baseline_mae(traces, s256, n256, 256, 128)
        stimulus = lookup_baseline_mae(traces, stim, s4, n4, 4)
        mean256 = np.concatenate([m4[:10], m128[10:]])
        table = {
            ("mean", 4): m4, ("mean", 256): mean256,
            ("stimulus", 4): stimulus, ("stimulus", 256): stimulus,
            ("last", 4): m1, ("last", 256): m1,
            ("mean_w128", 256): m128,
        }
        for (baseline, context), mae in table.items():
            for h in range(H):
                rows.append({"baseline": baseline, "context": context, "condition": name,
                             "held_out": int(cond in zc.CONDITIONS_HOLDOUT), "steps_ahead": h + 1,
                             "mae": float(mae[h]), "n_windows": n4})
        print(f"{name}: {n4} windows", flush=True)
    return rows


def grand_average(rows: list[dict]) -> list[dict]:
    """Unweighted mean over the eight non-held-out conditions, per baseline, context and step."""
    acc: dict[tuple, list[float]] = {}
    for r in rows:
        if not r["held_out"]:
            acc.setdefault((r["baseline"], r["context"], r["steps_ahead"]), []).append(r["mae"])
    out = []
    for (baseline, context, h), v in sorted(acc.items()):
        assert len(v) == len(zc.CONDITIONS_TRAIN)
        out.append({"baseline": baseline, "context": context, "condition": "grand average (8)",
                    "held_out": 0, "steps_ahead": h, "mae": float(np.mean(v)), "n_windows": ""})
    return out


def load_reference(path: Path) -> dict[tuple, float]:
    """Authors' MAE for the two naive baselines: (method, context, condition, step) -> MAE."""
    records = json.loads(json.loads(path.read_text()))
    cols = {k: list(v.values()) if isinstance(v, dict) else v for k, v in records.items()}
    n = len(cols["method"])
    ref: dict[tuple, float] = {}
    for i in range(n):
        if cols["method"][i] in ("mean", "stimulus"):
            key = (cols["method"][i], int(cols["context"][i]), cols["condition"][i], int(cols["steps_ahead"][i]))
            assert key not in ref, f"duplicate reference row {key}"
            ref[key] = float(cols["MAE"][i])
    return ref


def check(rows: list[dict], ref: dict[tuple, float]) -> tuple[list[dict], dict]:
    out, summary = [], {}
    for r in rows:
        key = (r["baseline"], r["context"], r["condition"], r["steps_ahead"])
        if key not in ref:
            continue
        diff = r["mae"] - ref[key]
        out.append({**{k: r[k] for k in ("baseline", "context", "condition", "held_out", "steps_ahead")},
                    "mae_ours": r["mae"], "mae_authors": ref[key], "diff": diff})
    for baseline in ("mean", "stimulus"):
        for context in (4, 256):
            sel = [o for o in out if o["baseline"] == baseline and o["context"] == context]
            test = [abs(o["diff"]) for o in sel if not o["held_out"]]
            held = [abs(o["diff"]) for o in sel if o["held_out"]]
            summary[f"{baseline}_C{context}"] = {
                "n_compared_test": len(test), "max_abs_diff_test": max(test),
                "n_compared_held_out": len(held), "max_abs_diff_held_out": max(held),
                "reproduced": bool(max(test) <= TOLERANCE), "exact_1e-6": bool(max(test) <= EXACT),
            }
    return out, summary


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.8f}" if isinstance(v, float) else v) for k, v in r.items()})


def main() -> int:
    traces = np.load(DATA / "traces.npy", mmap_mode="r")
    stim = np.load(DATA / "stimulus_evoked_response.npy", mmap_mode="r")
    assert traces.shape == stim.shape == (7879, 71721)
    rows = compute(traces, stim)
    rows += grand_average(rows)
    checked, summary = check(rows, load_reference(DATA / "combined.json"))
    RESULTS.mkdir(exist_ok=True)
    write_csv(RESULTS / "baselines.csv", rows)
    write_csv(RESULTS / "baseline_check.csv", checked)
    summary_all = {"tolerance": TOLERANCE, "split_functions": SPLIT_SOURCE,
                   "nan_in_traces": int(np.isnan(traces).sum()), "nan_in_stimulus": int(np.isnan(stim).sum()),
                   "baselines": summary}
    (RESULTS / "baseline_summary.json").write_text(json.dumps(summary_all, indent=1) + "\n")
    print(json.dumps(summary_all, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

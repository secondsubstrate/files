#!/usr/bin/env python3
"""Tables of Q-031 from the recomputed baselines and the authors' result dataframe (PROTOCOL.md §4).

Inputs:  results/baselines.csv (baselines.py), data/combined.json (fetch_data.py), results/census.csv.
Outputs: results/benchmark_models.csv   seed-averaged MAE of the benchmark paper's models, per condition and step
         results/main_table.csv         best model of the benchmark paper against the naive baselines (grand average)
         results/by_condition.csv       the same per stimulus condition, at 1 and 32 steps ahead
         results/conventions.csv        (added after the census, see PROTOCOL.md A1) the same quantities
                                        recomputed under the averaging each third-party work describes
         results/summary.json           every number the page and the registry entry quote

Averaging conventions used below. Per-condition, per-step MAE is the unit everything is built from.
  K1  the benchmark's: unweighted mean over the eight test conditions, one step ahead `h`.
  K2  K1 averaged over steps 1..H.
  K3  windows pooled over the eight test conditions (a condition weighs by its number of test windows),
      averaged over steps 1..H. This is the formula in SimpleTES, Appendix L.
  K1p K1 with windows pooled over the eight test conditions instead of the unweighted mean.
  K4  windows pooled over all nine conditions, the held-out one included, averaged over steps 1..32.
      This is what the all-step average of The Station's released test script computes.
Pooling is exact: a condition's MAE is already a mean over its windows, so the pooled value is the
window-weighted mean of the per-condition values.

Usage: python3 analysis.py
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
STEPS = (1, 4, 8, 16, 32)
HELD_OUT = "taxis"
NAIVE = ("mean", "stimulus")
PAPER_MODELS = ("linear", "tide", "time-mix", "tsmixer", "unet")

# Numbers quoted from third-party works (results/census.csv gives the sentence and the place).
# (work, label of the quantity, convention, H, reported value)
REPORTED = [
    ("The Station", "Station model, average over 32 steps", "K4", 32, 0.02637),
    ("The Station", "ERA (LLM-TS) rerun by the Station authors, average over 32 steps", "K4", 32, 0.02662),
    ("SimpleTES", "SimpleTES, H = 1", "K3", 1, 0.0165),
    ("SimpleTES", "SimpleTES, H = 4", "K3", 4, 0.0211),
    ("SimpleTES", "SimpleTES, H = 8", "K3", 8, 0.0230),
    ("SimpleTES", "SimpleTES, H = 16", "K3", 16, 0.0251),
    ("SimpleTES", "SimpleTES, H = 32", "K3", 32, 0.0259),
]
# What SimpleTES prints next to its own numbers for the U-Net and ERA (same table and text).
SIMPLETES_QUOTED = {"unet_H32": 0.0292, "era": {1: 0.0174, 4: 0.0221, 8: 0.0244, 16: 0.0267, 32: 0.0283}}


def load_baselines() -> tuple[dict, dict]:
    """(baseline, context, condition) -> [mae at steps 1..32]; condition -> number of test windows."""
    series: dict[tuple, list[float]] = defaultdict(lambda: [0.0] * 32)
    windows: dict[str, int] = {}
    for r in csv.DictReader((RESULTS / "baselines.csv").open()):
        if r["condition"].startswith("grand average"):
            continue
        series[(r["baseline"], int(r["context"]), r["condition"])][int(r["steps_ahead"]) - 1] = float(r["mae"])
        windows[r["condition"]] = int(r["n_windows"])
    return dict(series), windows


def load_paper_models(path: Path) -> tuple[dict, dict, list[dict]]:
    """Seed-averaged series of the benchmark paper's models, the number of seeds, and the raw run records."""
    rec = json.loads(json.loads(path.read_text()))
    cols = {k: list(v.values()) if isinstance(v, dict) else v for k, v in rec.items()}
    runs = [{k: cols[k][i] for k in cols} for i in range(len(cols["method"]))]
    acc: dict[tuple, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    seeds: dict[tuple, set] = defaultdict(set)
    for r in runs:
        if r["method"] in PAPER_MODELS:
            key = (r["method"], int(r["context"]), r["condition"])
            acc[key][int(r["steps_ahead"])].append(float(r["MAE"]))
            seeds[key].add(r["xid"])
    series = {k: [sum(v[h]) / len(v[h]) for h in range(1, 33)] for k, v in acc.items()}
    return series, {k: len(v) for k, v in seeds.items()}, runs


def conditions(windows: dict[str, int], with_held_out: bool) -> list[str]:
    return [c for c in windows if with_held_out or c != HELD_OUT]


def aggregate(series: dict, windows: dict[str, int], method: str, context: int, convention: str, h: int) -> float:
    """One number for a method under a convention; `h` is the step (K1) or the last averaged step (K2-K4)."""
    conds = conditions(windows, with_held_out=(convention == "K4"))
    per_cond = {}
    for c in conds:
        s = series[(method, context, c)]
        per_cond[c] = s[h - 1] if convention in ("K1", "K1p") else sum(s[:h]) / h
    if convention in ("K1", "K2"):
        return sum(per_cond.values()) / len(per_cond)
    total = sum(windows[c] for c in conds)
    return sum(per_cond[c] * windows[c] for c in conds) / total


def pct_below(model: float, reference: float) -> float:
    return 100.0 * (1.0 - model / reference)


def best(series: dict, windows: dict, context: int, convention: str, h: int, methods=PAPER_MODELS) -> tuple[str, float]:
    return min(((m, aggregate(series, windows, m, context, convention, h)) for m in methods), key=lambda x: x[1])


def main_table(series: dict, windows: dict) -> list[dict]:
    rows = []
    for context in (4, 256):
        for label, convention, h in [(str(s), "K1", s) for s in STEPS] + [("mean of steps 1-32", "K2", 32)]:
            mean = aggregate(series, windows, "mean", context, convention, h)
            stim = aggregate(series, windows, "stimulus", context, convention, h)
            last = aggregate(series, windows, "last", context, convention, h)
            name, mae = best(series, windows, context, convention, h)
            better = min(mean, stim)
            rows.append({
                "context": context, "steps_ahead": label, "mean_baseline": mean, "stimulus_baseline": stim,
                "last_value_ours": last, "better_naive": "mean" if mean <= stim else "stimulus",
                "best_published_comparable": name, "best_mae": mae,
                "pct_below_better_naive": pct_below(mae, better), "pct_below_mean": pct_below(mae, mean),
                "pct_below_stimulus": pct_below(mae, stim),
                "third_party_comparable_results": 0,
            })
    return rows


def by_condition(series: dict, windows: dict) -> list[dict]:
    rows = []
    for context in (4, 256):
        for cond in windows:
            for h in (1, 32):
                mean = series[("mean", context, cond)][h - 1]
                stim = series[("stimulus", context, cond)][h - 1]
                name, mae = min(((m, series[(m, context, cond)][h - 1]) for m in PAPER_MODELS), key=lambda x: x[1])
                rows.append({
                    "context": context, "condition": cond, "held_out": int(cond == HELD_OUT), "steps_ahead": h,
                    "n_windows": windows[cond], "mean_baseline": mean, "stimulus_baseline": stim,
                    "better_naive": "mean" if mean <= stim else "stimulus", "best_published_comparable": name,
                    "best_mae": mae, "pct_below_better_naive": pct_below(mae, min(mean, stim)),
                })
    return rows


def recount_53_of_120(runs: list[dict]) -> dict:
    """Runs (model x seed x test condition) at C = 4, step 32, that beat the stimulus baseline."""
    out = {}
    for context in (4, 256):
        stim_c = {r["condition"]: float(r["MAE"]) for r in runs
                  if r["method"] == "stimulus" and int(r["context"]) == context and int(r["steps_ahead"]) == 32}
        sel = [r for r in runs if r["method"] in PAPER_MODELS and int(r["context"]) == context
               and int(r["steps_ahead"]) == 32 and r["condition"] != HELD_OUT]
        wins = [r for r in sel if float(r["MAE"]) < stim_c[r["condition"]]]
        per_cond = defaultdict(lambda: [0, 0])
        for r in sel:
            per_cond[r["condition"]][1] += 1
            per_cond[r["condition"]][0] += float(r["MAE"]) < stim_c[r["condition"]]
        out[f"C{context}"] = {"runs": len(sel), "beat_stimulus": len(wins),
                              "by_condition": {c: f"{w}/{n}" for c, (w, n) in sorted(per_cond.items())}}
    return out


def conventions_table(series: dict, windows: dict) -> list[dict]:
    rows = []
    for work, label, convention, h, value in REPORTED:
        mean = aggregate(series, windows, "mean", 4, convention, h)
        stim = aggregate(series, windows, "stimulus", 4, convention, h)
        last = aggregate(series, windows, "last", 4, convention, h)
        unet = aggregate(series, windows, "unet", 4, convention, h)
        name, mae = best(series, windows, 4, convention, h, methods=("linear", "tide", "time-mix", "tsmixer"))
        rows.append({
            "work": work, "quantity": label, "convention": convention, "H": h, "reported": value,
            "mean_baseline": mean, "stimulus_baseline": stim, "last_value_ours": last,
            "unet_benchmark_paper": unet, "best_trace_model_benchmark_paper": name, "best_trace_mae": mae,
            "reported_pct_below_better_naive": pct_below(value, min(mean, stim)),
            "reported_pct_below_unet": pct_below(value, unet),
        })
    return rows


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()})


def census_counts() -> dict:
    rows = [r for r in csv.DictReader((RESULTS / "census.csv").open()) if r["comparable"] != "reference"]
    by_code: dict[str, int] = defaultdict(int)
    for r in rows:
        by_code[r["comparable"]] += 1
    reasons: dict[str, int] = defaultdict(int)
    for r in rows:
        if r["comparable"] == "no":
            reasons[r["why_not"].split(":")[0]] += 1
    return {"third_party_works": len(rows),
            "third_party_no_shared_author": sum(r["authors_overlap"] == "no" for r in rows),
            "by_code": dict(by_code), "first_failed_condition": dict(reasons)}


def main() -> int:
    base, windows = load_baselines()
    models, n_seeds, runs = load_paper_models(HERE / "data" / "combined.json")
    assert set(n_seeds.values()) == {3}, "expected three seeds per model, context and condition"
    series = {**base, **models}

    model_rows = []
    for (method, context, cond), s in sorted(models.items()):
        for h, v in enumerate(s, 1):
            model_rows.append({"method": method, "context": context, "condition": cond,
                               "held_out": int(cond == HELD_OUT), "steps_ahead": h, "mae_seed_mean": v, "n_seeds": 3})
    for method in PAPER_MODELS:
        for context in (4, 256):
            for h in range(1, 33):
                model_rows.append({"method": method, "context": context, "condition": "grand average (8)",
                                   "held_out": 0, "steps_ahead": h,
                                   "mae_seed_mean": aggregate(series, windows, method, context, "K1", h), "n_seeds": 3})
    write_csv(RESULTS / "benchmark_models.csv", model_rows)

    table = main_table(series, windows)
    cond_rows = by_condition(series, windows)
    conv = conventions_table(series, windows)
    write_csv(RESULTS / "main_table.csv", table)
    write_csv(RESULTS / "by_condition.csv", cond_rows)
    write_csv(RESULTS / "conventions.csv", conv)

    def cell(context: int, label: str) -> dict:
        return next(r for r in table if r["context"] == context and r["steps_ahead"] == label)

    unet = {
        "step32_K1": aggregate(series, windows, "unet", 4, "K1", 32),
        "mean_1_32_K2": aggregate(series, windows, "unet", 4, "K2", 32),
        "mean_1_32_K3": aggregate(series, windows, "unet", 4, "K3", 32),
        "mean_1_32_K4": aggregate(series, windows, "unet", 4, "K4", 32),
        "step1_K1": aggregate(series, windows, "unet", 4, "K1", 1),
        "step1_K3": aggregate(series, windows, "unet", 4, "K3", 1),
    }
    simpletes_vs_unet = {
        str(h): {"simpletes": v, "unet_mean_steps_1_H_pooled": aggregate(series, windows, "unet", 4, "K3", h),
                 "unet_at_step_H": aggregate(series, windows, "unet", 4, "K1", h),
                 "unet_at_step_H_pooled": aggregate(series, windows, "unet", 4, "K1p", h),
                 "pct_below_unet_if_mean_of_steps_1_H": pct_below(v, aggregate(series, windows, "unet", 4, "K3", h)),
                 "pct_below_unet_if_at_step_H": pct_below(v, aggregate(series, windows, "unet", 4, "K1p", h)),
                 "era_as_quoted_by_simpletes": SIMPLETES_QUOTED["era"][h]}
        for (work, _label, _conv, h, v) in REPORTED if work == "SimpleTES"
    }
    cond_wins = {f"C{c}_h{h}": sum(r["pct_below_better_naive"] > 0 for r in cond_rows
                                   if r["context"] == c and r["steps_ahead"] == h and not r["held_out"])
                 for c in (4, 256) for h in (1, 32)}
    summary = {
        "main": {f"C{c}_h{h}": {k: cell(c, str(h))[k] for k in
                                ("mean_baseline", "stimulus_baseline", "last_value_ours", "better_naive",
                                 "best_published_comparable", "best_mae", "pct_below_better_naive",
                                 "pct_below_mean", "pct_below_stimulus")}
                 for c in (4, 256) for h in STEPS},
        "main_all_steps": {f"C{c}": {k: cell(c, "mean of steps 1-32")[k] for k in
                                     ("mean_baseline", "stimulus_baseline", "best_published_comparable", "best_mae",
                                      "pct_below_better_naive")} for c in (4, 256)},
        "conditions_where_best_model_beats_better_naive_of_8": cond_wins,
        "recount_53_of_120": recount_53_of_120(runs),
        "census": census_counts(),
        "unet_C4": unet,
        "simpletes_vs_unet": simpletes_vs_unet,
        "simpletes_quoted_unet_H32": SIMPLETES_QUOTED["unet_H32"],
        "test_windows": windows,
    }
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

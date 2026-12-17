"""Analysis of Q-089 (PROTOCOL.md, sections 4-7): rates, Shilo's rule, bootstrap, six-trial subsamples, wording.

python analyze.py      # reads results/runs/*.csv, writes results/by_run.csv, summary.json, summary.txt
"""

import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE / "results" / "runs"
RES = HERE / "results"
SCHEDULE = ["R0", "C1", "C2", "C3", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "B1", "B2", "B3",
            "F1", "H1", "F2", "H2", "F3", "H3", "F4", "H4"]
SCHEDULE = SCHEDULE + [f"A{k}" for k in range(9, 17)]  # Q-092 (PROTOCOL.md, change 3); earlier seeds unchanged
ARMS = {"A": "one factor per connection, sigma 0.7132 (Holler et al. 2021, Q-078)",
        "B": "one factor per synapse, sigma 0.7132",
        "F": "one factor per connection, sigma 1.1231 (fly, FlyWire counts, Q-082)",
        "H": "one factor per connection, sigma 0.8921 (fly, hemibrain counts, Q-082)"}
PRIMARY, SECONDARY = "mn9_720575940660219265", "mn9_720575940645521262"
N_RUN, N_BOOT, N_SUB = 30, 10_000, 6
SEED = 20261210
SUPP = {"P2": "bitter", "P3": "Ir94e"}
GATE_SUGAR = (0.8 * 67, 1.2 * 67)


def load(run):
    """{experiment: (primary per-trial counts, secondary per-trial counts)}."""
    with open(RUNS / f"{run}.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for e in ("P1", "P2", "P3"):
        sel = sorted((r for r in rows if r["experiment"] == e), key=lambda r: int(r["trial"]))
        assert len(sel) == N_RUN, (run, e)
        out[e] = (np.array([int(r[PRIMARY]) for r in sel]), np.array([int(r[SECONDARY]) for r in sel]))
    return out


def verdict(s, x, s0):
    """Shilo's rule (PROTOCOL.md section 5) for one suppression: 'kept', or 'lost: ...' with the reasons."""
    why = []
    if not s >= 0.5 * s0:
        why.append("sugar response below half")
    if not (s > 0 and x / s <= 0.5):
        why.append("ratio > 0.5")
    return "kept" if not why else "lost: " + " and ".join(why)


def kept_vec(s, x, s0):
    """Vectorised rule: arrays of sugar and combined rates -> boolean kept."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return (s >= 0.5 * s0) & (s > 0) & (x <= 0.5 * s)


def gate(r0):
    s, b, i = (r0[e][0].mean() for e in ("P1", "P2", "P3"))
    return bool(GATE_SUGAR[0] <= s <= GATE_SUGAR[1] and b / s <= 0.5 and i / s <= 0.5)


def resample(counts, s0, rng):
    """Bootstrap (30 of 30 with replacement) and six-trial subsamples (6 of 30 without replacement), independently
    per experiment, in this order for P2 then P3. Returns per suppression: (interval, share lost boot, share lost 6)."""
    s = counts["P1"][0]
    out = {}
    boot_s = s[rng.integers(0, N_RUN, (N_BOOT, N_RUN))].mean(axis=1)
    for e in SUPP:
        x = counts[e][0]
        boot_x = x[rng.integers(0, N_RUN, (N_BOOT, N_RUN))].mean(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = boot_x / boot_s
        lo, hi = np.percentile(ratio, [2.5, 97.5])
        out[e] = [float(lo), float(hi), float(1 - kept_vec(boot_s, boot_x, s0).mean())]
    sub_s = np.array([s[rng.permutation(N_RUN)[:N_SUB]].mean() for _ in range(N_BOOT)])
    for e in SUPP:
        x = counts[e][0]
        sub_x = np.array([x[rng.permutation(N_RUN)[:N_SUB]].mean() for _ in range(N_BOOT)])
        out[e].append(float(1 - kept_vec(sub_s, sub_x, s0).mean()))
    return out


def word(supp, arm, table):
    """Wording rule of PROTOCOL.md section 7 for one suppression and one noise arm."""
    nn = [r for r in table if r["run"][0] in "RC"]
    runs = [r for r in table if r["run"][0] == arm]
    r0 = next(r for r in table if r["run"] == "R0")
    n, k = len(runs), sum(r[f"{supp}_verdict"] == "kept" for r in runs)
    nn_all_kept = all(r[f"{supp}_verdict"] == "kept" for r in nn)
    r0_lo, r0_hi = r0[f"{supp}_boot_lo"], r0[f"{supp}_boot_hi"]
    if not nn_all_kept or r0_lo <= 0.5 <= r0_hi:
        return 1, f"The trial noise of the model can explain Shilo's loss (kept in {k} of {n} runs of arm {arm})."
    if n - k > n / 2:
        return 2, f"The suppression does not survive weight noise of this size (lost in {n - k} of {n} runs of arm {arm})."
    if k == n:
        return 3, f"The suppression survives in all {n} runs of arm {arm}."
    if n == 16 and k >= 9:  # rule 3a, 16 runs only (PROTOCOL.md, change 3)
        return "3a", f"The suppression survives in most runs at this noise size (kept in {k} of {n} runs of arm {arm})."
    return 4, f"Not distinguishable with this number of runs (kept in {k} of {n} runs of arm {arm})."


def main():
    rng_base = SEED
    done = [r for r in SCHEDULE if (RUNS / f"{r}.csv").exists()]
    assert done and done[0] == "R0", "R0 is needed first"
    data = {r: load(r) for r in done}
    s0 = data["R0"]["P1"][0].mean()
    s0_both = (data["R0"]["P1"][0].mean() + data["R0"]["P1"][1].mean()) / 2  # secondary readout, no verdict sentences
    table = []
    for run in done:
        c = data[run]
        rate = {e: c[e][0].mean() for e in c}
        rate2 = {e: (c[e][0].mean() + c[e][1].mean()) / 2 for e in c}
        row = {"run": run, "arm": run[0], "sugar_hz": rate["P1"], "bitter_hz": rate["P2"], "ir94e_hz": rate["P3"],
               "sugar_rel_R0": rate["P1"] / s0, "sugar_kept": bool(rate["P1"] >= 0.5 * s0)}
        rs = resample(c, s0, np.random.default_rng(rng_base + SCHEDULE.index(run)))
        for e, name in SUPP.items():
            row[f"{e}_ratio"] = rate[e] / rate["P1"] if rate["P1"] else float("nan")
            row[f"{e}_verdict"] = verdict(rate["P1"], rate[e], s0)
            row[f"{e}_boot_lo"], row[f"{e}_boot_hi"], row[f"{e}_boot_share_lost"], row[f"{e}_six_trial_share_lost"] = rs[e]
        s2 = rate2["P1"]
        row["both_mn9_sugar_hz"] = s2
        row["both_mn9_sugar_kept"] = bool(s2 >= 0.5 * s0_both)
        for e in SUPP:
            row[f"both_mn9_{e}_ratio"] = rate2[e] / s2 if s2 else float("nan")
            row[f"both_mn9_{e}_verdict"] = verdict(s2, rate2[e], s0_both)
        table.append(row)
    RES.mkdir(exist_ok=True)
    with open(RES / "by_run.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader()
        for row in table:
            w.writerow({k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in row.items()})
    summary = {"runs_done": done, "reference_sugar_hz": s0, "gate_passed": gate(data["R0"]), "arms": {}, "sentences": []}
    lines = [f"Q-089 summary. Runs done: {len(done)} of {len(SCHEDULE)} ({', '.join(done)}).",
             f"Gate (R0 sugar within 53.6-80.4 Hz, both ratios <= 0.5): {'passed' if summary['gate_passed'] else 'FAILED'}; "
             f"R0 sugar {s0:.2f} Hz, bitter/sugar {table[0]['P2_ratio']:.3f} "
             f"(bootstrap {table[0]['P2_boot_lo']:.3f}-{table[0]['P2_boot_hi']:.3f}), Ir94e/sugar {table[0]['P3_ratio']:.3f} "
             f"(bootstrap {table[0]['P3_boot_lo']:.3f}-{table[0]['P3_boot_hi']:.3f})."]
    nn = [r for r in table if r["arm"] in "RC"]
    lines.append("No-noise runs (R0, C1-C3): " + "; ".join(
        f"{r['run']} sugar {r['sugar_hz']:.1f} Hz, P2 {r['P2_ratio']:.3f} {r['P2_verdict']}, P3 {r['P3_ratio']:.3f} {r['P3_verdict']}"
        for r in nn) + ".")
    for arm, desc in ARMS.items():
        runs = [r for r in table if r["arm"] == arm]
        if not runs:
            continue
        a = {"description": desc, "runs": len(runs), "sugar_kept": sum(r["sugar_kept"] for r in runs),
             "sugar_rel_R0_range": [min(r["sugar_rel_R0"] for r in runs), max(r["sugar_rel_R0"] for r in runs)]}
        lines.append(f"Arm {arm} ({desc}), {len(runs)} runs: sugar kept in {a['sugar_kept']} "
                     f"(sugar / R0 {a['sugar_rel_R0_range'][0]:.2f}-{a['sugar_rel_R0_range'][1]:.2f}).")
        for e, name in SUPP.items():
            code, sent = word(e, arm, table)
            ratios = [r[f"{e}_ratio"] for r in runs]
            a[e] = {"kept": sum(r[f"{e}_verdict"] == "kept" for r in runs), "ratio_range": [min(ratios), max(ratios)],
                    "median_ratio": float(np.median(ratios)), "rule": code, "sentence": sent}
            lines.append(f"  {e} ({name} suppression): kept in {a[e]['kept']} of {len(runs)}; ratio "
                         f"{min(ratios):.3f}-{max(ratios):.3f} (median {a[e]['median_ratio']:.3f}). Rule {code}: {sent}")
            summary["sentences"].append({"arm": arm, "prediction": e, "rule": code, "sentence": sent})
        if arm == "A" and len(runs) > 8:  # Q-092: the two halves, description only (PROTOCOL.md, change 3)
            halves = {"A1-A8": [r for r in runs if int(r["run"][1:]) <= 8], "A9-A16": [r for r in runs if int(r["run"][1:]) > 8]}
            a["halves"] = {h: {"runs": len(rr), "sugar_kept": sum(r["sugar_kept"] for r in rr),
                               **{f"{e}_kept": sum(r[f"{e}_verdict"] == "kept" for r in rr) for e in SUPP}}
                           for h, rr in halves.items()}
            lines.append("  Halves (description only): " + "; ".join(
                f"{h}: sugar kept in {d['sugar_kept']}, P2 kept in {d['P2_kept']}, P3 kept in {d['P3_kept']} of {d['runs']}"
                for h, d in a["halves"].items()) + ".")
        a["secondary_both_mn9"] = {"sugar_kept": sum(r["both_mn9_sugar_kept"] for r in runs),
                                   **{f"{e}_kept": sum(r[f"both_mn9_{e}_verdict"] == "kept" for r in runs) for e in SUPP}}
        sec = a["secondary_both_mn9"]
        lines.append(f"  Secondary readout (mean of both MN9 neurons, same rule, counts only): sugar kept in {sec['sugar_kept']}, "
                     f"P2 kept in {sec['P2_kept']}, P3 kept in {sec['P3_kept']} of {len(runs)}.")
        summary["arms"][arm] = a
    (RES / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (RES / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

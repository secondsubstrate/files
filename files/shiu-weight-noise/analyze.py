"""Flip counts of the Q-080 protocol from results/draws/*.csv.

python analyze.py   ->  results/by_draw.csv, results/by_type.csv, results/summary.json, results/summary.txt
"""

import csv
import io
import json
import statistics
import zipfile
from pathlib import Path

import noise

HERE = Path(__file__).resolve().parent
Q032 = HERE / "q032" if (HERE / "q032").exists() else HERE.parent / "q-032-shiu-screen-baselines"
DRAWS = HERE / "results" / "draws"
N_RUN = 30
PRIMARY = 2
THRESHOLDS = (2, 1, 60)
CONSTANT_NO = 92
STABLE_SHARE = 0.75
ARMS = "ABCFH"  # F, H: addendum F (PROTOCOL.md change 2), arm A with the fly sigma of Q-082


def predicted(spikes, threshold=PRIMARY):
    return spikes >= threshold


def draw_summary(draw, ref, labels, threshold=PRIMARY):
    """Flips of one draw against the reference; draw, ref: {type: MN9 spikes}; labels: {type: 0 or 1}."""
    lost = [t for t in ref if predicted(ref[t], threshold) and not predicted(draw[t], threshold)]
    gained = [t for t in ref if not predicted(ref[t], threshold) and predicted(draw[t], threshold)]
    return {"flips": len(lost) + len(gained), "lost": len(lost), "gained": len(gained),
            "predicted": sum(predicted(draw[t], threshold) for t in ref),
            "correct": sum(predicted(draw[t], threshold) == bool(labels[t]) for t in ref),
            "flipped_types": [t for t in ref if t in lost or t in gained]}


def stable_flips(flips):
    """Types flipped in at least 75% of the A draws and in no C draw; flips: {draw: set of types}."""
    a = [d for d in flips if d[0] == "A"]
    in_c = set().union(*[flips[d] for d in flips if d[0] == "C"])
    types = sorted(set().union(*[flips[d] for d in a]) - in_c) if a else []
    return [t for t in types if sum(t in flips[d] for d in a) >= STABLE_SHARE * len(a)]


def reading(arm, arm_flips, c_flips, arm_correct):
    """The sentences fixed in PROTOCOL.md, 'Reading rule'."""
    med, c_max = statistics.median(arm_flips), max(c_flips)
    if med <= c_max:
        first = (f"Arm {arm}: weight noise of this size changes no more predictions than a rerun with new random "
                 f"input does (median {med:g} flips; a rerun: at most {c_max}).")
    else:
        first = (f"Arm {arm}: weight noise of this size changes about {med:g} of the 106 predictions; a rerun with "
                 f"new random input changes at most {c_max}.")
    k = sum(c <= CONSTANT_NO for c in arm_correct)
    second = ("The model stays ahead of the constant answer in every draw." if k == 0 else
              f"It falls to the constant answer in {k} of the {len(arm_correct)} draws.")
    return first + " " + second


def incomplete(draws):
    return sum(d[0] == "A" for d in draws) < 4 or sum(d[0] == "C" for d in draws) < 2


def spearman(x, y):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for m in range(i, j + 1):
                r[order[m]] = (i + j) / 2 + 1
            i = j + 1
        return r
    return statistics.correlation(ranks(x), ranks(y))


def load():
    with open(Q032 / "data" / "screen_types.csv", newline="") as f:
        table = list(csv.DictReader(f))
    labels = {r["type"]: int(r["label"]) for r in table}
    with open(Q032 / "results" / "positive_control_rates.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    # reference spikes: rate (spikes per 1 s trial, mean of 30 trials) per MN9 neuron times 30, both neurons
    ref = {r["type"]: round((float(r["ours_mn9_720575940645521262_hz"]) +
                             float(r["ours_mn9_720575940660219265_hz"])) * N_RUN) for r in rows}
    draws = {}
    for p in sorted(DRAWS.glob("*.csv"), key=lambda p: (ARMS.index(p.stem[0]), int(p.stem[1:]))):
        with open(p, newline="") as f:
            d = {r["type"]: int(r["spikes_mn9_720575940645521262"]) + int(r["spikes_mn9_720575940660219265"]) for r in csv.DictReader(f)}
        if set(d) != set(ref):
            raise SystemExit(f"{p.name}: not all 106 types")
        draws[p.stem] = d
    return [r["type"] for r in table], labels, ref, draws


RYAN = HERE / "data" / "ryan_f_noise.csv"
RYAN_ZIP = "fly-real-conditions-v0.2.1.zip"


def extract_ryan():
    """Write data/ryan_f_noise.csv from Ryan's archive (CC BY 4.0), checked against the SHA-256 pinned in Q-032."""
    import hashlib
    import os
    import sys
    sys.path.insert(0, str(Q032))
    import inputs
    run = Path(os.environ.get("Q080_RUN", Path.home() / "second-substrate-runs" / "q080"))
    z = run / "external" / RYAN_ZIP
    if hashlib.sha256(z.read_bytes()).hexdigest() != inputs.FILES[RYAN_ZIP][1]:
        raise SystemExit("archive does not match the pinned SHA-256")
    text = zipfile.ZipFile(z).read("fly-real-conditions-v0.2.1/results/audit_noise.csv").decode()
    rows = [r for r in csv.DictReader(io.StringIO(text)) if r["set"] == "activation_screen"]
    RYAN.parent.mkdir(exist_ok=True)
    with open(RYAN, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["target", "observed", "real", "real_value", "n_noise", "f_noise"])
        w.writerows([r["target"], r["observed"], r["real"], r["real_value"], r["n_noise"], r["f_noise"]] for r in rows)
    print(len(rows), "rows ->", RYAN)


def ryan_f_noise():
    """Ryan's share of noise wirings (exp(0.3 z) jitter and one reseeded run) that change the direction, per type."""
    if not RYAN.exists():
        return {}
    with open(RYAN, newline="") as f:
        return {r["target"]: r["f_noise"] for r in csv.DictReader(f)}


def describe(types, ref, draws, flipped, ryan):
    """Description only (PROTOCOL.md, 'What is reported', item 4; the twofold summary was chosen after the draws)."""
    pos = [t for t in types if predicted(ref[t])]
    by_arm = {}
    for arm in ARMS:
        ds = [d for d in draws if d[0] == arm]
        if not ds:
            continue
        rho = [spearman([ref[x] for x in types], [draws[d][x] for x in types]) for d in ds]
        ratios = [draws[d][t] / ref[t] for d in ds for t in pos]
        by_arm[arm] = {"spearman_median": statistics.median(rho), "spearman_min": min(rho), "spearman_max": max(rho),
                       "pos_pairs": len(ratios), "pos_off_twofold": sum(r < 0.5 or r > 2 for r in ratios),
                       "pos_zero": sum(r == 0 for r in ratios),
                       "pos_ratio_median": statistics.median(ratios)}
    any_a = sorted({t for d in draws if d[0] == "A" for t in flipped[d]})
    ryan_pos = sorted(t for t in types if ryan.get(t, "") not in ("", "0", "0.0", "0.00") and float(ryan[t]) > 0)
    return {"reference_positive_types": pos, "by_arm": by_arm, "flipped_any_A": any_a, "ryan_positive": ryan_pos,
            "both": sorted(set(any_a) & set(ryan_pos))}


def main():
    types, labels, ref, draws = load()
    out = HERE / "results"
    sig = noise.sigma()
    summary = {"task": "Q-080", "sigma": sig, "sigma_fly_addendum": noise.FLY_SIGMA, "draws": list(draws), "incomplete": incomplete(draws),
               "reference": {str(t): {k: v for k, v in draw_summary(ref, ref, labels, t).items() if k != "flipped_types"}
                             for t in THRESHOLDS}, "by_threshold": {}}
    by_draw = []
    for t in THRESHOLDS:
        per = {d: draw_summary(draws[d], ref, labels, t) for d in draws}
        for d in draws:
            rho = spearman([ref[x] for x in types], [draws[d][x] for x in types])
            by_draw.append([t, d, d[0], per[d]["flips"], per[d]["lost"], per[d]["gained"], per[d]["predicted"],
                            per[d]["correct"], f"{rho:.4f}", " ".join(per[d]["flipped_types"])])
        arms = {}
        for arm in ARMS:
            ds = [d for d in draws if d[0] == arm]
            if ds:
                fl, co = [per[d]["flips"] for d in ds], [per[d]["correct"] for d in ds]
                arms[arm] = {"draws": len(ds), "flips_median": statistics.median(fl), "flips_min": min(fl),
                             "flips_max": max(fl), "lost_median": statistics.median([per[d]["lost"] for d in ds]),
                             "gained_median": statistics.median([per[d]["gained"] for d in ds]),
                             "correct_median": statistics.median(co), "correct_min": min(co), "correct_max": max(co)}
        flips = {d: set(per[d]["flipped_types"]) for d in draws}
        entry = {"arms": arms, "stable_flips_A": stable_flips(flips)}
        if "C" in arms and not summary["incomplete"]:
            entry["reading"] = [reading(arm, [per[d]["flips"] for d in draws if d[0] == arm],
                                        [per[d]["flips"] for d in draws if d[0] == "C"],
                                        [per[d]["correct"] for d in draws if d[0] == arm])
                                for arm in "ABFH" if arm in arms and (arm in "AB" or arms[arm]["draws"] >= 2)]
        summary["by_threshold"][str(t)] = entry
    with open(out / "by_draw.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["threshold_spikes", "draw", "arm", "flips", "lost", "gained", "predicted", "correct_of_106",
                    "spearman_with_reference", "flipped_types"])
        w.writerows(by_draw)
    ryan = ryan_f_noise()
    per = {d: set(draw_summary(draws[d], ref, labels)["flipped_types"]) for d in draws}
    with open(out / "by_type.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["type", "fly_extends", "reference_spikes", "reference_predicted"] +
                   [f"flip_share_{a}" for a in ARMS] + ["ryan_f_noise_30pct"] + [f"spikes_{d}" for d in draws])
        for t in types:
            share = []
            for a in ARMS:
                ds = [d for d in draws if d[0] == a]
                share.append(f"{sum(t in per[d] for d in ds) / len(ds):.3f}" if ds else "")
            w.writerow([t, labels[t], ref[t], int(predicted(ref[t]))] + share + [ryan.get(t, "")] +
                       [draws[d][t] for d in draws])
    summary["description"] = describe(types, ref, draws, per, ryan)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    p = summary["by_threshold"][str(PRIMARY)]
    lines = [f"Q-080: sigma = {sig:.4f} (arms A, B); fly sigma {noise.FLY_SIGMA['F']:.4f} (arm F), {noise.FLY_SIGMA['H']:.4f} (arm H); draws: {' '.join(draws)}" + ("  (INCOMPLETE: no reading)" if summary["incomplete"] else ""),
             f"reference (Q-032 run), rule 'at least {PRIMARY} MN9 spikes in 30 trials': "
             f"{summary['reference'][str(PRIMARY)]['predicted']} predicted, {summary['reference'][str(PRIMARY)]['correct']} of 106 correct; constant 'no': {CONSTANT_NO}"]
    for arm, a in p["arms"].items():
        lines.append(f"arm {arm} ({a['draws']} draws): flips median {a['flips_median']:g} (min {a['flips_min']}, max {a['flips_max']}); "
                     f"lost median {a['lost_median']:g}, gained median {a['gained_median']:g}; "
                     f"correct median {a['correct_median']:g} (min {a['correct_min']}, max {a['correct_max']})")
    for arm, d in summary["description"]["by_arm"].items():
        lines.append(f"description, arm {arm}: rank correlation with the reference median {d['spearman_median']:.3f} "
                     f"({d['spearman_min']:.3f}-{d['spearman_max']:.3f}); reference-positive types x draws with the "
                     f"rate off by more than twofold: {d['pos_off_twofold']} of {d['pos_pairs']}, of them at zero: {d['pos_zero']}")
    dd = summary["description"]
    lines.append(f"types flipped in at least one A draw: {len(dd['flipped_any_A'])}; Ryan f_noise > 0: "
                 f"{len(dd['ryan_positive'])}; both: {len(dd['both'])} ({', '.join(dd['both'])})")
    lines.append("stable flips (>= 75% of A draws, no C draw): " + (", ".join(p["stable_flips_A"]) or "none"))
    lines += p.get("reading", [])
    for t in THRESHOLDS[1:]:
        q = summary["by_threshold"][str(t)]
        lines.append(f"secondary rule 'at least {t} spikes': " + "; ".join(
            f"arm {arm} flips median {a['flips_median']:g} ({a['flips_min']}-{a['flips_max']}), correct median {a['correct_median']:g}"
            for arm, a in q["arms"].items()))
    (out / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    import sys
    extract_ryan() if sys.argv[1:] == ["ryan"] else main()

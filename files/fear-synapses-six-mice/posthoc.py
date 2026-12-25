"""Post hoc notes, OUTSIDE the preregistration. Each section says why it was added after seeing results.

Reads only blocks.csv, results.csv and table_s1_blocks.csv (no synapse-level data).

Usage (from the repository root):
  uv run --with scipy==1.17.1 python -I research/q-165-a1-fear-synapses/posthoc.py
"""
import csv
import math
import sys
from pathlib import Path

from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analysis import animals_for_power  # noqa: E402

blocks = list(csv.DictReader(open(HERE / "blocks.csv")))
results = {r["key"]: r["value"] for r in csv.DictReader(open(HERE / "results.csv"))}
table = {}
for r in csv.DictReader(open(HERE / "table_s1_blocks.csv")):
    table.setdefault((r["figure"], r["group"]), []).append(float(r["value"]))

print("P1. Row 'MSB>2 synapse' of Table S1 (Figure S4D).")
print("    Why: the preregistered definition (share of MSBs) missed the row by 1.17 percentage points.")
print("    Tried: the same count divided by the number of MSBs plus MSSs in the block.")
worst, totals = 0.0, {}
for group in ("control", "conditioned"):
    ours = []
    for b in blocks:
        if b["group"] != group or not b["n_msb"]:
            continue
        n_gt2 = round(float(b["msb_gt2_share"]) * int(b["n_msb"]) / 100)
        totals[group] = totals.get(group, 0) + n_gt2
        ours.append((100 * n_gt2 / (int(b["n_msb"]) + int(b["n_mss"])), b["animal"], b["block"], n_gt2, b["n_msb"], b["n_mss"]))
    for (value, animal, block, n_gt2, n_msb, n_mss), printed in zip(sorted(ours), sorted(table[("S4D", group)])):
        worst = max(worst, abs(value - printed))
        print(f"    {group:12s} {animal:4s} {block:4s} MSBs>2: {n_gt2:2d}  MSBs: {n_msb:>3s}  MSSs: {n_mss:>3s}  "
              f"ours {value:.3f}%  Table S1 {printed:.2f}%")
print(f"    largest deviation: {worst:.4f} percentage point (11 of 12 blocks within 0.005; block E62 2_2: 8 in the file, 6/562 = {100 * 6 / 562:.2f}% matches the table)")
print(f"    MSBs with more than two synapses, all blocks: control {totals['control']}, conditioned {totals['conditioned']}")

print()
print("P2. How uncertain the spread between animals is when there are two animals per group (MSB share).")
print("    Why: the preregistered planning number came out as 2 animals per group, which reads as more certain than it is.")
delta = float(results["msb.M2.delta"])
s_a = float(results["msb.M2.s_a"])
df = int(results["msb.M2.df"])
lo = s_a * math.sqrt(df / stats.chi2.ppf(0.975, df))
hi = s_a * math.sqrt(df / stats.chi2.ppf(0.025, df))
print(f"    s_a = {s_a:.3f} percentage point, df = {df}; 95% interval {lo:.3f} to {hi:.3f}")
for label, s in (("point", s_a), ("upper end", hi)):
    print(f"    animals per group for power 0.8 at delta = {delta:.2f}, s_a = {s:.3f} ({label}): {animals_for_power(delta / s)}")
delta = float(results["size.M2.delta"])
s_a = float(results["size.M2.s_a"])
print(f"    for comparison, PSD size: delta/s_a = {delta / s_a:.3f}; without C8 and E0: "
      f"{float(results['size_S1_without_C8_E0.M2.delta']) / float(results['size_S1_without_C8_E0.M2.s_a']):.3f}")

print()
print("P3. Share of rows flagged `inhibitory` = 1 per block (the column that reproduces the 'Shaft synapse' row of S6E).")
print("    Why: the block table shows the flag for T2 as well, the control animal that Figure S6E leaves out.")
print("    Caveat: T2 has no mitochondria columns, and the article's shaft/spine rule uses postsynaptic mitochondria;")
print("    whether the flag in T2 was produced by the same rule is unknown.")
for b in blocks:
    if b["inhibitory_share"]:
        print(f"    {b['group']:12s} {b['animal']:4s} {b['block']:4s} {float(b['inhibitory_share']):6.2f}%"
              + ("   (not in Figure S6E)" if b["animal"] == "T2" else ""))

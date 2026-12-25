"""Author's revision after the independent review (review.md), 2026-12-18.

NOTHING here is preregistered. Every section was written after the results and the review were seen.
Sections R4 and R5 deliver quantities that the wording of PREREGISTRATION.md covers but the first
run did not print; they are late and are labelled so. The preregistered outputs (results.csv,
animals.csv, blocks.csv) are read, not rewritten.

Reads only blocks.csv and results.csv (no synapse-level data).

Usage (from the repository root):
  uv run --with numpy==2.4.6 --with scipy==1.17.1 python -I research/q-165-a1-fear-synapses/revision.py
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analysis import animals_for_power, p_pair  # noqa: E402

blocks = list(csv.DictReader(open(HERE / "blocks.csv")))
results = {r["key"]: r["value"] for r in csv.DictReader(open(HERE / "results.csv"))}


def num(key: str) -> float:
    return float(results[key])


print("Author's revision after review.md. Not preregistered; see the header of revision.py.")

# ------------------------------------------------------------------ R1 coverage
print()
print("R1. Coverage: which rows carry which fields (review, correction 4).")
total = sum(int(b["n_rows"]) for b in blocks)
size_ok = sum(int(b["n_size"]) for b in blocks)
volume_ok = sum(int(b["n_volume"]) for b in blocks)
assert total == int(results["input.synapses"])
print(f"    rows: {total}; usable PSD area: {size_ok}; usable volume: {volume_ok}")
with_msb = {}
for b in blocks:
    if b["n_msb_valid"]:
        assert b["n_msb_valid"] == b["n_mss_valid"]
        with_msb[b["group"]] = with_msb.get(b["group"], 0) + int(b["n_msb_valid"])
have = sum(with_msb.values())
print(f"    rows with MSB and MSS fields: {have} (control {with_msb['control']} + conditioned {with_msb['conditioned']})")
for b in blocks:
    if not b["n_msb_valid"]:
        print(f"    no MSB/MSS columns at all: {b['animal']} ({b['group']}), sheet {b['block']}, {b['n_rows']} rows")
print(f"    rows without MSB/MSS fields: {total - have} ({100 * (total - have) / total:.2f}% of rows)")
excluded = sum(int(b["n_msb_excluded"]) for b in blocks if b["n_msb_excluded"])
print(f"    invalid MSB values inside the sheets that have the column: {excluded}")

# ------------------------------------------------------------------ R2 limit scenarios
print()
print("R2. Limit of the pair-ordering probability, P(inf) = Phi(|shift| / (tau * sqrt 2)) (review, correction 1).")
print("    Model: direction known in advance, Gaussian animal offsets with SD tau, independent noise within")
print("    an animal, parameters held at the stated values. A limit of a formula, not an observed accuracy.")
s_w = num("size.s_w")
tau = num("size.tau")
shifts = (("zero shift", 0.0), ("point estimate", num("size.M2.delta")),
          ("lower end of the interval", num("size.interval_for_text.lo")),
          ("upper end of the interval", num("size.interval_for_text.hi")))
print(f"    s_w = {s_w:.6g}; tau = {tau:.6g} ({tau / s_w:.3f} in units of s_w), held at its point estimate:")
for label, shift in shifts:
    print(f"      {label:26s} shift/s_w = {shift / s_w:+.3f}   limit = {p_pair(shift, tau, s_w, math.inf):.4f}")
for key, shift in (("point", shifts[1][1]), ("lo", shifts[2][1]), ("hi", shifts[3][1])):
    assert abs(p_pair(shift, tau, s_w, math.inf) - num(f"size.P_ceiling.{key}")) < 5e-6
print("    (the three non-zero rows equal size.P_ceiling.point/.lo/.hi of results.csv; preregistered)")
print("    Not preregistered: the same limit with tau at the ends of its own interval.")
print("    A grid over two separate intervals, not a joint region; no joint uncertainty was propagated.")
print("    Its four corners are the two ends of the shift interval crossed with the two ends of the tau interval;")
print("    the zero-shift and point rows and the tau-point column are inside the grid, not corners.")
taus = (("tau lower end", num("size.tau_std.lo") * s_w), ("tau point", tau), ("tau upper end", num("size.tau_std.hi") * s_w))
print("      " + " " * 28 + "".join(f"{label + f' ({t / s_w:.2f})':>24s}" for label, t in taus))
for label, shift in shifts:
    print(f"      {label:28s}" + "".join(f"{p_pair(shift, t, s_w, math.inf):24.4f}" for _, t in taus))
corners = [p_pair(shift, t, s_w, math.inf) for _, shift in shifts[2:] for _, t in (taus[0], taus[2])]
grid = [p_pair(shift, t, s_w, math.inf) for _, shift in shifts for _, t in taus]
print(f"    four corners: {min(corners):.4f} to {max(corners):.4f}; whole grid, zero shift included: {min(grid):.4f} to {max(grid):.4f}")

# ------------------------------------------------------------------ R3 MSB sensitivity to the variance ratio
print()
print("R3. MSB share: GLS refit with the animal/block variance ratio held fixed (review, correction 3).")
print("    Not preregistered. The REML estimate of the ratio is 0 (boundary); the values 0.10 and 0.25 are")
print("    the reviewer's illustrations (second-impl/comparison.log), not estimates. Multiplier t(0.975; 2).")
print("    The ratio 0.01 was added after the recheck (recheck.md): a small positive ratio that still excludes zero.")
rich = [b for b in blocks if b["msb_d1"]]
assert results["repro.msb.chosen_definition"] == "d1_div075"
y = np.array([float(b["msb_d1"]) / 0.75 for b in rich])
animal = np.array([b["animal"] for b in rich])
x = np.column_stack([np.ones(len(y)), [1.0 if b["group"] == "conditioned" else 0.0 for b in rich]])
same = (animal[:, None] == animal[None, :]).astype(float)
t2 = stats.t.ppf(0.975, len(set(animal)) - 2)


def gls(theta: float):
    w = np.linalg.inv(np.eye(len(y)) + theta * same)
    cov = np.linalg.inv(x.T @ w @ x)
    beta = cov @ x.T @ w @ y
    r = y - x @ beta
    s2 = float(r @ w @ r) / (len(y) - 2)
    se = math.sqrt(s2 * cov[1, 1])
    return float(beta[1]), se, float(beta[1]) - t2 * se, float(beta[1]) + t2 * se


for theta in (0.0, 0.01, 0.10, 0.25):
    beta, se, lo, hi = gls(theta)
    print(f"    ratio {theta:4.2f}: difference {beta:.4f}, SE {se:.4f}, nominal interval [{lo:.4f}, {hi:.4f}]")
beta, se, lo, hi = gls(0.0)
assert abs(lo - num("msb.M1.lo")) < 1e-5 and abs(hi - num("msb.M1.hi")) < 1e-5
print("    (ratio 0 equals msb.M1.lo/.hi of results.csv)")
tip = optimize.brentq(lambda th: gls(th)[2], 0.0, 0.10, xtol=1e-12)
print(f"    the lower end reaches zero at ratio {tip:.5f}, i.e. animal SD / block SD = {math.sqrt(tip):.4f}")
print("    (a crossing point of the nominal interval, not an estimate of the true ratio: below it, any fixed")
print("    positive ratio still excludes zero; the REML estimate itself is 0)")

# ------------------------------------------------------------------ R4 MSS as pooled synapses
print()
print("R4. MSS share with synapses pooled as independent units (review, 'Reporting scope').")
print("    PREREGISTRATION.md words the pooled chi-square for 'shares' in the plural; the first run printed it")
print("    for MSB only. Delivered late, after the results were seen; not in result_keys.txt.")
table = np.zeros((2, 2))
for b in rich:
    g = 1 if b["group"] == "conditioned" else 0
    table[g, 0] += int(b["n_synapses_in_mss"])
    table[g, 1] += int(b["n_mss_valid"]) - int(b["n_synapses_in_mss"])
chi2, p, _, _ = stats.chi2_contingency(table, correction=False)
for g, label in enumerate(("control", "conditioned")):
    print(f"    {label:12s} synapses on an MSS: {int(table[g, 0])} of {int(table[g].sum())} = {100 * table[g, 0] / table[g].sum():.3f}% (no 0.75 correction)")
print(f"    chi-square (2 x 2, uncorrected) {chi2:.3f}, p = {p:.3g}; sign: conditioned lower")
print("    the share of MSBs with more than two synapses counts boutons, not synapses: no pooled test is given")

# ------------------------------------------------------------------ R5 animals for power at the interval ends
print()
print("R5. Animals per group for power 0.8 at the ends of the interval for the difference (review, 'Reporting scope').")
print("    PREREGISTRATION.md says the planning numbers are repeated at the interval ends; the first run gave")
print("    them at the point estimates only. Delivered late. s_a is held at its point estimate; planning numbers.")
for name, prefix in (("PSD size (ln area)", "size"), ("MSB share (points)", "msb")):
    s_a = num(f"{prefix}.M2.s_a")
    lo_, hi_ = num(f"{prefix}.interval_for_text.lo"), num(f"{prefix}.interval_for_text.hi")
    rows = [("point", num(f"{prefix}.M2.delta")), ("lower end", lo_), ("upper end", hi_)]
    if lo_ < 0 < hi_:
        rows.append(("zero, inside the interval", 0.0))
    print(f"    {name}; s_a = {s_a:.4g}")
    for label, d in rows:
        print(f"      {label:26s} difference {d:+.4f}, |difference|/s_a = {abs(d) / s_a:7.3f}: {animals_for_power(d / s_a)}")
assert animals_for_power(num("size.M2.delta") / num("size.M2.s_a")) == int(results["size.animals_for_power_0.8"])
assert animals_for_power(num("msb.M2.delta") / num("msb.M2.s_a")) == int(results["msb.animals_for_power_0.8"])

# ------------------------------------------------------------------ R6 design note for one animal against two
print()
print("R6. One animal against two (the design of Figure S6E): a correction to RULE.md, no data used.")
print(f"    assignments of 3 animals into 1 + 2: {math.comb(3, 1)}; an exact test by animal exists, its smallest p is 1/3")
print("    (RULE.md said such a test was impossible; it is possible and very coarse). No S6E comparison is computed.")

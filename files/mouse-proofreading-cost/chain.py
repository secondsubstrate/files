"""Q-090: arithmetic of the mouse-proofreading cost chain.

Every input below is a number printed in a source (page / section given in
the comment); everything else is computed. Run `python3 chain.py` to print the
table that `README.md` and the published texts quote; `test_chain.py` checks it.
"""

from __future__ import annotations

# --- Wellcome 2023, "Scaling up connectomics" (PDF SHA-256 0651c8d5...208e74) ---
WT_CONCLUSION5_PY = 100_000            # p. 8, conclusion 5: "~100,000 person-years"
WT_BOX_PY = (300_000, 1_000_000)       # p. 21, Figure 5 box: "0.3-1mn person years"
WT_RATE = 20_000                       # p. 21 box: "$20k per year per proofreader"
WT_BOX_USD = (6e9, 20e9)               # p. 21 box: "$6-20bn in total"
WT_HOSTING_MAX = 1e9                   # p. 21 box: hosting "up to an additional $1bn"
WT_P20_PROOF_USD = (7e9, 21e9)         # p. 20 text and Figure 5 bar: "$7-21bn"
WT_IMAGING = (200e6, 300e6)            # p. 20 / box
WT_SEG = (300e6, 400e6)                # p. 20 / box
WT_TOTAL = (7.5e9, 21.7e9)             # p. 20: "$7.5-21.7 billion"
WT_GAP_FACTOR = 30                     # p. 56: "improvements of at least 30x"
WT_FLY_PY_NOW = 40                     # p. 7: fly brain "about 40 person-years"
WT_MOUSE_OVER_FLY = 10_000             # p. 7: "over 10,000 times longer than the fly"

# --- PATHFINDER, Januszewski et al., bioRxiv 10.1101/2025.05.16.654254 v1 ---
PF_BRAIN_MM3 = 500                     # Suppl. "Proofreading cost estimates": "~500 mm3"
PF_HOURS_PER_PY = 2080                 # same: "a person-year of 2080 h"
PF_PT_WELLCOME = 800                   # same: "corresponds to a PT of 800 um3/h"
PF_PT = 67_200                         # same + Conclusions: "67,200 um3/h"
PF_FACTOR = 84                         # abstract, Conclusions: "up to 84x"
PF_VOLUME_UM3 = 676_338                # Suppl. "Volume statistics"
PF_SECONDS_PER_ERROR = 10              # Suppl.: "10 s as a optimistic mean time"
PF_WORKFORCE = 30_000                  # Suppl.: "at least 30,000 full-time proofreaders"
PF_YEARS = 10                          # Suppl.: "projected to last 10 years"
# Table 1 (axons only): stage -> (nERL, splits, mergers)
PF_TABLE1 = {
    "FFN v1.0 (single)": (0.685, 44_417, 1_282),
    "FFN v1.0 (base)": (0.562, 79_230, 200),
    "FFN v1.0 (agglo)": (0.766, 33_835, 347),
    "FFN v1.5 (single)": (0.785, 28_207, 196),
    "FFN v1.5 (base)": (0.661, 50_981, 20),
    "FFN v1.5 (agglo)": (0.820, 23_085, 33),
    "PATHFINDER": (0.942, 2_862, 702),
}

# --- MoGen (OpenReview HpIxllcNtb) ---
MOGEN_ERROR_REDUCTION = 0.044          # "reducing ... errors by 4.4%"
MOGEN_SAVED_PY = 157                   # "about 157 person-years"

# --- Jain, Latent Space, 2026-11-30, YouTube captions 00:43:06-00:43:45 ---
JAIN_START_USD = 8e9                   # "something like $8 billion"
JAIN_FACTOR = 100                      # "two orders of magnitude roughly"
JAIN_RESULT_USD = 80e6                 # "something like $80 million or maybe even a bit less"

UM3_PER_MM3 = 1e9


def pt_from_person_years(py: float) -> float:
    """Proofreading throughput (um3/h) implied by `py` person-years for a whole brain."""
    return PF_BRAIN_MM3 * UM3_PER_MM3 / (py * PF_HOURS_PER_PY)


def person_years_from_pt(pt: float) -> float:
    """Person-years for a whole brain at throughput `pt` (um3/h)."""
    return PF_BRAIN_MM3 * UM3_PER_MM3 / pt / PF_HOURS_PER_PY


def compute() -> dict:
    r: dict = {}
    # 1. Wellcome figures at Wellcome's own rate
    r["box_usd"] = tuple(py * WT_RATE for py in WT_BOX_PY)
    r["conclusion5_usd"] = WT_CONCLUSION5_PY * WT_RATE
    r["box_over_conclusion5"] = tuple(py / WT_CONCLUSION5_PY for py in WT_BOX_PY)
    r["box_plus_hosting"] = (WT_BOX_USD[0] + WT_HOSTING_MAX, WT_BOX_USD[1] + WT_HOSTING_MAX)
    r["total_low"] = WT_P20_PROOF_USD[0] + WT_IMAGING[0] + WT_SEG[0]
    r["total_high"] = WT_P20_PROOF_USD[1] + WT_IMAGING[1] + WT_SEG[1]
    r["fly_times_ratio_py"] = WT_FLY_PY_NOW * WT_MOUSE_OVER_FLY  # our arithmetic, not the report's
    r["after_30x_py"] = {py: py / WT_GAP_FACTOR for py in (WT_CONCLUSION5_PY, *WT_BOX_PY)}
    # 2. PATHFINDER's throughput comparison
    r["pt_wellcome_low_end"] = pt_from_person_years(WT_BOX_PY[0])
    r["pt_wellcome_high_end"] = pt_from_person_years(WT_BOX_PY[1])
    r["pt_conclusion5"] = pt_from_person_years(WT_CONCLUSION5_PY)
    r["factor_vs_low_end"] = PF_PT / PF_PT_WELLCOME
    r["factor_vs_high_end"] = PF_PT / r["pt_wellcome_high_end"]
    r["factor_vs_conclusion5"] = PF_PT / r["pt_conclusion5"]
    errors = PF_TABLE1["PATHFINDER"][1] + PF_TABLE1["PATHFINDER"][2]
    hours = errors * PF_SECONDS_PER_ERROR / 3600
    r["pf_errors"] = errors
    r["pf_hours_volume"] = hours
    r["pf_pt_recomputed"] = PF_VOLUME_UM3 / hours
    r["pf_hours_implied_by_pt"] = PF_VOLUME_UM3 / PF_PT
    # 3. PATHFINDER's own throughput as a whole-brain figure (our arithmetic)
    r["pf_person_years"] = person_years_from_pt(PF_PT)
    r["pf_usd_at_wellcome_rate"] = r["pf_person_years"] * WT_RATE
    r["workforce_check_py"] = PF_WORKFORCE * PF_YEARS
    r["workforce_after_84"] = PF_WORKFORCE / PF_FACTOR
    # 4. dollar divisions
    r["usd_6bn_over_84"] = 6e9 / PF_FACTOR
    r["usd_8bn_over_84"] = 8e9 / PF_FACTOR
    r["usd_20bn_over_84"] = 20e9 / PF_FACTOR
    r["usd_8bn_over_100"] = JAIN_START_USD / JAIN_FACTOR
    r["log10_84"] = __import__("math").log10(PF_FACTOR)
    r["brain_over_block"] = PF_BRAIN_MM3 * UM3_PER_MM3 / PF_VOLUME_UM3
    r["block_mm3"] = PF_VOLUME_UM3 / UM3_PER_MM3
    # 5. Table 1 error ratios (total = splits + mergers), each stage / PATHFINDER
    pf_s, pf_m = PF_TABLE1["PATHFINDER"][1:]
    r["table1_ratios"] = {
        k: {"splits": s / pf_s, "mergers": m / pf_m, "total": (s + m) / (pf_s + pf_m)}
        for k, (_, s, m) in PF_TABLE1.items() if k != "PATHFINDER"
    }
    r["table1_max_total_ratio"] = max(v["total"] for v in r["table1_ratios"].values())
    # 6. MoGen
    r["mogen_saved_py"] = WT_BOX_PY[0] / PF_FACTOR * MOGEN_ERROR_REDUCTION
    return r


def main() -> None:
    r = compute()
    bn = lambda x: f"${x / 1e9:.1f}bn"
    mn = lambda x: f"${x / 1e6:.1f}mn"
    print("Wellcome 2023")
    print(f"  box 0.3-1mn py x $20k            = {bn(r['box_usd'][0])}-{bn(r['box_usd'][1])} (printed: $6-20bn)")
    print(f"  conclusion 5: 100,000 py x $20k  = {bn(r['conclusion5_usd'])}")
    print(f"  box / conclusion 5               = {r['box_over_conclusion5'][0]:.0f}x-{r['box_over_conclusion5'][1]:.0f}x")
    print(f"  box $ + $1bn hosting at each end = {bn(r['box_plus_hosting'][0])}-{bn(r['box_plus_hosting'][1])} (p. 20: $7-21bn)")
    print(f"  p. 20 parts summed               = {bn(r['total_low'])}-{bn(r['total_high'])} (printed: $7.5-21.7bn)")
    print(f"  [ours] 40 py (fly, p. 7) x wiring ratio 'over 10,000' (10,000 used) = {r['fly_times_ratio_py']:,} py")
    print("  [ours] after the 30x of p. 56:   " + ", ".join(f"{k:,} -> {v:,.0f}" for k, v in r["after_30x_py"].items()))
    print("PATHFINDER")
    print(f"  PT at 0.3mn py (500 mm3, 2080 h) = {r['pt_wellcome_low_end']:.1f} um3/h (printed: 800)")
    print(f"  PT at 1mn py                     = {r['pt_wellcome_high_end']:.1f} um3/h")
    print(f"  PT at 100,000 py                 = {r['pt_conclusion5']:.1f} um3/h")
    print(f"  67,200 / 800                     = {r['factor_vs_low_end']:.1f}  (printed: 84)")
    print(f"  67,200 / PT(1mn)                 = {r['factor_vs_high_end']:.0f}")
    print(f"  67,200 / PT(100,000)             = {r['factor_vs_conclusion5']:.0f}")
    print(f"  Table 1 errors x 10 s            = {r['pf_errors']:,} errors, {r['pf_hours_volume']:.2f} h, PT {r['pf_pt_recomputed']:,.0f} um3/h (printed 67,200 -> {r['pf_hours_implied_by_pt']:.2f} h)")
    print(f"  [ours] whole brain at 67,200     = {r['pf_person_years']:,.0f} py = {mn(r['pf_usd_at_wellcome_rate'])} at $20k")
    print(f"  block {r['block_mm3']:.5f} mm3; 500 mm3 / block = {r['brain_over_block']:,.0f}x")
    print(f"  30,000 proofreaders x 10 years   = {r['workforce_check_py']:,} py; / 84 = {r['workforce_after_84']:.0f} proofreaders")
    print("Divisions")
    print(f"  $6bn / 84 = {mn(r['usd_6bn_over_84'])};  $8bn / 84 = {mn(r['usd_8bn_over_84'])};  $20bn / 84 = {mn(r['usd_20bn_over_84'])};  $8bn / 100 = {mn(r['usd_8bn_over_100'])}")
    print(f"  log10(84) = {r['log10_84']:.2f}")
    print("Table 1, errors of each stage / PATHFINDER's (axons)")
    for k, v in r["table1_ratios"].items():
        print(f"  {k:18s} splits {v['splits']:5.1f}x  mergers {v['mergers']:5.2f}x  total {v['total']:5.1f}x")
    print(f"  largest total ratio: {r['table1_max_total_ratio']:.1f}x")
    print(f"MoGen: 300,000 / 84 x 4.4% = {r['mogen_saved_py']:.1f} py (printed: 157)")


if __name__ == "__main__":
    main()

# Q-085 protocol: how precise is «4.7 bits per synapse», and how much of it could a scan read?

*Written and committed on 2026-12-09 before any of the new rows below was computed. Deviations, if any, are added at the end as dated amendments; nothing above the amendments is edited after the computation.*

## Claim under check

Bartol TM, Bromer C, Kinney J, Chirillo MA, Bourne JN, Harris KM, Sejnowski TJ. «Nanoconnectomic upper bound on the variability of synaptic plasticity». *eLife* 4:e10778 (2015), doi:10.7554/eLife.10778. In a dense reconstruction of 6 × 6 × 5 µm³ of rat CA1 stratum radiatum, ten pairs of spines on the same dendrite contacted by the same axon have a median pair coefficient of variation (CV) of spine head volume of 0.083; head volumes span «a factor of 60»; with z = √2 · erf⁻¹(0.69) the number of distinguishable sizes is N = ln 60 / ln(1 + 2 · CV · z) = 26.3, i.e. log₂ N = 4.72 bits. The paper gives no interval for N and no rule for the range.

## Data

- Authors' files: `suppfiles.tar.gz` from http://www.mcell.cnl.salk.edu/models/hippocampus-spine-analysis-2015-1/ (SHA-256 `86bc9cb1…fa455477`). Licence not stated: downloaded by the script, never redistributed. We publish code, hashes and derived numbers; per pair only the synapse names, the pair's mean head volume and its CV.
- Head volume of a spine = mean of the four `spine_head_analysis.trial_N.dat` values (column `head_vol`), as the paper averaged («we averaged over multiple independent spine volume measurements for each spine»). Valid spines: `exclude` False in trial 1 (287 spines, the paper's «287 complete spines»).
- Pairs: same axon (from the region lists of the axon objects in `neuropil_recon.trial_1.blend`, method in `PROBE-task.md`) and same dendrite prefix. The ten pairs a–j are the ten such pairs whose two spines are not clipped and have non-zero head volume (spine `d000p_sy131P`, excluded in trial 1 only because of its negative trial-1 volume, is kept: it is valid in trials 2–4 and is the 0.05 µm³ point of Figure 4C). The triplet k–l–m is `d000p_sy210`, `d000p_sy340P`, `d000p_sy434`.
- The seven pairs from two other animals (Bourne et al. 2013) are **not** in the open files. They are not used; the paper's 17-pair figure cannot be recomputed. We do not digitise Figure 4C.
- Cortex: Dorkenwald et al., *eLife* 11:e76120 (2022), `soma_subgraph_synapses_spines_v185.csv`, Zenodo 10.5281/zenodo.3710459 (CC BY 4.0, MD5 `5bbb8ff59dcad4ccea6d46930920cd04`). Column `spine_vol_um3` (spine head volume by the paper's own definition), `cleft_vx` (cleft size in voxels). A connection = all rows with the same (`pre_root_id`, `post_root_id`).
- Size → strength: the ten leave-one-out log errors of our Q-078 (`/files/synapse-size-strength/results/loo_P.csv`, Holler et al. *Nature* 2021, ten L2/3 pyramidal connections of mouse somatosensory cortex): e = ln(measured / predicted by the line through the other nine) = −ln(`ratio_line`); σ = sample SD (n − 1) of the ten e = 0.7132, as fixed in the Q-080 protocol.

## What we had seen before writing this

Listed in `PROBE-task.md`: the pair identification; the median pair CV over the ten pairs with head volume from the four-trial mean (0.0829), from trial 1 alone (0.0856) and from each of trials 2, 3, 4 (0.1052, 0.0761, 0.0833); the full range over the 287 valid spines (165.2 with four-trial means, 163.4 with trial 1); the counts of the Dorkenwald file. The ideas-run probe (`PROBE-ideas-run.md`) had also printed the across-trial CV over all 319 spines with positive volume in all trials (median 0.0197). We had worked out, on the published numbers only, the arithmetic table of `PROBE-ideas-run.md` (N for R = 60 or 175, CV 0.083, 0.06, 0.14, 0.46, 0.81). Nothing else in the rows below was computed.

## Formula

z = √2 · erf⁻¹(0.69) (= 1.0152). N(R, CV) = ln R / ln(1 + 2 · CV · z); bits = log₂ N. Pair CV = population SD / mean = |a − b| / (a + b); for a connection with k synapses, population SD / mean over its k values.

## Gate (reproduction)

Pass if the median pair CV over the ten pairs (four-trial means) is within 0.0005 of 0.083, **and** N(60, that CV) lies within 26.3 ± 1. If the gate fails, the discrepancy is described and the new rows are still computed, labelled «pairs as identified by us, paper's number not reproduced».

## New rows

**R1. Sampling interval for N and bits (R = 60).**
(a) Bootstrap over pairs: 10,000 resamples of the ten pair CVs with replacement, seed 20261209; median of each resample → N, bits; 2.5% and 97.5% percentiles. (b) Distribution-free interval for the median from order statistics: for n = 10, (x₍₂₎, x₍₉₎) with coverage 1 − 2 · P(Bin(10, ½) ≤ 1) = 97.9%, and (x₍₃₎, x₍₈₎), 89.1%; mapped to N and bits. (c) Variants, each with its own bootstrap: the 13 pairs (ten plus k, l, m); nine pairs (without `sy048PM`/`sy131P`); head volume from each single trial (1, 2, 3, 4) instead of the mean, ten pairs. The 17-pair set is not computed (see Data).

**R2. Range rules (CV fixed at the gate value).** R and N for: (i) 60 (paper); (ii) max/min over the 287 valid spines; (iii) the 1st and 99th percentiles over the 287 (linear interpolation between order statistics); (iv) 2.5th and 97.5th percentiles; (v) max/min over the 20 paired spines of a–j; (vi) max/min over all spines with positive four-trial mean head volume, clipped ones included; (vii) sample-size dependence: for n = 20, 50, 100, 200 spines drawn without replacement from the 287, the median over 2,000 draws (seed 20261209) of max/min, and N. Row (vii) shows how the range statistic grows with the number of spines measured.

**R3. Segmentation floor.** The four files are four repeated manual head/neck segmentations of one mesh (twice each by two people), not independent reconstructions of the tissue. They give a floor for the segmentation part of the measurement error only; errors of the EM contours and mesh, shared by all four, are not in it. For each of the 20 spines of a–j: s = sample SD (n − 1) of its four values / their mean (`sy131P`: trials 2–4 only, its trial-1 value being a sign error). For two truly equal spines measured with relative errors δ_a, δ_b, the pair CV is |a − b| / (a + b) ≈ |δ_a − δ_b| / 2; for a mean of four segmentations SD(δ) = s / 2. The root mean square of this measurement-only pair CV over the ten pairs is F₄ = ½ · √(mean over pairs of (s_a² + s_b²) / 4); for a single segmentation, F₁ = ½ · √(mean over pairs of (s_a² + s_b²)), for comparison. Corrected CV = √(max(0, CV² − F₄²)) and N, bits from it. Also reported: the median s over the 20 spines and over all 283 spines valid in all four trials.

**R4. What a scan that reads size could recover about strength.** Assumption, stated on the page: the spread of strength at given size measured by Holler et al. for ten cortical connections (log-normal, σ = 0.7132, Q-078/Q-080) applies to single CA1 spines. Then strength given size has CV_s = √(exp(σ²) − 1); with the pair variability added in quadrature in log units, σ_tot = √(σ² + ln(1 + CV_pair²)), CV_tot = √(exp(σ_tot²) − 1). N_strength = N(60, CV_tot) (primary) and N(R(ii), CV_tot). Log-scale variant, for the reader who prefers it: N = ln R / (2 · z · σ_tot). Interval: 95% χ² interval for σ with 9 degrees of freedom (σ · √(9 / χ²₀.₉₇₅,₉) to σ · √(9 / χ²₀.₀₂₅,₉)), mapped through the same formula.

**R5. Same formula on cortex (Dorkenwald, L2/3 → L2/3, mouse V1).** (a) The 160 connections with exactly two synapses: median pair CV of `spine_vol_um3`; bootstrap over connections (10,000, seed 20261209); N and bits at R = 60 and at the file's own range rules (max/min over the 1,961 synapses; 1st–99th percentile). (b) All 189 connections with two or more synapses (CV over the k synapses). (c) The same with `cleft_vx` instead of spine volume. (d) Context, both data sets: median CV of random pairs — 10,000 random pairs of distinct synapses from the 287 valid CA1 spines, and from the 1,961 cortex synapses — to show how far the coupled pairs are from unrelated pairs. Caveat on the page: these are pairs «one cell — one cell», usually on different dendritic branches, not pairs «one axon — one branch»; Dorkenwald et al. report that the sizes of dual-connection synapses are correlated mainly through a binary component.

## Words on the page (fixed now)

- **W1 (sampling).** If the bootstrap 95% interval for bits (R1a, ten pairs) lies inside 4.2–5.2 bits: «4.7 bits, give or take half a bit from the ten pairs». Otherwise: «4.7 bits is the middle of an interval from A to B bits; ten pairs do not pin it closer».
- **W2 (range).** If bits with rule (ii) lie outside the R1a bootstrap interval: «the number rests on how the range is taken as much as on the pairs». Otherwise: «taking the range from the extreme spines instead of ‘a factor of 60’ moves the number by X bits, less than the sampling interval».
- **W3 (floor).** If the corrected CV (R3, F₄) differs from the gate CV by less than 0.005: «repeat segmentations do not explain the 0.083: segmentation noise is about F₄». Otherwise give the corrected CV and N.
- **W4 (scan).** If the upper end of the R4 interval for N_strength (R = 60) is below the lower end of the R1a interval for N: «a scan that reads only size would recover fewer distinguishable strengths: about N_strength (b bits), under the stated assumption». Otherwise: «the strength bound and the size count overlap; we do not say the scan reads less».
- **W5 (cortex).** Report N and bits for R5a at R = 60 with the interval; say «higher / lower than CA1» only if the two bootstrap intervals for N do not overlap.

The page always says: bits here are distinguishable sizes by a signal-detection rule, not memory capacity; one cube of one animal; size → strength is an assumption; no whole-brain totals. The petabyte is shown only as where it came from (the Salk press release) and that it is not in the paper; iqmetrics.org (3 November 2026) is credited as the first to trace it.

## Kill criteria (from the backlog)

(a) Pairs not found in the open files or 0.083 / N ≈ 26 not reproduced within one working day → only a registry line on range and sampling from published numbers, no page. (b) A published interval for Bartol's 26 levels with a treatment of the range is found → link in the registry, no page. (c) Ceiling 1.5 working days, $0.

## What this does not show

How many bits a synapse stores (the count is of distinguishable sizes, not information in Shannon's sense; Samavat et al. 2024 compute entropy on the same data); anything about the brain as a whole; whether a strength-reading measurement other than size could do better; whether Holler's spread of strength at given size holds for CA1 spines.

## Amendments

**A1 (2026-12-09, after the computation and the first independent pass; no number changes).** The sentence «The paper gives no interval for N and no rule for the range» is too strong about the range: Bartol et al. describe 60 as the range of head volumes «from smallest to largest». What they do not say is which spines enter it; over the 287 complete spines of the open files the ratio is 165.2, and we could not identify the selection that gives 60. Rows R2 are unchanged. Also: R3 subtracts an RMS floor from a median CV; it is reported as a sensitivity check, not as an estimate of the biological component. The R4 interval varies only the borrowed σ and treats the ten leave-one-out errors as independent, which they are not exactly (the fits share data); it is reported as nominal.

**A2 (2026-12-09, after the second independent pass; no number changes).** R5 above says the cortical pairs are «usually not one branch»; the file identifies the two cells only, and how often the two synapses share a branch is unknown. The page says so.

**A3 (2026-12-24, after publication; no number changes).** The page no longer uses the second of the two wordings in W1 above, «4.7 bits is the middle of an interval from A to B bits; ten pairs do not pin it closer». It was fixed before the computation, and with the computed intervals it is wrong: in bits, the middle of the 95% interval (3.6 to 5.4) and of the 98% interval (3.3 to 5.7) is 4.5. The page now says that 4.7 bits is the paper's estimate and lies inside both intervals, and that ten pairs do not pin the value down more closely than these intervals. The intervals have not changed. The W1 template in `analysis.py` is unchanged and produces the label «middle of an interval 3.6-5.4 bits» recorded in `results/summary.json`.

**A4 (2026-12-24, after publication; no number changes).** The first paragraph above gives 0.083 as the median over the ten pairs of the dense reconstruction. As we now read the paper, its 0.083 is the median over 17 pairs: these ten and seven from two other animals, with the triplet left out. The ten pairs alone give 0.0829 in our computation, which rounds to 0.083 and passes the original gate. This agreement does not establish which pairs the paper used for its median. The paper also mentions «20 pairs». We read this as referring to the 17 pairs and the three pairs of the excluded triplet. The page now distinguishes the paper's inferred sample from the ten pairs available for our computation.

*Note added 24 December 2026.* One thing above the amendments has changed since the computation: on 16 December 2026, in the section "Data", a path to a file in our working repository was replaced with the address of the same file on this site. Inside the amendments, on 12 December 2026, the name of the AI tool used for the independent check was replaced with general words. No rule or number changed.

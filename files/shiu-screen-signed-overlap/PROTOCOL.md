# Protocol: signed overlap — synapse geometry plus the sign of the type's transmitter — against the Shiu et al. screen

*Task Q-083c (in our task queue). Written 2026-12-08, before any signed score was computed and before any metric
that involves the sign and the screen's labels. The git commit that adds this file is the timestamp. What was looked
at before is in section 2. Changes after the commit are listed at the end with a date and a reason.*

## 0. What is being checked, and why this is not an independent test

Q-083b (protocol `921f4e5`, results `94cf219`) found that the share of a type's output synapses within 5 µm of other
neurons' synapses onto MN9 (O_frac_5) ranks the 106-type screen of Shiu et al. (2024) above chance (AUROC 0.78), with
low average precision (0.27, model 0.72). **After seeing those results**, we noticed that 6 of the 9 negative types
among the 11 with the highest overlap make inhibitory direct connections onto MN9 (negative P1 of Q-032). That
suggested the hypothesis tested here: **geometry plus the sign of the type's transmitter — the one ingredient of the
model that is not wiring and not a parameter — ranks the screen better than geometry alone, and perhaps as well as
the model.**

The hypothesis was suggested by the same 106 types and labels it is tested on. A rise of AP over unsigned overlap is
therefore expected in part by construction (the inhibitory negatives that pushed AP down will receive negative
scores) and is **weak evidence**; the write-up says so. The informative comparison is the other one: where signed
overlap stands against the model (section 5, part B), which the post-hoc observation does not settle. A real test of
the hypothesis needs a second screen; none is available (Q-032, Q-043).

## 1. Inputs

| File | Source | Identity |
|---|---|---|
| `../q-083b-shiu-screen-overlap/data/synapses_subset.csv.gz` | Q-083b (FlyWire 783 synapse subset) | SHA-256 in its `.sha256`, checked |
| ID map 630 → 783 | Q-083b `ids.py` (annotation tables of Q-083) | as in Q-083b |
| `2023_03_23_connectivity_630_final.parquet` | Shiu et al. model repository (Q-032 input; commit `91bdd1e7`), column `Excitatory` (+1/−1 per presynaptic neuron) | SHA-256 `94db8c65…57b3` (Q-032 `data/input_hashes.txt`), checked by `signs.py` |
| FlyWire 630 annotation table, column `top_nt` | Q-083 input (flywire_annotations v1.1.0) | as in Q-083 |
| `data/neuron_sign.csv` | written by `signs.py` from the two above: per screened neuron, model sign, `top_nt`, sign from `top_nt` | committed |
| `results/overlap_by_type.csv` of Q-083b | O_frac_5 per type | as committed in `94cf219` |
| Q-032 tables | types, labels, model score, P1, P2 | as committed |

**Sign source (fixed here).** Primary: **the model's own sign** (`Excitatory` of the model's connectivity file),
which the model derives from transmitter predictions (Eckstein et al. 2024): it is the sign the model actually uses,
so signed overlap differs from the model only in replacing wiring and dynamics with geometry. Secondary: the sign
from `top_nt` of the 630 annotation table (GABA and glutamate −1, any other transmitter +1). A merged 783 neuron
(Q-083b: `gnome`/`OinkT`, `weaver`) takes the sign of the type's own 630 part(s); 0 if they disagree.

## 2. What was looked at before this commit

- Q-083b's results in full (all per-type overlap scores, metrics, the post-hoc top-11 observation, `posthoc.json`),
  and Q-032's labels, model scores, P1 and P2. P1's sign already reflects the model's sign for the 22 types with a
  direct connection onto MN9.
- `data/neuron_sign.csv`: all 369 screened neurons have a model sign; model sign and `top_nt` sign agree for 363
  (206 both +1, 157 both −1) and disagree for 6. By model sign, 49 types are all +1, 48 all −1, 9 mixed (counts only;
  not crossed with the labels).
- No signed score, and no metric of the sign alone against the labels, was computed.

## 3. Predictors

Per type T, per neuron n of T (783 ID): output sites and their exclusion exactly as in Q-083b (links onto MN9
removed; sites within 1 µm of any of T's links onto MN9 removed); the MN9 reference points as in Q-083b
(leave-type-out); k_n = sites of n with the nearest reference point within 5 µm; N_n = sites of n; s_n = sign.

- **S_frac_5 (primary):** Σ_n s_n k_n / Σ_n N_n (0 if T has no site). Range −1 to +1; with all signs +1 it equals
  O_frac_5 of Q-083b (checked, section 6).
- Secondary: **S_frac_5_nt** (sign from `top_nt`), **S_count_5** (Σ_n s_n k_n), **S_gauss_5** (signed Gaussian
  overlap, σ = 5 µm, as Q-083b's O_gauss_5 with each site weighted by its neuron's sign).

Direction fixed: higher = more likely to extend the proboscis.

## 4. Metrics and uncertainty

Q-032's `metrics.py` unchanged: AP (ties as one threshold), AUROC (ties ½), precision among top 11; paired stratified
bootstrap, 10,000 replicates, seed 20261211 (the same draws as Q-032, Q-083, Q-083b); 95% percentile intervals.
Paired comparisons for S_frac_5 and each secondary: model − S, P2 − S, S − chance, **S − O_frac_5** (Q-083b's
unsigned overlap).

## 5. Rules (primary predictor S_frac_5)

**Part A — the hypothesis (sign adds to geometry), on AP** (the metric on which unsigned overlap fell short):
- *supported* if the lower bound of the interval of AP(S_frac_5) − AP(O_frac_5) is above 0;
- *contradicted* if its upper bound is below 0;
- *not shown* otherwise.
The AUROC difference is reported alongside, without a rule. Whatever the outcome, the text states that the
hypothesis came from the same data (section 0).

**Part B — signed overlap against the model** (first rule that holds), as in Q-083 and Q-083b:
1. "Signed overlap ranks the screen no worse than the model" — for both AP and AUROC the upper bound of the interval
   of model − S_frac_5 is below +0.10.
2. "The model ranks the screen better than signed overlap" — for both metrics the lower bound is above 0.
3. "Signed overlap ranks above chance; the model is not distinguishable from it" — the AUROC interval of
   S_frac_5 − chance lies above 0.
4. "Not distinguishable on this sample".

Reading, fixed in advance: under B1, the model's ranking of this screen is largely what geometry plus the
transmitter sign give, and "the model predicted the screen" needs that caveat on the page; under B2, the model does
something that geometry plus sign do not (wiring, dynamics), on this screen; under B3 and B4, the screen cannot tell
the two apart.

## 6. Descriptive

1. Check: the all-positive version computed by this code against Q-083b's O_frac_5 (largest absolute difference).
2. Spearman of S_frac_5 with the model, P1, P2.
3. The 11 types with the highest S_frac_5 and how many are positive; S_frac_5 of the 14 positives; positive types
   whose neurons are all inhibitory by the model's sign (geometry plus sign can only rank them low).
4. Number of neurons whose two signs disagree.
5. Sensitivity: the 103 types without merged neurons (point metrics, the primary's bootstrap, both parts).

## 7. What this does not show (goes into the text)

- The hypothesis came from the same data; a rise in AP is partly built in. Only a second screen would test it.
- The sign is the model's own ingredient (from transmitter predictions); signed overlap is not free of the model's
  assumptions, only of its wiring and dynamics.
- Sign of the transmitter is not sign of the effect on MN9 (glutamate can excite; receptors decide; a two-step path
  through an inhibitory neuron flips the sign).
- Nearness of synapses is not connection; the reference points are other neurons' synapses onto MN9.
- One screen, 14 positives, wide intervals; ranking within one region.

## 8. Independent check

One compact independent pass after 2026-12-10 07:37 UTC, together with Q-083b: recompute S_frac_5 and the point metrics
with its own code; check the text. Recorded in the check's records in our working repository and our fact-check log.

## 9. Output

A paragraph and a table row added to the Q-083b subsection on `/articles/shiu-screen-results/`; numbers in the SS-0006
note and the result object of Q-083b; files in the published bundle.

## Changes after the commit

- 2026-12-08, after the run (protocol commit `cff2f37`; run log `run.log`). No rule, constant or quantity changed.
  Part A: *supported* — AP(S_frac_5) − AP(O_frac_5) = +0.28 (interval +0.06 to +0.48); AUROC −0.02 (−0.20 to
  +0.14). Part B: rule 3 — model − S_frac_5: AP +0.17 (−0.01 to +0.33), AUROC +0.09 (+0.03 to +0.16); S_frac_5 −
  chance: AUROC +0.26 (+0.07 to +0.42). Rule 2 failed only on AP, whose interval reaches −0.006. The secondary
  variants and the sensitivity run give the same outcome for both parts. Check of section 6, item 1: largest
  difference between the all-positive version and Q-083b's O_frac_5 is 5 × 10⁻⁷.
- 2026-12-09, after the independent check: the ID error of Q-083b (`../q-083b-shiu-screen-overlap/PROTOCOL.md`,
  changes, 2026-12-09) also affected this analysis, which uses Q-083b's mapping and synapse subset. Rerun on the
  corrected subset: S_frac_5 AP 0.5490 → 0.5488, AUROC 0.7609 → 0.7601 (the independent check's values: 0.5488, 0.7601).
  Both parts give the same outcome as before (part A supported; part B rule 3); intervals: model − S_frac_5 AP +0.17
  (−0.01 to +0.33), AUROC +0.09 (+0.03 to +0.16). No merged neurons exist, so the sign rule for merged neurons of
  section 3 is not used, and the sensitivity run of section 6 (103 types) is kept as fixed but no longer concerns merges.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

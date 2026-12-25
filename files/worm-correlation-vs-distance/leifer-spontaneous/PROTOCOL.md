# Protocol: the Fig. 5A pipeline of the Flavell lab on the spontaneous recordings of the Leifer lab, within distance strata (*C. elegans*)

*Task Q-084c (in our task queue). Written 2026-12-09, before any correlation of the Leifer recordings was computed under these rules. The git commit that adds this file is the timestamp. Before writing it we computed only design-level counts (`python3 analysis.py --design`: which labels map to which classes, how many rows and connected rows, the distance quantiles; no trace value is read for them). Changes after the commit are listed at the end with a date and a reason.*

## 0. Why

Q-084b reproduced Fig. 5A of Atanas, Kim et al. (*Cell* 2023, Flavell lab) exactly and found that connected vs unconnected neuron pairs keep almost all of their difference in |r̄| within 20 strata of distance between class centroids (AUC 0.567 raw, 0.561 within strata; verdict 1a, about 90% retained). Our checks on the data of the Leifer lab (Randi et al. 2023: Q-030, Q-037, Q-077 on the signal propagation atlas; Q-075 on spontaneous activity) found distance carrying most of what had been credited to wiring. Those checks used other quantities (responses to stimulation, signed correlations predicted by kernels) and other statistics. **Question:** with the Flavell pipeline unchanged, do the Leifer lab's spontaneous recordings behave like the Flavell recordings (the earlier contrast lies in method or question) or does distance account for the connected/unconnected difference there (the contrast lies in the data)?

**Known before this protocol** (disclosed): from Q-075, on the same two recordings, signed spontaneous correlations S over 2,418 neuron pairs correlate with a cross-validated distance spline at r = 0.23 (0.12 to 0.35) and with symmetrised synapse counts at r = 0.03. No |r̄| per class pair, no AUC and no grouping by the Witvliet edges below has been computed on these recordings.

## 1. Inputs (pinned, SHA-256 checked, not redistributed)

- **Spontaneous activity (Leifer lab):** the two recordings of Randi et al. 2023, Fig. 6, as in Q-075: OSF doi:10.17605/OSF.IO/E2SYT, `spont_data_fig6.zip` (`730dc2c6…0bbb`; processed traces, primary) and `spont_data_fig6_raw.zip` (`3bee8f75…d26b`; raw traces, secondary). 1,200 and 1,270 volumes at 2 per second, 87 and 94 traces; immobilised animals, no stimulation. No licence stated: no value computed from them is redistributed beyond the summary statistics in `results/`.
- **Everything else from Q-084 and Q-084b, unchanged:** Witvliet datasets 7 and 8 and table S1, the NeuroPAL reference table, the Skuhersky atlas (`../q-084-worm-correlation-vs-distance/inputs/`); the authors' class lists `classes_2023.json` and, for the comparison runs, the 40 Flavell recordings (`../q-084b-worm-correlation-2023-files/inputs/`). The code of Q-084b (`data.py`, `stats.py`, `analysis.py`) is imported, not copied.

## 2. The pipeline, applied to the Leifer recordings

Exactly Q-084b section 3 with change 1, except where the Leifer files force a choice (marked **L**):

- **L1 labels.** A Leifer label is used if, after stripping, upper-casing and zero-padding a one-digit number (VB2 → VB02), it is a neuron of the NeuroPAL reference table. The files carry no label confidence and no registration score, so there is no confidence filter. A name that occurs more than once in one recording is dropped there (the authors' `match_roi` keeps one ROI per label; which of two ROIs is right is unknown). D/V for every class, including SIA and SMB, comes from the label (as in the declared second attempt of Q-084b: the Leifer files have no head-curvature tuning).
- Classes: `list_class_dv_ordered` (L/R kept for SAAD, IL1, IL2, ASE) and only the 94 classes with a hierarchical-model fit (primary).
- **L2 time.** Per recording, the whole recording (the Flavell recordings use the 1,600 or 770 time points of their protocol).
- Per recording: Pearson correlation of every two used traces; mean over neuron pairs of a class pair (the diagonal included for a class with itself); mean over the recordings in which both classes occur; absolute value → |r̄|.
- Edges: Witvliet 7 + 8 summed, > 2 synapses; electrical in both directions.
- **Rows** (Q-084b section 4): ordered pairs of connectome neurons of different classes whose classes occur together in at least one recording. Groups **any** (primary), **chem**, **elec**, each against **none**. d = distance between class centroids in the Skuhersky atlas; 20 equal-count strata.
- Quantities as in Q-084b: A (raw AUC), S (AUC within strata, pooled), A − S, share (S − 0.5)/(A − 0.5), ρ_raw, ρ_partial (5-knot spline of d).

Design-level counts (no correlation): recording 0: 53 labelled traces in 38 fitted classes; recording 1: 34 in 25; 41 classes and 78 connectome neurons in rows; **4,970 rows: any 416, chem 374, elec 44, none 4,554**; d 1.2 to 68.7 µm, median 17.3 µm.

## 3. Uncertainty: class bootstrap (L3)

Two recordings cannot be resampled. 95% percentile intervals come from resampling the 41 classes of the rows with replacement (2,000 resamples, `numpy.random.default_rng(20261208)`); a row enters with weight mult(class a) × mult(class b) (by repetition); |r̄|, strata and knots are fixed on the full data. This interval reflects which neurons were labelled, not animal-to-animal variation; it is not comparable to the animal-bootstrap intervals of Q-084b. For a like-for-like comparison every Flavell number in this task is recomputed with the same class bootstrap.

## 4. Runs

**Code check (first; decides nothing but is reported).** Our wrapper on the full Flavell data of Q-084b reproduces Q-084b's point estimates of A and S for group any (primary) to 10⁻⁹. If it does not, we stop and look for the bug before any Leifer number is read.

**Primary.** *L-primary:* Leifer recordings, rules of section 2. *F-matched:* the 40 Flavell recordings restricted to the same 41 classes, same rules, same class bootstrap with the same draws (the class sets are identical, so the resamples are paired). Paired differences Leifer − Flavell of A, S and A − S with their intervals.

**Secondary** (reported, do not change the verdict): L without the fitted-class filter (all classes); L on raw traces; L with distance between the two neurons instead of class centroids; L with 10 strata; L recording 0 alone; F-matched with two recordings: 200 random pairs of the 21 Flavell baseline recordings (`default_rng(20261208)`), same classes, point estimates only — median and 2.5–97.5 percentiles of A, S and A − S (how much two recordings alone move these numbers).

## 5. Verdict rules (first rule that holds; "above zero" = lower bound of the 95% class-bootstrap interval > 0)

**V1 — Leifer primary, group any:** the rules of Q-084b section 5: **1a** S − 0.5 and A − S above zero; **1b** S − 0.5 above zero only; **2** A − 0.5 and A − S above zero, S − 0.5 not; **3** otherwise. The same for chem and elec (descriptive) and for F-matched.

**V2 — data or method** (group any):
- **"Data":** L-primary verdict 2 and F-matched verdict 1a or 1b → with the same pipeline and the same classes, in the Leifer recordings distance accounts for the connected/unconnected difference and in the Flavell recordings it does not; the contrast between our earlier Leifer checks and Q-084b is at least partly in the recordings.
- **"Method":** L-primary verdict 1a or 1b → with the Flavell pipeline the Leifer recordings show a difference that survives distance, as the Flavell recordings do; the contrast lies in the quantity or the statistic of the earlier checks, not in the recordings.
- **"Not distinguishable":** otherwise (in particular L-primary verdict 3: two recordings do not show a difference either way).
- Added sentence, independent of V2: if the lower bound of the paired difference (A − S)_Leifer − (A − S)_Flavell is above zero, "distance accounts for more of the difference in the Leifer recordings than in the Flavell recordings with the same classes"; if the upper bound is below zero, the reverse; otherwise nothing is said about the size.

## 6. Kill criteria

(a) The code check fails and the bug is not found within one hour → stop, one line. (b) Fewer than 100 rows in group any or a stratum without a none row → verdict 3 by construction, said so (the counts above already satisfy this). (c) Nothing is run during the Q-030b window (2026-12-11 20:00 – 12-14 20:00 UTC); cap 0.5 working day, $0, light CPU (`nice`).

## 7. What this cannot show

Two immobilised recordings against 40 freely moving ones; the interval of section 3 is over neurons, not animals; labels without confidence; positions from an atlas; optical mixing of neighbouring cells not separated; correlation, not causation. A "method" outcome does not say which earlier choice (responses vs spontaneous correlations, signed vs absolute, neuron pairs vs class pairs, AUC vs Pearson) makes the difference.

## Changes after the commit

- 2026-12-09, after the run (`run.log`, 21:18–21:21 UTC on 8 December by the laptop clock). No change of rule. Code check passed (A 0.56731, S 0.56054 for Q-084b, equal to 10⁻⁹). Class sets of L-primary and F-matched identical (41 classes), so the bootstrap is paired.
- **Outcome.** V1, L-primary, group any: **verdict 3** — A 0.520 (0.419 to 0.630), S 0.499 (0.383 to 0.621), A − S 0.021 (−0.047 to 0.088). chem and elec: 3. Every secondary run: 3. F-matched with the class bootstrap: also 3 (A 0.624, 0.508 to 0.723; S 0.611, 0.488 to 0.714; A − S 0.012, −0.038 to 0.068). Paired L − F: A −0.104 (−0.243 to 0.058), S −0.112 (−0.260 to 0.062), A − S 0.009 (−0.069 to 0.089). **V2: "not distinguishable"**; no size sentence (the paired interval of A − S covers zero).
- Reading notes (descriptive, not verdicts): (i) the class bootstrap is wide — with these 41 classes even the 40 Flavell recordings do not clear its threshold, so the rule could only have given "method" or "data" with a much larger effect than either dataset shows. (ii) Point estimates: in the Leifer recordings there is almost no connected/unconnected difference to begin with (A 0.520), while |r̄| falls with distance among unconnected rows more steeply than in the Flavell recordings (Spearman −0.27 against −0.10 on the same classes). (iii) Two recordings alone: over 200 random pairs of Flavell baseline recordings on the same classes, A has median 0.585 and 2.5–97.5 percentiles 0.533–0.629; the Leifer value 0.520 lies below that range. This compares a point estimate with a subsampling range and is not one of the pre-registered rules. (iv) The share (S − 0.5)/(A − 0.5) is not interpretable when A is near 0.5 (intervals −8 to +10); it is reported only because the table format fixes it.
- 2026-12-09, after the independent check. Rule L1 as implemented zero-pads every one-digit name, so the valid reference names `I3` and `M1` become `I03` and `M01` and are dropped (two labels per recording). The independent check checked that restoring them adds no connectome row: the 41 classes and both primary AUCs are unchanged, so the code is left as run and the effect is disclosed here. Wording: the class bootstrap shows variation under resampling the 41 observed classes (it does not model label errors or which classes went unlabelled); two animals give too little information for an animal-bootstrap interval. The matched Flavell raw AUC interval (0.508–0.723) excludes 0.5; its within-strata interval includes it.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

# Protocol: the path operator of Sale & Richardson against distance between cell bodies (*C. elegans*)

*Task Q-077 (in our task queue). Written 2026-12-08, before any AUC, response rate or other quantity that involves the response labels was computed. The git commit that adds this file is the timestamp. What was looked at before the commit is listed in section 2. Changes after the commit are listed at the end with a date and a reason.*

## 0. What is being checked

Sale & Richardson, "Connectome structure constrains neural activity across scales", bioRxiv 10.64898/2026.11.03.762695 (v1, 4 November 2026), predict the signal-propagation atlas of Randi et al. (*Nature* 2023) from the connectome of Cook et al. (2019) with no fitted parameters. Over 28,989 observed ordered pairs (stimulated neuron → responding neuron) with 1,098 detected responses, direct synaptic weight gives AUC 0.562 and the path operator R = (I − αA/ρ)⁻¹ − I with α = 0.1 gives 0.637 (0.603 over the 26,537 pairs with no direct synapse). The paper then coarse-grains the connectome to 119 cell classes and to about nine groups without detectable loss of this prediction.

Neurons whose cell bodies lie close together are more often connected, share more partners, and in an imaging experiment are more easily confused optically. Our earlier pages on the same atlas (Q-030, Q-037: `/articles/worm-wiring-or-proximity/`, `/articles/worm-contact-or-distance/`) found that distance carries most of what had been credited to wiring and to membrane contact. Two questions:

1. What AUC does distance between cell bodies alone give on the same 28,989 pairs?
2. What is left of the path operator within intervals of distance, and after adjusting for distance?

We check the predictive half of the paper's coarse-graining conclusion only ("what the operator predicts"), not its structural half.

## 1. Inputs (pinned; `inputs.py` downloads them and checks SHA-256)

| File | Source | SHA-256 |
|---|---|---|
| `herm_full_edgelist.csv` | Cook et al. 2019 adult hermaphrodite, copy in OpenWorm ConnectomeToolbox, commit `ffe5702` | `142693f1…c0ca` |
| `randi_funconn_wildty.json` | detected wild-type responses, API of funconn.princeton.edu (1,131 rows) | `c2b3668d…0e1e` |
| `cells.json` | cell table of the same API (cell classes) | `377450f6…2b10` |
| `exported_data.tar.gz` | per-recording exports of Randi et al., OSF 10.17605/OSF.IO/E2SYT (113 wild-type recordings) | `d6e7b3d9…e836` |
| `atlas.csv` | Skuhersky et al. 2022 atlas of neuron positions, github.com/bluevex/elegans-atlas commit `65967d8` (as in Q-030) | `bb45477c…49d7` |
| `openworm_soma.csv` | derived: proximal point of the soma segment of each cell file in github.com/openworm/CElegansNeuroML, commit `b36380a` | `7251eb8b…448d` |

Full hashes are in `inputs.py`. The first four equal the hashes in `data_manifest.sha256` of the authors' repository (https://github.com/cartersale/celegans_connectome_scale, commit `5c6f1bc`, 18 November 2026), so the inputs are byte-identical to theirs. That repository has no licence file: we read it, do not copy from it, and wrote our own code from the paper's Methods.

## 2. What was looked at before this commit

- The full text of the preprint (main text and Methods through the reference list; the tail of the reference list was cut by the reader and not needed), the supplementary PDF (text extraction; sections on observation count, *unc-31*, grouping methods and naming rule read in full, the rest searched for "distance", "soma", "spatial", "proximity"), and the authors' repository at commit `5c6f1bc` (README, the library modules for the worm, `fig1b_roc.py`, `unc31_trial_model.py`; all scripts searched for the same words).
- Design-level counts that do not involve response labels: 302 nodes, 29,239 synaptic contacts, 119 cell classes; 28,989 observed ordered pairs, 26,537 of them with no direct synapse, 191 stimulated neurons in 95 cell classes. These equal the paper's numbers.
- Coordinates: all 300 neurons have a position in both sources, so every observed pair has a distance. Pairs per distance interval (Skuhersky atlas): < 10 µm 2,384; 10–15 µm 3,304; ≥ 15 µm 23,301 (≥ 25 µm 15,822). With OpenWorm positions: 4,033; 5,110; 19,846. Spearman correlation of the two distance sets over the observed pairs: 0.91.
- 2,106 observed pairs (7%) have an atlas distance above 500 µm: 22 neurons whose cell bodies are in the tail appear among the labels of these head recordings. No pair lies between 200 and 500 µm. A head-only sensitivity run is therefore fixed below.

**Kill criterion (a) — decision before the run.** The task is dropped if the paper, its supplement or its repository already has a distance baseline for the main comparison. They do not:
- The spatial control in the main text concerns partitions (k-means clusters of soma position), not distance as a predictor. Table S13 reports that the path operator averaged within nine spatial clusters loses 22% of signal-propagation performance (not detectable until k = 8) — close in spirit, and cited on our page, but it is not the AUC of distance and not the operator within distance intervals.
- `scripts/unc31_trial_model.py` and Supplementary Table S8 fit a per-stimulation model of a response rebuilt from raw traces (not the released detections) on the path operator, log soma distance, a direct-synapse indicator and their interactions with genotype. The supplement reports the genotype interactions only; neither the coefficient of distance nor that of the path operator given distance is in the text, and the results folder is not in the repository.

Decided by the worker (internal questions delegated): criterion (a) is not met; both items are named on the page as the nearest prior analysis. Precedent: Q-035, Q-046, Q-060 (our decision log), where a partial earlier treatment did not replace the systematic one.

## 3. Step 1 — reproduction (tolerance fixed before the run)

Own code (`data.py`, `stats.py`), following the paper's Methods:

- Nodes: names in the edge list that are neurons (upper-case initial) plus the two muscles `anal` and `sph`; names normalised (`AS01` → `AS1`). A[s, r] = chemical plus electrical entries from s to r, summed as listed.
- Observed pairs: O[s, r] = number of stimulations of s in recordings in which r was identified, labels kept only when they match a node; observed = O > 0. Response label y = 1 if (s, r) is in the released list.
- AUC: probability that a responding pair outranks a non-responding pair, ties one half.

**Reproduced** if all three hold within ± 0.01: AUC of direct weight 0.562; of the path operator 0.637; of the path operator over pairs with A[s, r] = 0: 0.603. The counts 1,098 responses and 874 responses among unsynapsed pairs are reported next to the paper's. If any of the three is outside the tolerance, kill criterion (b) applies: the discrepancy is published in one line and no new rows are computed.

For the secondary analysis the class-level operator (path operator built on the 119-class quotient matrix, normalised by the quotient's own spectral radius) is reproduced against the paper's Table S1: 0.638 (all pairs) and 0.605 (unsynapsed), same tolerance; if it is not reproduced, the secondary analysis is dropped and that is said.

## 4. Step 2 — new rows

**Distance.** d(s, r) = Euclidean distance between the positions of the two cell bodies in the Skuhersky atlas (primary; the atlas used in Q-030). As a predictor the score is −d. These are atlas positions, not positions in the recorded animals.

**Zones** (fixed in Q-030, from R. Ravi's claim, not chosen here): near < 10 µm; mid 10–15 µm; far ≥ 15 µm.

**Fine distance strata.** 20 equal-count quantile bins of d over the 28,989 pairs, additionally cut at 10 and 15 µm so that no stratum straddles a zone.

**Quantities.**

- Q1. AUC(−d) over all pairs and over unsynapsed pairs. D1 = AUC(R) − AUC(−d) over all pairs.
- Q2a. Per zone: number of pairs and responses; AUC(R), AUC(direct weight), AUC(−d); and the *distance-stratified* AUC of R, S = the fraction of (responding, non-responding) pairs taken within the same fine stratum that R orders correctly — the paper's own device for observation count (its Table S1, "within exact counts"), applied to distance. S_all pools all strata; S_near, S_mid, S_far pool the strata of one zone. The same for unsynapsed pairs.
- Q2b. Logistic regression of the response label, cross-validated over stimulated neurons: the 95 cell classes of stimulated neurons are dealt into 5 folds (`default_rng(20261208)`), all pairs of a class in one fold. Models: **M_d** — cubic B-spline of log(1 + d), 6 knots at training-fold quantiles, linear extrapolation; **M_p** — normal scores of the rank of R; **M_dp** — both. Columns standardised on the training fold; effectively unpenalised (C = 10⁶). AUC is computed on the pooled out-of-fold predictions. INC = AUC(M_dp) − AUC(M_d) is the gain from adding the path operator to distance; AUC(M_dp) − AUC(M_p) the gain from adding distance to the path operator.

**Uncertainty.** 95% percentile intervals from a cluster bootstrap over the 95 cell classes of stimulated neurons (the paper's unit), 2,000 resamples, `default_rng(20261208)`; differences are computed within each resample. For Q2b the bootstrap resamples the out-of-fold predictions and does not refit the models (the interval is conditional on the fitted folds; stated on the page).

## 5. Verdict (first rule that holds)

Let s_near = S_near − 0.5, s_far = S_far − 0.5 (all pairs). "Above zero" means the whole 95% interval is above zero.

1. **"Distance does no worse than the path operator"** — D1 is not above zero and INC is not above zero.
2. **"The path operator adds only for nearby pairs"** — s_near is above zero, s_far is not, and s_near − s_far is above zero.
3. **"The path operator adds for distant pairs too"** — s_far is above zero.
4. **"Not distinguishable on these data"** — otherwise.

The answer to question 1 (which of the two predictors is better alone: D1 and its interval) is reported next to the verdict whatever it is.

## 6. Secondary (reported, no verdict attached; all fixed here)

1. Positions from the OpenWorm NeuroML cell files instead of the Skuhersky atlas (the paper's own source of soma positions): Q1, Q2a, Q2b.
2. Head only: pairs with atlas distance ≤ 200 µm (drops the pairs that involve a tail neuron).
3. Far = ≥ 25 µm; 50 fine strata instead of 20.
4. Observation count: AUC(−d) and AUC(R) within exact observation counts (as in the paper's Table S1); the models of Q2b with log O added to both sides (M_do, M_dop); Spearman correlation of d with O.
5. The class-level operator at 119 cell classes in place of R (after its reproduction, section 3): AUC, S per zone, INC. Declared descriptive in the task.
6. Response rate per zone and per fine stratum (the raw dependence of detection on distance).
7. If the verdict is rule 3 or 4: the smallest far-zone effect the data could have resolved is read off the interval of s_far and stated.

## 7. What this does not show (goes on the page)

- Distance is not a mechanism. A response that falls off with distance can come from wiring that falls off with distance, from extrasynaptic signalling, or from optical mixing of the signals of neighbouring cell bodies; this calculation does not separate them.
- Distances come from an atlas, not from the recorded animals (Q-038 is the task that would change that).
- The paper's coarse-graining conclusion is checked only in its predictive part. Nothing here bears on structural loss, on activity correlations, on the developmental and *Drosophila* results.
- The released detections depend on how often a pair was stimulated (the paper's own caveat); item 4 of section 6 reports it but does not remove it.

## 8. Independent check

Before publication the independent check recomputes the headline numbers (the three reproduced AUCs, AUC(−d), S per zone) with its own code from the text of this protocol, and checks the page text. The check is recorded in the check's records in our working repository and our fact-check log.

## Changes after the commit

- 2026-12-08, after the run. Section 0 gave the address of our contact page as `/articles/worm-contact-or-distance/`; it is `/articles/worm-contact-vs-distance/`. Corrected here, not in the text above.
- 2026-12-08, before the first complete run. The first run of `analysis.py` computed the six bootstrap runs one after another and was stopped after ten minutes, when only the reproduction table (section 3) had been written and none of the new rows had been seen. The runs were then moved to parallel processes. Each run seeds its own generator, so the numbers do not depend on this. No rule, constant or quantity changed.
- 2026-12-08, after the run. A reading note, not a change of rule. Rule 1 of section 5 held (D1 = −0.129, interval −0.162 to −0.095; INC = +0.006, −0.002 to +0.013), so the verdict is "distance does no worse than the path operator". The quantities of rules 2 and 3 are reported all the same: s_far = +0.048 (+0.011 to +0.084) is above zero. Because rule 1 comes first, the label does not say that the operator carries nothing beyond distance, and the page says so next to the verdict.
- 2026-12-08, after the run. Section 6, item 7 does not apply (the verdict is rule 1).
- 2026-12-08, after the independent check. Two descriptions in the text above are imprecise and are corrected here, not above. (i) Section 2 says that in Table S13 the path operator is "averaged within nine spatial clusters". Table S13 builds the operator on the grouped connectome (the class-level operator of the paper's Methods 4.7) and reports the loss as a fraction of performance above chance. (ii) Section 2 and item 2 of section 6 describe the ≤ 200 µm run as dropping "the pairs that involve a tail neuron". 2,396 observed pairs involve one of the 22 tail neurons; the cut-off removes 2,106 of them and keeps the 290 pairs of two tail neurons. The run is as fixed (distance ≤ 200 µm); only its description changes. Also: with the cut at 10 and 15 µm the 20 quantile bands become 22 strata, and the 50 become 52.
- 2026-12-08, after the run. Two quantities not listed in section 6 are reported as description: the rank correlation of distance with the path operator (−0.29) and the share of pairs with a direct synapse per fine stratum (`results/strata.csv`).

---

## Addendum A — distance-preserving surrogate connectomes (written 8 December 2026, after the page was published, before any surrogate statistic was computed)

### A0. Question

The published result compares the path operator with distance as two predictors. This addendum asks a
different question of the same data: **how much of the path operator's prediction needs the actual wiring
diagram, and how much would any wiring diagram with the same dependence on distance give?** The operator is
recomputed on random connectomes that keep the relation between connection and cell-body distance and
nothing else of who connects to whom, and the real connectome is compared with them.

### A1. What was looked at before this addendum

All results of the main protocol (published). For the surrogates: the generators were timed once on the
real connectome with seed 1 (20 and 50 bands), printing only the number of connections (5,039 movable),
accepted swaps, the share of connections moved (0.87 with 20 bands, 0.74 with 50; 0.99 without the band
condition) and the number of connections per band. No AUC or any other statistic involving the responses
was computed on a surrogate before this commit.

### A2. Surrogates

A is the 302-node matrix of the main protocol (chemical synapses plus gap-junction entries). A cell (i, j)
is *movable* if i ≠ j and both neurons have a position (300 neurons; the two muscles have none). The
diagonal and the rows and columns of the two muscles are copied unchanged. Distance bands: 20 equal-count
quantile bands of cell-body distance (Skuhersky atlas) over the 89,700 movable cells.

- **S1, distance only.** Within each band the entries of A, zeros included, are permuted at random among
  the band's cells. Kept exactly: per band, the number of connections and their weights. Not kept: each
  neuron's number of connections, reciprocity, everything else.
- **S2, distance and degrees.** Directed edge swaps: connections a→b (weight u) and c→d (weight v), four
  distinct neurons, become a→d (u) and c→b (v) if neither exists and band(a,d) = band(a,b) and
  band(c,b) = band(c,d). Kept exactly: every neuron's number of outgoing and of incoming connections, its
  outgoing weights, and per band the number of connections and their weights. Pairs are proposed uniformly
  in batches of 200,000, screened against the state at the start of the batch, rechecked and applied one by
  one, until 5 × 5,039 swaps are accepted (or 400 batches).
- **S0, degrees only (reference, no verdict).** The same swaps without the band condition.

1,000 surrogates of each kind, each started from the real connectome, random generator seeded with
(20261209, run number, surrogate number). On each surrogate the operator R = (I − αS/ρ_S)⁻¹ − I, α = 0.1,
with the surrogate's own spectral radius.

### A3. Statistics (same 28,989 observed pairs, same responses, same 22 distance strata as the main result)

For the real connectome and each surrogate: (a) AUC of the path operator; (b) AUC of the path operator
within distance bands (stratified, as in the main result); descriptive: AUC of the direct weight, and the
Spearman correlation between the surrogate's operator and the real one over the observed pairs.
Per null: mean, 2.5th and 97.5th percentiles, minimum and maximum over the 1,000 surrogates; the one-sided
p = (1 + number of surrogates ≥ real) / 1,001; and "share" = (surrogate mean − 0.5) / (real − 0.5).

These ranges describe the surrogates with the recordings held fixed; they are not confidence intervals over
animals or stimulated neurons, and are reported next to (not instead of) the bootstrap intervals of the main table.

### A4. Verdict (first rule that holds; "above" = greater than the 97.5th percentile of the surrogates)

1. Real (a) not above S1 → **"a wiring diagram that keeps only the dependence on distance predicts as well as the real one"**.
2. Real (a) not above S2 → **"distance and the neurons' numbers of connections account for the operator's prediction"**.
3. Real (b) above S2 → **"the specific wiring adds to the prediction beyond distance and degrees"**.
4. Otherwise → **"the specific wiring raises the overall AUC but not the AUC within distance bands"**.

Whatever the verdict, the shares for S1 and S2 are reported for both (a) and (b).

### A5. Sensitivity (reported, no verdict): S1 and S2 built with 50 bands; S1 and S2 built from the OpenWorm
positions (20 bands). The statistics are always evaluated with the Skuhersky strata of the main result.

### A6. What this will not show

The surrogates treat A as a directed weighted matrix: gap junctions lose their symmetry, and reciprocity is
not preserved. Bands are finite: within a band the surrogates ignore distance (the 50-band run probes this).
Positions are those of an atlas, not of the recorded animals. A surrogate that predicts as well as the real
connectome does not show that wiring is irrelevant to the responses — only that this operator, scored
this way, does not use more of it than its dependence on distance. Kill criterion: none new; the result is
added to the same page whatever it is, with a row in /corrections/.

### A7. Check: one compact independent pass (numbers recomputed from this text with its own surrogate code, and the added text).

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. On 12 December the words "pass 1" were also removed from the entry of 8 December: it followed the first pass of the independent check. We did not note this here at the time. These edits did not change any rule, numerical result or conclusion. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

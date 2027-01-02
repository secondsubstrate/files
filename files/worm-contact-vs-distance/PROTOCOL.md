# Protocol: does membrane contact predict causal responses beyond cell-body distance? (*C. elegans*)

*Task Q-037 (in our task queue). Written 2026-12-07, before any response value was correlated with contact, distance or synapses. The git commit that adds this file is the timestamp. Before writing it we checked only design-level facts that do not involve response values: which model neurons appear in the two contact maps, and how many ordered pairs have a held-out response (non-NaN) and a known contact (numbers below). Changes after the commit are listed at the end with a date and a reason.*

## 0. What is being tested

R. Ravi, "Predicting causal signal flow in the C. elegans brain" (https://www.rohitravi.com/projects/neural-control, dated 21 September 2026, read 2026-12-07), states: "The anatomy result (nerve-ring membrane contact predicts the map beyond synapses and cell-body distance; synapses add nothing given contact) is a small effect, partial correlation 0.04, on two EM contact maps". The script and result file are named on the page but sit in a private repository (an earlier copy of the page linked a GitHub repository, `rohit-ravi2/neural-control`, which returns 404 on 2026-12-07; no archived copy found). The page gives no method beyond that sentence: we do not know the response map, the pair set, whether the correlation is rank or linear, or how distance was controlled.

Our Q-030 found that the connectome model's edge over a shuffled connectome is concentrated in pairs whose cell bodies are < 10–15 µm apart. If membrane contact carries information about causal responses beyond distance, part of what looks like "wiring" may be contact between processes.

Question: in the measured stimulus-triggered average maps (STAMs) of Creamer et al., is the area of membrane contact between two neurons' processes in the nerve ring associated with the response, after controlling for the distance between their cell bodies? And does a synaptic connection add anything once contact is known?

Novelty search (2026-12-07, Keenable): we found no published work with open code that relates pairwise membrane contact to the Randi et al. (2023) perturbation responses. Related but different: Brittin et al. 2021 and Moyle et al. 2021 (contact vs synapses, no perturbation data); Dvali et al. 2025 (connectome vs signal-propagation network topology, no contact); bioRxiv 10.64898/2026.10.29.762790 (number of contacts per neuron vs atlas in/out bias, neuron level, not pairs). Kill criterion (a) does not apply.

## 1. Inputs (pinned, downloaded by `inputs.py`, SHA-256 checked, not redistributed)

- **Responses (primary):** measured STAMs from Creamer, Leifer & Pillow, https://github.com/Nondairy-Creamer/Creamer_LDS_2026 at commit `bba43302d50a4947804d98b01779856e648237cc` (MIT), `data/measured_stams.pkl` (SHA-256 `e6562954…669a`), held-out `test` split, 154×154, entry [i, j] = response of neuron i when neuron j is stimulated (same as Q-030). Diagonal excluded.
- **Synapses:** the connectome mask of the published connectome-constrained model, `models/connectome_constrained.pkl` (`1d2dbb19…302d`), `param_props['mask']['dynamics_weights'][:, :154]`, entry [i, j] = connection j → i (same as Q-030).
- **Distance:** Euclidean distance between atlas soma positions, Skuhersky et al. 2022, `LowResAtlasWithHighResHeadsAndTails.csv` at commit `65967d8` (`bb45477c…49d7`), same as Q-030.
- **Contact:** Brittin, Cook, Hall, Emmons & Cohen, *Nature* 591:105 (2021), Zenodo doi:10.5281/zenodo.4383277, file `adjacency.tar.bz2` (SHA-256 `06b19d62…935a`), MIT-style licence. Two animals: L4 (series JSH) and adult (series N2U), originally imaged by White et al. 1986. Each `<area>` is one membrane contact between two segmented neurites in one EM section, in pixels; per the archive README, μm² = pixels × 4.5e-4. **Contact area of a pair** = sum over all sections and neurite instances of both orderings (cell1, cell2) and (cell2, cell1), × 4.5e-4 μm². Pairs that never touch have contact 0. Contact is undirected, so (i, j) and (j, i) get the same value.
- **Atlas check (secondary S6):** Randi et al. 2023 signal-propagation atlas as distributed in `wormneuroatlas` 0.0.7.3 (PyPI wheel `wormneuroatlas-0.0.7.3-py3-none-any.whl`, SHA-256 `16628903…1325`), file `data/funatlas.h5`, group `wt`, `dFF` (mean ΔF/F over trials, entry [i, j] = response of i to stimulation of j) and `occ1` (number of trials). 300 neuron IDs.

## 2. Neurons and pairs (fixed before analysis)

**Name mapping.** Model names are matched to Brittin names exactly, except zero-padded motor neurons (model `VB1` = Brittin `VB01`, `VB2` = `VB02`, and so on for DA/DB/DD/VA/VC/VD/AS). In the atlas check, `AWCON`/`AWCOF` are excluded (ON/OFF is not left/right) and other names are matched exactly or with zero padding.

**Neuron set.** Neurons present in *both* animals' contact files after mapping, minus the ten nodes Brittin et al. remove for their restricted (comparable) dataset: PVR, PVNL, HSNL, PVR., HSNR, SABD, VB02, PLNL, PLNR, PVNR (reference_graphs README, Note 2). The same set is used for both animals so their results are comparable. Design check: 126 of the 154 model neurons appear in both files by exact name; with the mapping `VB1`→`VB01` this is 127 (VB2 appears only in the adult and is in the excluded list). Not present (pharyngeal neurons and a few ventral-cord cells outside the reconstructed ring): AVG, DA1, DB1, DB2, DD1, I1L, I1R, I2L, I2R, I3, I4, I6, M1, M2L, M2R, M3L, M3R, M4, M5, MCL, MCR, MI, NSML, NSMR, SABVR, VA1, VB2.

**Pairs.** Ordered pairs (stimulated j, responding i), i ≠ j, both in the neuron set, with a non-NaN held-out test STAM. Design check before the mapping: 7,081 pairs, 94 stimulated neurons, of which 2,133 (L4) / 2,297 (adult) have contact > 0. Final counts are reported in `results/`.

## 3. Primary analysis (per animal, L4 and adult separately)

**Statistic: partial Spearman correlation ρ_partial(STAM, contact | distance).**
1. Over the analysis pairs, rank the response (test STAM, signed) and the contact area (average ranks for ties; many zeros). Ranks are computed once on the full pair set.
2. Regress each rank vector by ordinary least squares on X = [1, restricted cubic spline of distance (Harrell's basis, 5 knots at the 5th, 27.5th, 50th, 72.5th and 95th percentiles of distance over the analysis pairs; linear term plus 3 non-linear terms)].
3. ρ_partial = Pearson correlation of the two residual vectors.

**Uncertainty:** 95% percentile interval from a cluster bootstrap over stimulated neurons (columns): resample the stimulated neurons with replacement, take all their pairs, refit step 2 on the resample (knots and ranks fixed as on the full set), recompute ρ_partial. 2,000 resamples, `numpy.random.default_rng(20261207)` (same seed for every analysis). A pair-level bootstrap is not used (pairs sharing a stimulated neuron are not independent).

**Verdict on Ravi's claim "contact predicts the map beyond cell-body distance"** (checked in this order):
1. **Kill criterion (b):** if the interval half-width (hi − lo)/2 exceeds 0.1 in both animals, only a description of the data is published, with this caveat.
2. **Replicated:** the lower bound lo > 0 in both animals.
3. **Not replicated:** the interval contains 0 in both animals. If in addition hi < 0.04 in both animals, the page says an effect as large as Ravi's 0.04 is excluded.
4. **Opposite sign:** hi < 0 in both animals.
5. **Mixed:** anything else (e.g. one animal positive, the other not); both results are reported.

**Size tolerance:** Ravi's value is "consistent" with ours in an animal if 0.04 lies within our 95% interval for that animal. Reported for the primary statistic and for S1 (which controls for synapses too, as Ravi's sentence suggests).

## 4. Secondary analyses (reported with intervals, no verdict attached unless stated)

- **S1 — Ravi-matched controls:** the same partial correlation with X = [1, distance spline, synapse j→i (mask[i, j]), synapse i→j (mask[j, i])].
- **S2 — do synapses add anything given contact?** ρ_partial(STAM, synapse j→i | distance spline, rank of contact). Ravi: "synapses add nothing given contact". Read as: interval contains 0 → consistent with Ravi; lo > 0 → synapses add information beyond contact; reported per animal. For reference, the same without contact in X (synapse given distance only).
- **S3 — magnitude:** the primary statistic with |STAM| in place of the signed STAM (contact might relate to the size of a response of either sign).
- **S4 — by distance:** the primary statistic within near (< 10 µm), middle [10, 15) and far (≥ 15 µm) pairs (Q-030's intervals), with a 3-knot spline (10th, 50th, 90th percentiles within the subset).
- **S5 — training split:** the primary statistic with the train STAM as the response.
- **S6 — atlas check:** the primary statistic on the Randi et al. atlas (`wt` `dFF`, pairs with occ1 ≥ 1 and finite dFF, both neurons in the contact neuron set extended to all 300 atlas IDs under the same mapping, with atlas coordinates). These are the same recordings as the STAMs, summarised differently and over more neurons; this is a check of the estimator, not independent data.
- **S7 — any contact:** the primary statistic with a 0/1 indicator (contact > 0) instead of the area rank.
- **Descriptive:** Spearman correlation between contact and distance; fraction of pairs with contact > 0 in each Q-030 distance interval; agreement of the two animals' contact areas (Spearman over the analysis pairs).

## 5. What this cannot show

Contact comes from two animals (one L4, one adult) reconstructed from 1986 micrographs, not the recorded animals; only the nerve ring is covered, so contacts elsewhere are missing; distances are atlas positions, not per-animal; the responses themselves reproduce weakly between halves of the data; a rank partial correlation is an association, not a mechanism. A null result is published the same way as a positive one. We do not contact the authors or Ravi.

## Changes after the commit

- 2026-12-07, after the run, correction of a design statement in section 2 (the rule itself was applied as written): the model neuron SABD is present in both contact files and is also on Brittin's restricted-dataset list, so it is excluded too. The neuron set is therefore 126 model neurons (127 with VB1 → VB01, minus SABD), not 127, and the analysis has 7,136 pairs from 94 stimulated neurons, not the 7,081 counted before the name mapping. No other rule changed.
- 2026-12-07, after the independent check, notes that change no rule or number: (1) Section 0 says Ravi's page gives no method beyond one sentence. That is wrong: the page's expandable investigation log (step 9, dated 14 October 2026, tag "Geometry") says "Partial correlations of each with the causal map given the others, against a distance-preserving null and a degree-preserving rewiring of contact" and reports "Contact adds a small but real signal beyond distance and synapses (0.040, p = 0.003). Synapses add nothing once contact is known (−0.015)." It still does not say which response map, which pairs, or whether the correlation is rank or linear. The reviewer also reported an indexed copy of the repository README with further details; we could not retrieve it and do not rely on it. The repository and its code remain non-public, so kill criterion (a) still does not apply. Ravi's 0.040 controls synapses as well as distance, so S1, not the primary statistic, is the closer comparison; the page says so. (2) S5 was run on the primary pair frame, i.e. pairs with both a test and a train STAM (7,009), not on all pairs with a train STAM. (3) The neuron set has 126 eligible neurons; 120 of them occur in at least one analysed pair (94 stimulated). In S6, 173 are eligible and 158 occur (139 stimulated). `summary.json` now reports both counts. (4) The design count of 7,081 pairs in section 2 was a preliminary count with exact names, before the mapping and exclusions. (5) The micrographs were taken in the 1970s and described by White et al. (1986); "contact 0" means no recorded contact in the reconstructed volume.

## Addendum, 2026-12-08 (task Q-044): S8 — contact given distance and *weighted* synapses

*Written before any S8 number was computed; the git commit that adds this section is the timestamp. Before writing it we checked only facts that do not involve response values: the format of the synapse files, which of the 126 eligible neurons appear in them, and how many analysis pairs remain (below).*

**Why.** S1 controls synapses with the 0/1 connection mask of the Creamer et al. model. Ravi's page does not say which synapse measure he used; a count is the usual choice. A 0/1 control can leave part of the synapse signal in the contact term, because contact area and synapse number go together. S1 gave 0.007 (−0.021 to 0.035) for L4 and 0.010 (−0.019 to 0.0399) for the adult, so Ravi's 0.040 lay just above both upper bounds, in the adult by a margin in the fourth decimal. Question: does controlling the *number* of synapses change that reading?

**Inputs.** No new download. From the pinned `wormneuroatlas` 0.0.7.3 wheel (section 1; GPL-3.0-or-later): `data/aconnectome_witvliet_2020_7.csv` (SHA-256 `1370d2a7…4165`) and `data/aconnectome_witvliet_2020_8.csv` (`530a6d6b…2ce4`), the two adult nerve-ring connectomes of Witvliet et al., *Nature* 596:257 (2021), datasets 7 and 8. Each row is `pre, post, type (chemical | electrical), synapses (count)`. For the sensitivity check S8b also `aconnectome_white_1986_whole.csv` and `aconnectome_white_1986_L4.csv` from the same wheel (White et al. 1986 as distributed by the package; these are the animals the Brittin contact maps come from). Nothing from these files is redistributed by us.

**Synapse counts of an ordered pair (stimulated j, responding i), per dataset.** Chemical j→i: the count in the row (pre = j, post = i, chemical), 0 if there is no such row. Chemical i→j likewise. Electrical: the files list a junction in one direction only, so the count is the larger of the rows (j, i) and (i, j), 0 if neither exists — the package's own convention (`NeuroAtlas._get_aconnectome_witvliet`). The pair's value is the **mean over the datasets** (two for S8; four for S8b). Transformation: **log(1 + mean count)**.

**Pairs.** The primary pair frame (section 2), restricted to pairs whose two neurons both occur in every dataset used. Names are matched exactly. Design check: of the 126 eligible neurons only VB1 is absent (the Witvliet and White L4 files hold no ventral-cord motor neurons; in the White whole-animal file it is present), so the frame is 6,966 of the 7,136 pairs, 93 stimulated neurons, the same for S8, S8b and S8c. A neuron absent from a file is unobserved there, not unconnected, so its pairs are dropped rather than set to 0.

**Statistic.** As S1 (section 3): partial Spearman correlation of the held-out STAM with contact area, per animal, with X = [1, distance spline, log(1 + chemical j→i), log(1 + chemical i→j), log(1 + electrical)]. Spline: 5 knots at the same percentiles, computed on the S8 frame; ranks computed once on the S8 frame; the same cluster bootstrap (2,000 resamples of stimulated neurons, seed 20261207).

- **S8 (the answer):** Witvliet datasets 7 and 8.
- **S1 on the S8 frame:** S1 exactly as before (model mask, both directions) on the 6,966 pairs, so that S8 is compared with S1 on the same pairs.
- **S8b (sensitivity, no reading attached):** as S8 with the mean over all four datasets (Witvliet 7, 8, White whole, White L4).
- **S8c (sensitivity, no reading attached):** as S8 with 0/1 indicators (mean count > 0) in place of the log counts — separates the effect of weighting from the effect of a different connectome.

**Reading, fixed in advance (unrounded values; applied to S8 only).**
1. **Unchanged:** the interval contains 0 and hi < 0.04 in both animals. The weighted control gives the same reading as S1: Ravi's 0.040 lies above both upper bounds.
2. **0.04 not excluded:** the interval contains 0 in both animals and 0.04 lies within it in at least one. The page then says that whether 0.040 lies outside our interval depends on the synapse measure. (Given the fourth-decimal margin in S1, this would be a small change.)
3. **Contact adds beyond weighted synapses:** lo > 0 in both animals. Ravi's claim is supported in this variant.
4. **Mixed:** anything else; both animals are reported.

The pre-registered verdict of section 3 (primary test: "not replicated") is not changed by S8 under any outcome. The result is published whichever way it comes out. Limits as in section 5; in addition, the synapse counts come from two further animals (adult hermaphrodites imaged by Witvliet et al.), not from the animals of the contact maps or the recordings.

**After the run (2026-12-08).** No rule of the addendum changed. (1) Result: S8 gives 0.019 (−0.012 to 0.049) with the L4 map and 0.019 (−0.010 to 0.049) with the adult map; reading 2, "0.04 not excluded". S1 on the same 6,966 pairs: 0.009 (−0.019 to 0.038) and 0.009 (−0.018 to 0.039). S8b: 0.016 (−0.014 to 0.046) and 0.017 (−0.011 to 0.047). S8c: 0.010 (−0.019 to 0.040) and 0.010 (−0.018 to 0.040); unrounded, the L4 upper bound is 0.040004 and the adult one 0.039638. (2) **One analysis was added after these numbers were seen, and is labelled so wherever it appears: S8d** — as S8 with both the 0/1 indicators of S8c and the log counts of S8 in X. Reason: the count control left a larger contact term than the 0/1 control of the same connectomes (S8c), the opposite of what the "Why" paragraph expected. A linear term in log(1 + count) fits the step between "no synapse" and "any synapse" less well than a 0/1 term does, and that step is where contact and synapses overlap most (88% and 93% of pairs with any Witvliet synapse touch in the L4 and adult maps, 19% and 21% of pairs without one). S8d gives 0.013 (−0.018 to 0.042) and 0.013 (−0.016 to 0.042). It carries no reading. (3) The first full run was started while one of the new unit tests was failing. The failing test was a synthetic example whose expectation was wrong (a linear term in log count does not remove a rank association exactly); the example was rewritten, no analysis code changed between that run and the published one, and the numbers are identical. (4) The design check named VB1 as the only eligible neuron absent from the files; the run confirms it (`summary.json`, `neurons_dropped`). (5) Wording of the addendum's "Inputs": the White et al. files are not simply "the animals the Brittin contact maps come from". `white_1986_L4` is the L4 series (JSH), the animal of the L4 contact map; `white_1986_whole` is the whole-animal composite, which includes the adult series (N2U) together with other series. This affects only the description of S8b. (6) After the independent check (it recomputed the ten point estimates with its own code and found no difference): the sentence in (2) beginning "A linear term in log(1 + count)…" is our explanation, not a tested result. What the data show is the pattern within one source: with the Witvliet files contact gives 0.010 with presence indicators, 0.019 with log counts and 0.013 with both. The shares of touching pairs show that pairs with a recorded synapse touch more often; they do not measure how much of the change is due to the step from no synapse to any. The statement that Ravi's 0.040 lies above both upper bounds holds for S1 (the Creamer model mask); for S8c it is inside the L4 interval and outside the adult one.

## Addendum 2, 2026-12-08 (follow-up to Q-044): S9 — synapse *count* given distance and contact

*Written before any S9 number was computed; the git commit that adds this section is the timestamp. No new design check was needed: pairs, inputs and counts are those of the first addendum.*

**Why.** S2 tested Ravi's second sentence, "synapses add nothing once contact is known (−0.015)", with the 0/1 mask of the Creamer et al. model: 0.011 (−0.013 to 0.035) and 0.009 (−0.014 to 0.033). S9 repeats it with synapse counts.

**Pairs and counts.** The S8 frame (6,966 pairs, 93 stimulated neurons) and the mean counts over Witvliet datasets 7 and 8, as defined in the first addendum. **Synapse count of the ordered pair (stimulated j, responding i)** = chemical j→i + electrical (the model mask of S2 likewise marks chemical connections j→i and electrical junctions).

**Statistic.** As S2: partial correlation of the rank of the held-out STAM with the predictor, given X = [1, distance spline (5 knots on the S8 frame), rank of contact area], per animal, same cluster bootstrap (2,000 resamples of stimulated neurons, seed 20261207). The predictor is the **rank of the synapse count** (average ranks for ties; ranks computed once on the S8 frame).

- **S9 (the answer):** as above.
- **S2 on the S8 frame:** S2 exactly as before (0/1 mask j→i, not ranked) on the 6,966 pairs.
- **S9b (no reading):** S9 with the chemical count j→i only.
- **S9c (no reading):** S9 without contact in X (count given distance only); it does not depend on the animal.

**Reading, fixed in advance (unrounded values; S9 only).** (1) The interval contains 0 in both animals: consistent with Ravi's "synapses add nothing once contact is known"; the reading of S2 is unchanged. (2) lo > 0 in both animals: synapse counts carry information beyond contact and distance, unlike the 0/1 mask; the page says so. (3) hi < 0 in both: opposite sign, reported. (4) Anything else: mixed, both animals reported. No verdict of section 3 or reading of the first addendum changes under any outcome. Published whichever way it comes out.

**After the run (2026-12-08).** No rule changed and no analysis was added. S9 gives 0.015 (−0.009 to 0.039) with the L4 map and 0.014 (−0.011 to 0.039) with the adult map: reading 1, consistent with "synapses add nothing once contact is known". S2 on the same pairs: 0.010 (−0.015 to 0.035) and 0.010 (−0.016 to 0.034). S9b (chemical count only): 0.002 (−0.024 to 0.030) and 0.002 (−0.023 to 0.030). S9c (count given distance only): 0.025 (0.001 to 0.052). 11.5% of the pairs have a count above zero. Tests passed before the run. After the independent check (it recomputed the eight point estimates with its own code, no difference): the column `ravi_0.04_in_ci` is left blank in the eight S9 rows, because Ravi's 0.04 is an estimate for contact, not for synapses. No number changed.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. On 24 December 2026 we repaired the wording that the replacement of names had left broken in two paragraphs "After the run (2026-12-08)". What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

*Note added 2 January 2027.* This protocol says that we found no published analysis with open code relating pairwise membrane contact to these responses. We missed Rohit Ravi's analysis (https://github.com/rohit-ravi2/connectome-specification), which relates membrane contact to the Randi et al. responses without controlling for cell-body distance. We found no earlier analysis with open code that controls for it. No rule, number or result changed.

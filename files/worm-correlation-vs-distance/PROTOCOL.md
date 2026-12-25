# Protocol: Fig. 5A of Atanas, Kim et al. (*Cell* 2023) from the authors' 2023 files, then against distance between cell bodies

*Task Q-084b (in our task queue). Written 2026-12-08, before any correlation was computed from the 2023 files. The git commit that adds this file is the timestamp. What was looked at before the commit is listed in section 2. Changes after the commit are listed at the end with a date and a reason.*

## 0. Why a second attempt with other files

Q-084 (a folder of our working repository, published only in part: its downloader is `q084/inputs.py` of this folder; protocol commit `c163536`) tried to reproduce Fig. 5A from the public WormWideWeb export and failed its tolerance on one of three comparisons (reciprocal chemical vs electrical: Hodges–Lehmann shift −0.032, second attempt −0.041, paper −0.0575, tolerance ± 0.015); by its kill criterion it computed no distance rows. A post hoc diagnostic there showed that the class-pair correlation is computed the same way as the authors' (AVA–AVE identical to six decimals) and that the labelled neurons per animal differ. The Zenodo record of the paper has a 2023 version (10.5281/zenodo.8185377, 16 July 2023, CC BY 3.0 US) with the authors' label file and the processed recordings that carry the registration between NeuroPAL regions and traces. This protocol repeats Q-084 with those files and the authors' matching rule. The question, the distance rows, the verdict rule and the limits are those of the Q-084 protocol (sections 4–7), restated below so that this file stands alone.

This is a new attempt under a new protocol, decided by the coordinator after Q-084 stopped (Q-084b in our task queue). The result of Q-084 stands as it is; this task does not change its tolerance after the fact.

## 1. Inputs

From the Zenodo record 10.5281/zenodo.8185377 (pinned by SHA-256 in `inputs.py`; raw files not in git):

| File | Size | Use |
|---|---|---|
| `dict_neuropal_label.jld2.bz2` | 1,313,076 B | the authors' NeuroPAL labels per recording (label, class, L/R, D/V, region, NeuroPAL ROI ids, confidence); exported to `labels_2023.json` by `export_labels.jl` (Julia 1.10.10, JLD2 0.4.53) |
| `processed_h5.tar.bz2` | 747,188,437 B | processed recordings; for the 40 labelled ones: `gcamp/trace_array` and `neuropal_registration/roi_match`, `roi_match_confidence` |

From Q-084 (`../q-084-worm-correlation-vs-distance/inputs/`, pinned there): Witvliet datasets 7 and 8 and table S1 (ConnectomePlot.jl `9d34707`), the neuron reference table (NeuroPALData.jl `3ed50ef`), the Skuhersky atlas (`65967d8`), and the WormWideWeb JSON of the 40 recordings — used here only for `encoding.neuron_categorization` (the head-curvature D/V of SIA and SMB), because the authors' encoding-fit file that holds it is not in the record.

## 2. What was looked at before this commit

- Everything listed in section 2 of the Q-084 protocol, and Q-084's results (published in its folder: reproduction failed; diagnostic).
- The structure of the label file (one recording printed: a tuple of "ROI → labels" and "class → labels"; 4,390 labels in all, with confidence, ROI ids and D/V) and of one processed recording (2023-01-16-22): its `trace_array` equals the WormWideWeb `trace_array` of the same recording exactly (maximum absolute difference 0), so trace indices are shared and the JSON categorization applies. In that recording, 92 of 97 labels that pass the filters map to the same trace and label as in the export, 5 differ (for example trace 121 is AVL in the 2023 labels and RIMR in the export; four SIA/SMB labels with unknown D/V are absent from the export). No correlation was computed.
- Design-level counts that read labels and registration only (`python3 analysis.py --design`; last paragraph of section 3).

## 3. Step 1 — reproduction of Fig. 5A (tolerance fixed before the run)

Rules as in the Q-084 protocol, section 3, with one change: **labels are the 2023 labels, matched to traces by the authors' rule** (their `get_list_match_dict` and `match_roi`): for each label, among its NeuroPAL ROIs the one with the highest registration confidence is taken; the label is used if that ROI maps to a trace (`roi_match` > 0), its registration confidence is ≥ 2, the label confidence is ≥ 2.5 and the label has no "alt".

The rest, restated: 21 baseline recordings with time points 1–1,600 and 19 heat recordings with 1–770; classes keep D/V and merge L/R; a label of a D/V class without D/V is dropped, except SIA and SMB whose D/V comes from head-curvature tuning (D if dorsal in some segment and ventral in none, V the reverse); per recording the Pearson correlation of all trace pairs, the mean over neuron pairs of each class pair (including i = j for a class with itself), the mean over recordings where both classes are present, and its absolute value |r̄|. Connectome: Witvliet 7 + 8, synapses summed per (pre, post, type), edge if the sum > 2, electrical both ways, muscles and the authors' unknown list excluded. Groups of ordered neuron pairs: no / uni / bi_c (chemical graph), bi_e (electrical); left/right (last-letter) partners excluded from uni, bi_c and bi_e but not from no.

Printed in the paper's notebook: sizes 18,536 / 1,240 / 180 / 128; Hodges–Lehmann shifts −0.0177 (no vs uni), −0.0184 (no vs bi_c), −0.0575 (bi_c vs bi_e).

**Reproduced** if each size is within ± 10% and each shift has the paper's sign and is within ± 0.015 of the paper's value (the Q-084 tolerance, unchanged). **Declared second attempt** (one only): D/V of SIA and SMB from the label (labels without D/V dropped). If both fail: kill criterion (b) of the task — one line, no new rows.

Design-level counts before this commit (labels and registration only, no correlation): 95 classes recorded, 149 connectome neurons in them; sizes no / uni / bi_c / bi_e = 19,828 / 1,318 / 184 / 136 (paper 18,536 / 1,240 / 180 / 128: +7.0%, +6.3%, +2.2%, +6.3%, within the tolerance). Second attempt (D/V of SIA and SMB from the label): 93 classes, 145 neurons, 18,740 / 1,302 / 184 / 136. Rows of section 4: 21,206 ordered pairs of different classes, 1,502 chem, 140 elec, 19,592 none; every class has an atlas position; class-centroid distance 0.5 to 80.2 µm, median 17.4 µm.

## 4. Step 2 — new rows (only if step 1 passes)

As the Q-084 protocol, section 4: ordered neuron pairs of section 3 whose classes differ; groups **any** (chemical or electrical edge; primary), **chem**, **elec**, and uni, bi_c (descriptive), each against **none** (no chemical edge either way and no electrical edge). d = Euclidean distance between class centroids in the Skuhersky atlas. 20 equal-count quantile strata of d. Quantities: A = AUC of |r̄| (connected vs none); S = the same within strata, pooled; A − S; (S − 0.5)/(A − 0.5); Spearman ρ of |r̄| with the indicator, raw and partial on a restricted cubic spline of d (knots at the 5th, 27.5th, 50th, 72.5th, 95th percentiles). 95% percentile intervals from 2,000 bootstrap resamples of the 40 recordings (`default_rng(20261208)`), |r̄| recomputed per resample on fixed rows and strata.

## 5. Verdict (group *any*; the same rule reported for chem and elec)

"Above zero" = the whole 95% interval above zero. 1a: S − 0.5 and A − S above zero → "the difference survives within distance strata, but distance accounts for part of it"; 1b: S − 0.5 above zero, A − S not → "the difference survives within distance strata; distance does not account for it"; 2: A − 0.5 and A − S above zero, S − 0.5 not → "distance accounts for the difference"; 3: otherwise → "not distinguishable on these data". ρ_partial is reported next to it.

## 6. Secondary (reported, no verdict)

class_pairs (one row per unordered class pair); neuron_distance (distance between the two neurons); strata_50; baseline_only (21 recordings); descriptive: Spearman of d with |r̄| over none rows; per-stratum table.

## 7. What this does not show

As Q-084 section 7: correlation is not causation; in a freely moving worm much shared activity follows behaviour; positions come from an atlas and class centroids merge left and right; optical mixing of neighbouring cell bodies is not separated; strata hold distance only approximately. In addition: the class filter of the authors' hierarchical encoding model is still not public, so the class set may differ slightly from theirs.

## 8. Independent check

One compact independent pass after 2026-12-10 07:37 UTC covering Q-084 and Q-084b together (the check's records in our working repository, our fact-check log).

## Changes after the commit

- 2026-12-08, after the run (`run.log`). **Reproduction failed again; kill criterion (b) of the task applies; no row of sections 4–6 was computed.** First attempt: sizes 19,828 / 1,318 / 184 / 136; shifts −0.0166 (no vs uni; paper −0.0177), −0.0127 (no vs bi_c; −0.0184), **−0.0351 (bi_c vs bi_e; −0.0575)**, 0.022 from the paper's value. Second attempt: 18,740 / 1,302 / 184 / 136; −0.0168, −0.0142, **−0.0385**, 0.019 from it. Directions as in the paper; all p < 0.05.
- 2026-12-08, after the run. Post hoc diagnostics, not in the protocol (`diagnose.py`, `results/diagnostic_pairs.csv`, and the listing at the end of `run.log`): with the 2023 labels and registration, all four class-pair values the authors' notebook prints equal ours to six decimals (AVA–RIM 0.905527, AVE–RIM 0.878399, AVA–AVE 0.865896, RIB–SIBV 0.525850; in Q-084 three of them differed), and our 20 largest bi_e rows are the authors' 20 printed rows, pair for pair. The correlations and labels are therefore the authors'; what still differs is which rows enter the groups (136 bi_e rows against 128, 184 bi_c against 180), at the low end of the distribution. The one rule of the authors we could not apply is their class filter: only classes with a fit of their hierarchical encoding model (`hierarchical_relative_encoding_strength.jld2`, not in the public record) enter the comparison. That filter, not the correlations, is the likely remaining source of the gap.

## Protocol change 1 (2026-12-08, committed before any correlation under it)

*Coordinator decision on the Q-084b report: a 30-minute probe of `analysis_dict.jld2` (same Zenodo record) for the authors' class list. Found within the cap. This change is a new declared attempt under the same tolerance; the two failed attempts above stand and are reported.*

**What was found.** `analysis_dict.jld2` (113,779,214 B, md5 as listed by Zenodo) holds `hierarchical_relative_encoding_strength` — the object the authors' notebook reads as `hb_model_rel_enc`, whose keys decide which classes enter Fig. 5A (`haskey(dict_feature, …)` in cell 102) — and `list_class_dv_ordered`, their class list. `export_classes.jl` exports both (`inputs/classes_2023.json`): 94 fitted classes out of 97 ordered ones (not fitted: RIP, AFD, M2). The ordered list keeps four classes left/right separate: SAAD (SAADL, SAADR), IL1 (IL1L, IL1R; IL1D and IL1V stay merged), IL2 (IL2L, IL2R) and ASE (ASEL, ASER). The same four appear as `list_neuron_lr` in the authors' notebook "CePNEM-auxiliary" (cell 70), read during this probe. Our earlier attempts merged left and right for every class (the paper's text says classes merge left and right), and kept every recorded class.

**Change.** Section 3 is applied with (i) the class scheme of `list_class_dv_ordered`: the four classes above keep their side (a label of these classes without a side is dropped), and (ii) only the 94 classes with a hierarchical-model fit. Everything else, the tolerance (sizes ± 10%, shifts ± 0.015 with the paper's sign) and the declared second attempt (D/V of SIA and SMB from the label) are unchanged. Sections 4–7 are unchanged and apply only if this attempt passes; class centroids for the split classes are the positions of their one side.

**Design-level counts under the change (labels and registration only, no correlation):** 94 classes recorded, 143 connectome neurons; sizes no / uni / bi_c / bi_e = **18,536 / 1,240 / 180 / 128 — equal to the paper's**. Second attempt: 92 classes, 139 neurons, 17,472 / 1,224 / 180 / 128. Rows of section 4: 19,846 pairs of different classes, 1,420 chem, 132 elec, 18,320 none; class-centroid distance 0.5–80.2 µm, median 17.6 µm.

If this attempt fails, the line closes: one line in Q-081 and our ideas log, no new rows.

### Changes after the run under change 1

- 2026-12-08, after the run (`run.log`; earlier results moved to `results/before_change1/` and `run_before_change1.log`). **Reproduced.** Sizes 18,536 / 1,240 / 180 / 128, equal to the paper's; Mann–Whitney U equal to the printed values (10,286,460; 1,520,228; 8,918) and p-values equal (5.8 × 10⁻¹⁰, 0.040, 0.0007). Our Hodges–Lehmann shifts −0.0157, −0.0143, −0.0521 are within ± 0.015 of the printed −0.0177, −0.0184, −0.0575. The distance rows of sections 4–6 were then computed as fixed.
- 2026-12-08, after the run. A reading note, not a change of rule. With identical U statistics the printed "point estimate" still differs from our median of pairwise differences; it equals the difference of the two group medians (ours: 0.09628 − 0.11395 = −0.0177; 0.09628 − 0.11464 = −0.0184; 0.11464 − 0.17213 = −0.0575), so the authors' test reports that quantity. In Q-084 and in the first two attempts of Q-084b the gap on bi_c vs bi_e (about 0.02) is therefore partly this difference of definitions and partly the class scheme; the tolerance of section 3 is kept as written and the earlier failures stand.
- 2026-12-08, after the run. Verdict (section 5, group *any*): rule **1a — "the difference survives within distance strata, but distance accounts for part of it"**: S − 0.5 = +0.061 (+0.036 to +0.073), A − S = +0.007 (+0.003 to +0.011), retained share 0.90 (0.81 to 0.95). Rule 1a also holds for chem and elec and in all four secondary runs. ρ_partial = +0.056 (+0.033 to +0.067) against ρ = +0.062.
- 2026-12-08, after the run. The bootstrap intervals are asymmetric around some point estimates (e.g. A for *any* 0.567, interval 0.543 to 0.580): |r̄| is an absolute value of a mean, and resampling animals with replacement moves it; the percentile interval is reported as fixed, without bias correction.
- 2026-12-09, after the independent check. Precision of "equal": the group sizes and the third U (8,918) equal the paper's exactly; the first two U statistics equal the printed values to the printed precision (1.02865 × 10⁷ and 1.52023 × 10⁶ against our 10,286,460 and 1,520,228); the first p-value is printed only as < 10⁻⁹. The failed attempts (Q-084 and the two before change 1) had group sizes that differed from the paper's by −1.2% to +7.0%. The 20 strata hold 986–998 rows each (equal-count up to ties at the cut points). No number changes.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. On 24 December 2026 we repaired the wording that the replacement of names had left broken in the entry of 9 December. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

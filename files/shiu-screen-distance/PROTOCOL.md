# Protocol: distance from cell bodies to MN9 as a ranking of the Shiu et al. screen (fly)

*Task Q-083 (in our task queue). Written 2026-12-08, before any distance was computed for a screened type and
before any metric that involves distance and the screen's labels. The git commit that adds this file is the
timestamp. What was looked at before the commit is listed in section 2. Changes after the commit are listed at
the end with a date and a reason.*

## 0. What is being checked

The spiking model of the whole fly brain of Shiu et al. (*Nature* 634, 210–219, 2024) was validated on a screen
of 106 cell types of the feeding region (suboesophageal zone): each type was activated optogenetically, 14 made
flies extend the proboscis. Our Q-032 (preregistered; `/articles/shiu-screen-results/`) compared how well the
model's published MN9 rates rank those 14 types with a parameter-free sum of signed connectome paths (P2):
AP 0.72 against 0.42, AUROC 0.85 against 0.69, overall verdict "not distinguishable on this sample".

In the worm, distance between cell bodies alone predicts the responses of the signal-propagation atlas better than
a path predictor (Q-077: AUC 0.766 against 0.637) and carries most of what had been credited to wiring and contact
(Q-030, Q-037). No geometric baseline has been reported for this fly screen (section 2). Question: **how well does
the distance from the cell bodies of an activated type to the cell bodies of MN9 rank the 14 positive types,
compared with the model and with P2?**

The screen's labels, the model's rates and P2 were seen in Q-032. What is new here is only the predictor; its
definition, the primary variant and the decision rule are fixed below before it is computed.

## 1. Inputs

| File | Source | SHA-256 |
|---|---|---|
| `Supplemental_file1_annotations.tsv` | github.com/flyconnectome/flywire_annotations, tag `v1.1.0` (commit `df6bb136`), annotations for FlyWire segmentation **630**; 128,824 rows; columns `root_id`, `soma_x/y/z`, `pos_x/y/z` (voxels of 4 × 4 × 40 nm), `supervoxel_id` | `55c99c61eecf8db6cc36f1a684b35e4c4208afbab02197d753ccc8dc2a6e2e76` |
| `Supplemental_file1_neuron_annotations.tsv` | the same repository, commit `a83b2776` (29 Sep 2026), annotations for FlyWire **783** | `b214970b55d2fbe0853bba536fdcb9e28730f4eb7ab06f600491df795da683cd` |
| `data/screen_types.csv`, `results/scores_by_type.csv` | Q-032 (in this repository): type, label, root IDs (v630), model score, P2 | as committed in Q-032 |

**Deviation from the task text (decided by the worker, internal question).** The task names the file for FlyWire 783.
The model and Q-032 use FlyWire **630** root IDs, which differ from 783 IDs for every neuron that was edited between
the two releases, and mapping them needs the FlyWire CAVE service (an account). Release `v1.1.0` of the same repository
is the same table built on segmentation 630 (README changelog: "Principally based on FlyWire segmentation version
630"), so it joins on the model's own IDs without mapping. It is the primary source. The 783 file is used only as a
check of the coordinates: rows of the two files with the same `supervoxel_id` (a supervoxel does not change between
releases) are matched and the distance between their soma positions is reported. Soma positions are physical
positions in the same FAFB14 volume in both files.

Licence: the repository has no licence file; FlyWire data are CC BY-NC 4.0 (FlyWire terms). The annotation files are
downloaded by `inputs.py`, not redistributed. Per-type distances computed from them are published under CC BY-NC 4.0
with attribution to Schlegel et al. (2024) and FlyWire, as Q-032 does for its derived columns.

## 2. What was looked at before this commit

- **Coverage (probe, no distances computed).** All 372 neurons of the 106 types and both MN9 neurons
  (720575940645521262 left, 720575940660219265 right; `cell_type` CB0701, `super_class` motor) are rows of the v630
  file. 357 of the 372 have soma coordinates; 104 types have them for every neuron, 105 for at least one; one type
  (`clavicle`, 2 neurons) has none. Both MN9 have soma coordinates (and their anchor points `pos_*` equal their soma
  points). Kill criterion (a) — soma coordinates missing for more than 10 of 106 types or for MN9 — is **not met**.
- **Search for a published geometric baseline (kill criterion (b)), 8 December 2026, Keenable:** two queries
  ("Shiu Drosophila whole-brain model proboscis extension screen MN9 baseline soma distance geometry predictor";
  "FlyWire connectome spatial proximity null model predicts optogenetic activation behavior distance between neurons
  baseline", after 1 June 2026), 30 results. None scores distance (or any geometric quantity) against this screen.
  Nearest: arXiv:2612.09229 (a shape-overlap rule and distance alone predict *which neurons connect* in the fly,
  AUC 0.889 for distance in the adult) — a geometric baseline for structure, not for an experiment's outcome, like
  PMC11949549 and PMC12543305 named in the task. Criterion (b) is **not met**.
- Nothing else: no distance of any screened type to MN9 was computed or looked at.

## 3. Predictors

Coordinates in µm: x · 4/1000, y · 4/1000, z · 40/1000. For a type T with neurons i and the two MN9 neurons m,
d(i, m) = Euclidean distance between soma points.

- **D_min (primary).** Score = − min over i ∈ T, m ∈ MN9 of d(i, m): the nearest cell body of the type to the nearer
  MN9 cell body. Higher score = closer.
- **D_mean (secondary).** Score = − mean over all pairs (i, m) of d(i, m) (removes the advantage that a type with
  more neurons has under D_min).
- **A_min, A_mean (secondary).** The same with the anchor points `pos_*` instead of soma points (anchors lie on the
  neuron's backbone, nearer to the neuropil than the soma).

Neurons without soma coordinates are left out of D_min and D_mean of their type. A type with no soma coordinate at all
(`clavicle`) gets its D score from its anchor points (A_min, A_mean) — fixed here; a sensitivity run drops that type
(105 types, 14 positive if it is negative, reported either way).

The direction is fixed: closer = more likely to extend the proboscis. If distance turns out to rank the other way, the
metrics are reported as they are (AUROC below 0.5), not flipped.

## 4. Metrics and uncertainty (Q-032 code, imported unchanged: `/files/shiu-screen-baselines/metrics.py`)

AP, AUROC (ties ½), precision among the top 11. Paired stratified bootstrap over types (positives and negatives
resampled separately), 10,000 replicates, seed 20261211 — the same draws as Q-032. 95% percentile intervals.

Comparisons (each paired, same draws):

- **Δ_model = model − D_min** (AP and AUROC): the main comparison.
- **Δ_P2 = P2 − D_min** (AP and AUROC): reported with Q-032's per-metric verdict function (δ = 0.10), descriptive.
- **C = D_min − constant score** (AUROC: D_min − 0.5; AP: D_min − 14/106): is distance above chance? A constant score
  has AUROC 0.5 and AP equal to the positive share in every resample, so this is the bootstrap of D_min alone.
- The same three for D_mean, A_min, A_mean (secondary; no verdict).

## 5. Verdict (primary predictor D_min; first rule that holds)

1. **"Distance ranks the screen no worse than the model"** — for both AP and AUROC the upper bound of the interval of
   Δ_model is below +0.10.
2. **"The model ranks the screen better than distance"** — for both AP and AUROC the lower bound of the interval of
   Δ_model is above 0.
3. **"Distance ranks above chance; the model is not distinguishable from it"** — the AUROC interval of C lies above 0.
4. **"Not distinguishable on this sample"** — otherwise.

Reading, fixed in advance: under rule 1 the statement "the model predicted the screen" needs the same caveat as in
the worm (a geometric baseline does as well); under rule 2 the worm finding "distance carries most of it" does not
carry over to this screen; under rules 3 and 4 the screen cannot tell. Whatever the rule, the interval of C (is
distance above chance at all) is reported next to the verdict.

With 14 positives the intervals are wide (Q-032 power simulation: ΔAP intervals about 0.4–0.5 wide), so rule 1 can
hold only if distance is close to the model on both metrics, and rule 2 only if the gap is large.

## 6. Descriptive (reported, no verdict)

1. Spearman rank correlation of D_min with the model score, with P2 and with the number of neurons of the type.
2. AUROC and AP of the number of neurons per type alone (a type-size baseline).
3. Distances (µm) of the 14 positive types and the distribution over the 92 negatives (median, range); the full
   per-type table goes in `results/distances_by_type.csv`.
4. Coordinate check against the 783 file: number of the 374 neurons matched by `supervoxel_id`, and the largest
   difference of soma position between the two files among them.
5. Sensitivity: the 105 types without `clavicle`.

## 7. What this does not show (goes into the text)

- Fly cell bodies lie in the cortex (rind) of the brain and synapses in the neuropil, with a long primary neurite
  between them; distance between cell bodies is a crude stand-in for overlap of the neurons' branches. Anchor points
  are a second crude stand-in.
- All 106 types were already selected from one region (the suboesophageal zone), near MN9; the range of distances is
  narrow and a ranking by distance works within that selection only.
- Optogenetic activation drives the whole type (all neurons of a split-GAL4 line); the screen's label is a behaviour,
  not a recording of MN9.
- Distance is not a mechanism. A ranking by distance can reflect wiring that falls off with distance; this calculation
  does not separate them.
- One screen, 14 positives: wide intervals (section 5).

## 8. Independent check

A compact independent pass (after 2026-12-10 07:37 UTC, weekly limit of the checking model) recomputes D_min for the 106 types and the
point metrics from this text with its own code, and checks the text. Recorded in the check's records in our working repository and
our fact-check log.

## 9. Output

A section on the Q-032 results page (`/articles/shiu-screen-results/`) with the table and a dated line in its summary,
not a separate page: same screen, same labels, same metrics and bootstrap draws; a separate page would repeat the
whole setup (decided by the worker). A note in the SS entry of the model (SS-0006), a result object in
`tools/result_objects.csv`, files in the published bundle of the task. Input for Q-081.

## Changes after the commit

- 2026-12-08, before any result was seen. The first start of `analysis.py` imported Q-032's `inputs.py` instead of
  this folder's (both folders were on the import path, Q-032 first) and began downloading the Q-032 connectome; it was
  stopped during the download, before any distance or metric was computed. `analysis.py` now loads Q-032's
  `metrics.py` by its file path. No rule, constant or quantity changed.
- 2026-12-08, after the run. Section 6, item 4 speaks of "the 374 neurons": the 106 types list 372 neuron entries, but
  three neurons belong to two types each (`nori` and `oink`, as in the model's `sez_neurons.pickle`), so there are 369
  distinct neurons of the screen and 371 with MN9. The check is over the 371.
- 2026-12-08, after the run. Rule 2 of section 5 held (Δ_model for D_min: AP +0.59, interval +0.32 to +0.79; AUROC
  +0.35, +0.12 to +0.58). The interval of C (AUROC of D_min − 0.5: −0.004, −0.155 to +0.137) contains zero: distance
  does not rank the screen above chance.
- 2026-12-09, after the independent check (one pass for Q-083, Q-083b and Q-083c):
  every Q-083 number recomputed independently and matched; protocol before results confirmed. One wording change on
  the page (the comparison with the worm concerned evoked neuronal responses, this screen a behaviour).

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. On 12 December, with the name of a tool, the entry of 9 December also lost the statement that Q-083, Q-083b and Q-083c shared one pass of the independent check. We did not note this here at the time. No rule, number or result changed. On 24 December 2026 we put this statement back and repaired the sentence. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

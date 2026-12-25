# Protocol: overlap of output synapses with the inputs of MN9 as a ranking of the Shiu et al. screen (fly)

*Task Q-083b (in our task queue). Written 2026-12-08, before any overlap score was computed for a screened type and
before any metric that involves overlap and the screen's labels. The git commit that adds this file is the
timestamp. What was looked at before the commit is listed in section 2. Changes after the commit are listed at the
end with a date and a reason.*

## 0. What is being checked

The spiking model of the whole fly brain of Shiu et al. (*Nature* 634, 210–219, 2024) was validated on a screen of
106 cell types of the feeding region; 14 made flies extend the proboscis. Q-032 compared the model's published MN9
rates with a parameter-free path predictor (P2). Q-083 added a geometric baseline — the distance between the cell
bodies of a type and those of MN9 — and found it at chance (AUROC 0.50); the model ranked the screen better (rule 2
of Q-083's protocol). But fly cell bodies lie in the cortex, far from the synapses in the neuropil, so soma distance
is a crude stand-in, and the caveat "a finer geometric measure might work" stayed open.

Question: **how well does a geometric measure built from synapse positions, but blind to who connects to whom, rank
the 14 positive types — how much of a type's output lies where MN9 receives input — compared with the model and
with P2?** The direct synapses of the type onto MN9 are removed (otherwise the measure contains wiring: that is P1 of
Q-032).

## 1. Inputs

| File | Source | Identity |
|---|---|---|
| `data/synapses_subset.csv.gz` | Rows of `fafb_783_synapses.parquet` (Lee lab compilation of the FlyWire 783 synapse table: public bucket `gs://lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/fafb_783/`, documented in github.com/sjcabs/fly_connectome_data_tutorial) with `pre` among the screened neurons or MN9, or `post` among MN9; columns `pre`, `post`, `connector_id`, `x`, `y`, `z` (nm). Extracted by `fetch_synapses.py` with HTTP range reads of the needed column chunks. | remote object: 2,043,922,885 bytes, MD5 (base64) `qJUwkoDyQZKtpsys7Q7/Iw==`, GCS generation 1788202446221480; subset: SHA-256 in `data/synapses_subset.sha256` |
| annotation tables 630 and 783 | Q-083 inputs (`../q-083-shiu-screen-distance/inputs.py`, SHA-256 checked) | as in Q-083 |
| `data/screen_types.csv`, `results/scores_by_type.csv` | Q-032 (types, labels, v630 root IDs, model score, P1, P2) | as committed in Q-032 |

**Source choice (decided by the worker, internal question).** Options checked on 2026-12-08: (a) FlyWire Codex
downloads (`synapse_coordinates.csv.gz`, 317 MB; `fafb_v783_princeton_synapse_table`, 2.7 GB) — the download API
returns the login page without an account; (b) Zenodo 10.5281/zenodo.10676866, `flywire_synapses_783.feather`,
9.5 GB — above the 5 GB ceiling of the task, and Zenodo ignored HTTP range requests (answered 200 with the whole
file), so it cannot be read in part; (c) the Lee lab parquet, 2.0 GB, public, range requests answered 206. Our link
gave 9–40 kB/s per connection, so (c) is read in part: only the column chunks that can hold the needed rows (rows are
sorted by `pre`; the footer statistics give the range of `pre` in each row group; the `post` column of every row
group is read to find inputs to MN9). The compilation is a third-party derivative of FlyWire 783 (Buhmann et al. 2021
synapses, Dorkenwald et al. 2024 proofreading); it is not the canonical release. Check of the derivative (section 6,
item 5): the number of synapses of each type onto MN9 in the subset is compared, by rank, with Q-032's P1, which
comes from the model's own connectivity file (FlyWire 630).

**IDs.** The model and Q-032 use FlyWire 630 root IDs; the synapse table uses 783. `ids.py` maps each of the 371
neurons (369 screened neurons, 3 of them shared by two types, and both MN9) by `supervoxel_id` between the two
annotation tables of Q-083 (370 neurons) and, for the one whose supervoxel is not in the 783 table (720575940616172033,
type `oink`), by `nucleus_id` (same soma position in both tables). 70 of the 371 have a different root ID in 783. The 371 map to **368** distinct
783 IDs: two pairs of neurons were merged by proofreading between the releases — 720575940631983464 (type `OinkT`)
into 720575940610232274 (type `gnome`), and three neurons of `weaver` into one (720575940619409135). A merged 783
neuron's synapses count for every type that lists one of its parts. Sensitivity run (section 6): the 103 types
without `gnome`, `OinkT`, `weaver`.

**Licence.** FlyWire connectome data on Zenodo are CC BY 4.0; the annotation tables, CC BY-NC 4.0 (as in Q-083).
The subset (423,416 rows, 5.1 MB compressed) is committed with attribution to Buhmann et al. (2021), Dorkenwald et al. (2024),
FlyWire, and the Lee lab compilation, under CC BY-NC 4.0 like the other derived files of Q-032 and Q-083.

## 2. What was looked at before this commit

- The footer of the parquet file (schema, 55,595,125 rows in 556 row groups of 100,000, sorted by `pre`, `prepost` =
  0 in every row: one row per link from a presynaptic point to one postsynaptic partner).
- Coverage of the subset (counts and the spread of `connector_id`; no distance between a screened type's synapses
  and MN9's inputs was computed): 423,416 rows; 15,507 links onto MN9 (7,979 left, 7,528 right) at 15,502 distinct
  points; output links per type from 0 to 17,283 (median 3,473); two negative types, `bobber` (1 neuron) and `knees`
  (2), have no output link in the table and score 0; 22 types have at least one link onto MN9 (the wiring of P1,
  already seen in Q-032).
- **`connector_id` is not usable as the identity of a release site (decided before the commit).** Among the 13,603
  connectors of the subset, a connector carries on average 12.9 links (up to 4,107), and the spatial extent of its
  links has median 0.10 µm but 90th percentile 5.2 µm and maximum 297 µm. Exclusion by connector would remove
  unrelated synapses far away. The exclusion of polyadic partners is therefore spatial (section 3), and
  `connector_id` is not used.
- Search for a published overlap baseline for this screen (kill criterion (b)), 8 December 2026, Keenable: "Shiu 2024
  proboscis extension screen spatial overlap synapses MN9 baseline geometric predictor" (10 results). None scores
  branch or synapse overlap against this screen. Nearest: arXiv:2612.09229 (Gaussian shape overlap predicts which
  fly neurons connect; structure, not an experiment's outcome) and arXiv:2610.00690 (placement of inputs on
  descending neurons). Criterion (b) is **not met**. Q-083's search (two queries, 30 results) found none either.
- Nothing else: no overlap score of any screened type was computed or looked at. The labels, the model's rates, P1
  and P2 were seen in Q-032; soma distances in Q-083.

## 3. Predictors

Coordinates: nm → µm. For a type T (its neurons, 783 IDs) and MN9 (both neurons):

- **Output sites of T:** the distinct presynaptic points of the links whose `pre` is a neuron of T, after removing
  (i) every link onto MN9 and (ii) every output site within **1 µm** of any of T's links onto MN9 — fly synapses are
  polyadic, one release site (T-bar) contacts several partners whose presynaptic points lie within a fraction of a
  micrometre, and a site that contacts MN9 is wiring, not geometry.
- **MN9 input points for T:** the distinct presynaptic points of all links onto MN9 whose presynaptic neuron is not
  in T (leave-type-out: the type's own synapses onto MN9 never enter its score).
- For each output site, d = distance to the nearest MN9 input point.

**O_frac_5 (primary):** the fraction of output sites of T with d ≤ 5 µm. A type with no output site scores 0.
Why 5 µm: the scale at which a presynaptic site lies within reach of the dendrite that receives MN9's other inputs
(a few dendritic branch spacings), well above the ~0.1 µm precision of synapse points and below the ~10–100 µm
scale of the soma distances of Q-083. Why a fraction: it measures where the type's output lies, not how much output
the type has (type size is reported separately as a baseline).

Secondary (each with the same three bootstrap comparisons; no verdict):

- **O_frac_2, O_frac_10:** the same with 2 and 10 µm.
- **O_count_5:** the number (not fraction) of output sites with d ≤ 5 µm (Peters-rule style: expected number of
  contacts grows with the amount of nearby output).
- **O_gauss_5:** Gaussian overlap — mean over output sites of the mean over MN9 input points of
  exp(−d²/(4σ²)), σ = 5 µm (proportional to the overlap integral of the two Gaussian density estimates).
- **O_frac_5_strict:** O_frac_5 with the exclusion radius around the type's synapses onto MN9 widened from 1 to
  3 µm.

Descriptive only (no bootstrap of differences, no verdict): **O_frac_5_with_direct** (no exclusion; all MN9 inputs;
contains wiring) and **direct_links** (number of the type's links onto MN9 in this table; a P1-like wiring count).

The direction is fixed: more overlap = more likely to extend the proboscis. If overlap ranks the other way, the
metrics are reported as they are (AUROC below 0.5), not flipped.

## 4. Metrics and uncertainty (Q-032 code, imported unchanged: `/files/shiu-screen-baselines/metrics.py`)

AP (ties as one threshold), AUROC (ties ½), precision among the top 11. Paired stratified bootstrap over types,
10,000 replicates, seed 20261211 — the same draws as Q-032 and Q-083. 95% percentile intervals. Comparisons:

- **Δ_model = model − O_frac_5** (AP and AUROC): the main comparison.
- **Δ_P2 = P2 − O_frac_5:** with Q-032's per-metric verdict function (δ = 0.10), descriptive.
- **C = O_frac_5 − constant score** (is overlap above chance?).
- The same three for each secondary predictor.

## 5. Verdict (primary predictor O_frac_5; first rule that holds)

1. **"Overlap ranks the screen no worse than the model"** — for both AP and AUROC the upper bound of the interval of
   Δ_model is below +0.10.
2. **"The model ranks the screen better than overlap"** — for both AP and AUROC the lower bound of the interval of
   Δ_model is above 0.
3. **"Overlap ranks above chance; the model is not distinguishable from it"** — the AUROC interval of C lies above 0.
4. **"Not distinguishable on this sample"** — otherwise.

Reading, fixed in advance: under rule 1 the conclusion of Q-083 ("the model's ranking is not something a geometric
baseline already gives") is withdrawn for this finer baseline and the page says so; under rule 2 it is strengthened
(soma distance and synapse overlap both fall short of the model); under rule 3 it is weakened (geometry ranks the
screen, the model is not shown to do better); under rule 4 the screen cannot tell. The interval of C is reported next
to the verdict in every case.

## 6. Descriptive (reported, no verdict)

1. Spearman rank correlation of O_frac_5 with the model score, P1, P2, the number of neurons and Q-083's −D_min.
2. O_frac_5 of the 14 positive types; medians of positives and negatives; the 11 types with the highest O_frac_5.
3. Per type: links, links removed, output sites (with and without the strict exclusion), MN9 input points used,
   median nearest distance; full table `results/overlap_by_type.csv`.
4. Sensitivity (point metrics, the primary's bootstrap and verdict; no secondary bootstraps): (a) the types with at
   least one output site; (b) the 103 types without the merged neurons (`gnome`, `OinkT`, `weaver`).
5. Check of the source and the ID map: Spearman of direct_links with Q-032's P1; number of types with at least one
   direct link; neurons mapped by nucleus; number of distinct 783 IDs.

## 7. What this does not show (goes into the text)

- Nearness of synapses is not connection: a site within 5 µm of MN9's inputs may contact nothing of MN9.
- MN9's input points mark where MN9 receives synapses, i.e. where its dendrite is; they are themselves positions of
  wiring onto MN9 (of other neurons). The measure is blind to the type's own wiring onto MN9, not to all wiring.
- Removing direct synapses removes the type's own contacts with MN9; a type that drives MN9 through a neighbour
  nearby (a two-step path) still scores high. Overlap and short paths are not separable here.
- MN9 and the screened types come from one region (the suboesophageal zone), so overlap varies within a narrow
  selection.
- Optogenetic activation drives the whole type; the label is behaviour, not an MN9 recording.
- One screen, 14 positives: wide intervals.
- The synapse table is a third-party compilation of FlyWire 783, matched to the model's 630 IDs.

## 8. Independent check

A compact independent pass (after 2026-12-10 07:37 UTC) recomputes O_frac_5 for the 106 types and the point metrics with its
own code from the subset, and checks the text. Recorded in the check's records in our working repository and our fact-check log.

## 9. Output

A subsection under Q-083's section on `/articles/shiu-screen-results/` (table, code, dated line); a note in SS-0006; a
result object in `tools/result_objects.csv`; files in the published bundle; a row for Q-081.

## Changes after the commit

- 2026-12-08, after the run (commit `921f4e5` holds this protocol; run at 19:25 UTC, `run.log`). Rule 3 of section 5
  held: Δ_model for O_frac_5 is AP +0.45 (interval +0.19 to +0.61), AUROC +0.07 (−0.05 to +0.19); C (AUROC of
  O_frac_5 − 0.5) +0.28 (+0.17 to +0.37). Both sensitivity runs give the same rule.
- 2026-12-08, after the run: section 6, item 5 compares direct_links with P1 by rank. Q-032's P1 is **signed**
  (inhibitory direct connections are negative, `predictors.py`: P1 = W[i, m] of the signed weight matrix), so the
  planned Spearman (−0.40) mixes count and sign. Added post hoc (`posthoc.py`, `results/posthoc.json`): Spearman of
  direct_links with |P1| is 0.97 — the third-party table and the model's own connectivity agree on which types
  touch MN9 and how much. Also post hoc and descriptive: of the 11 types with the highest O_frac_5, 2 are positive,
  and 6 of the 9 negatives make inhibitory direct connections onto MN9 (negative P1). No rule, constant or
  quantity of sections 3–5 changed.
- 2026-12-09, after the independent check (one pass for Q-083, Q-083b and Q-083c). **Error in `ids.py`, corrected.** `supervoxel_id` was
  read through a float (`int(float(v))`), which rounds 17-digit IDs; some 630 supervoxels were matched to the wrong 783
  neuron. With exact integers the 371 neurons map to **371 distinct** 783 IDs (65, not 70, changed ID; one still by
  `nucleus_id`): there are **no merged neurons** — the "merges" of section 1 (`OinkT` into `gnome`, three `weaver`
  neurons into one) were artefacts of the rounding; five neurons (of `aSG7`, `OinkT`, `weaver`) had been assigned to
  the wrong 783 neuron. The rebuilt subset has the output rows of the correct `OinkT` neuron and the three `weaver`
  neurons; the correct `aSG7` neuron (720575940625082298) has no output rows in the table. The subset was rebuilt with the corrected IDs by the same `fetch_synapses.py` (same remote file,
  same size, MD5 and generation; 423,247 rows, SHA-256 `1fa429c4…e9b4`, `fetch_rerun.log`) and the analysis rerun
  unchanged. Primary O_frac_5: AP 0.2724 → 0.2729, AUROC 0.7764 → 0.7780 (the independent check's values: 0.2729, 0.7780);
  the verdict (rule 3) and every rounded number of the draft are unchanged except the upper end of the AUROC interval
  of Δ_model (+0.19 → +0.18), the rank correlations with P2 (0.06 → 0.07) and with Q-083's distance
  (−0.08 → −0.11), and the AUROC of the 3 µm exclusion variant (0.77 → 0.78) (the last two corrected after the
  independent re-check). The sensitivity run (b)
  is kept as fixed (the 103 types without `gnome`, `OinkT`, `weaver`), but it no longer tests anything about merges.
  A test of exact parsing was added (`test_q083b.py`, `TestExactIds`).

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. On 12 December, with the name of a tool, the entry of 9 December also lost the statement that Q-083, Q-083b and Q-083c shared one pass of the independent check. We did not note this here at the time. No rule, number or result changed. On 24 December 2026 we put this statement back and repaired the sentence. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

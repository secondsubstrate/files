# Q-085 — task probe (2026-12-09, before the protocol)

*Step 1 of the task. What was looked at and computed before `PROTOCOL.md` was written and committed. Everything below is disclosed in the protocol under «What we had seen».*

## Inputs

| Input | Where | Hash | Licence |
|---|---|---|---|
| Bartol et al. 2015 `suppfiles.tar.gz` (four `spine_head_analysis.trial_N.dat`, four `neuropil_recon.trial_N.blend`) | http://www.mcell.cnl.salk.edu/models/hippocampus-spine-analysis-2015-1/ (the paper's own data statement) | SHA-256 `86bc9cb10233e1709a9d6cdf6e66b96cb81907c35dc2f83986807302fa455477`, 544,987,970 bytes | not stated: not redistributed |
| `neuropil_recon.trial_1.blend` (inside the tarball; Blender 2.75 file, 426,489,720 bytes) | as above | computed by `analysis.py` | as above |
| Bartol et al. 2015, eLife XML v2 (full text) and figure images 3–S1, 4, 4–S3, 4–S4, 5, 8 | cdn.elifesciences.org | `sources.csv` | CC BY 4.0 |
| Dorkenwald et al. 2022 `soma_subgraph_synapses_spines_v185.csv` | Zenodo 10.5281/zenodo.3710459, v185 | MD5 `5bbb8ff59dcad4ccea6d46930920cd04` (matches Zenodo); SHA-256 `ac22845bf2078fad27f895b0d4ab1f8b1bf980a2f00056be3f1eec6183770ae4` | CC BY 4.0 |
| Dorkenwald et al. 2022, eLife XML (full text) | cdn.elifesciences.org | `sources.csv` | CC BY 4.0 |

## What the four `trial_N` files are

Bartol et al., Methods, «Estimation of measurement error of spine head volume»: «the valid spines in the dense model were segmented and measured a total of four times per spine (twice each by two people). The standard error of the mean in spine head volume decreases with volume and is less than 5% for the majority of spines with a median error of about 1%.» Results: «To reduce error, we averaged over multiple independent spine volume measurements for each spine.»

So the four files are four manual segmentations of each spine into head and neck, on **one** reconstructed surface mesh. They are independent repeats of the head/neck cut, not independent reconstructions of the tissue (the same EM images, contours and mesh underlie all four). The file headers and row counts agree: 449, 453, 449, 450 rows; the `exclude` flag is `False` for 287 rows in trial 1 (the paper's 287 complete spines), 293, 354 and 387 in trials 2–4.

## Which synapses form the pairs of Figure 4B

The `.dat` tables have no axon column. Each axon object in the Blender file (`a001` … `a446`) carries a list of named surface regions; for a synapse `dNNNp_syMMM` (dendrite NNN, synapse MMM) the presynaptic axon carries the regions `dNNNp_axbMMM`, `dNNNp_bMMM` and `dNNNp_syMMM`. Reading the printable strings of `neuropil_recon.trial_1.blend` in file order and assigning every `dNNNp_syMMM` name to the last axon object name (`OBaNNN`) seen before it gives 451 synapses on 256 axons, each synapse on exactly one axon.

Same axon and same dendrite prefix: 15 groups (14 pairs, 1 triplet). Of these, 10 pairs and the triplet have every spine flagged valid (`exclude False`) in trial 1, except one spine (`d000p_sy131P`) discussed below; the other four groups contain a spine that is clipped or has zero head volume (`d032p_sy250`, `d022p_sy116`, `d000p_sy272`, `d016p_sy204`, and `d000p_sy460` in the triple with `sy372`, `sy422`).

The ten pairs and the triplet match the blue and grey points of Figure 4C by eye (positions on the log axes): nine pairs near the diagonal from 0.006 to 0.12 µm³, one pair far below it (≈0.14 and ≈0.05 µm³: `d000p_sy048PM` and `d000p_sy131P`), and the triplet `d000p_sy210`, `d000p_sy340P`, `d000p_sy434` (one large spine of 0.10 µm³ between two of ≈0.01 µm³, as the text describes k, l, m).

`d000p_sy131P` has head volume −0.0498 µm³ and `exclude True` in trial 1, and +0.0500, +0.0508, +0.0503 µm³ (not excluded) in trials 2–4. A negative volume is a segmentation error in trial 1.

## Numbers seen before the protocol

Median over the ten pairs of the pair CV (population SD / mean = |a − b| / (a + b)), head volume taken as:

| Head volume used | median CV |
|---|---|
| mean of the four trials (the trial-1 value −0.0498 included) | **0.0829** |
| trial 1 only | 0.0856 |
| trial 2 only | 0.1052 |
| trial 3 only | 0.0761 |
| trial 4 only | 0.0833 |

The mean of the four trials reproduces the paper's 0.083; in every variant the pair `sy048PM`/`sy131P` is the largest CV of the ten, so the median does not depend on how its trial-1 value is handled.

Range of head volume over the 287 valid spines of trial 1: min 0.00126, max 0.206 µm³, ratio 163.4; with four-trial means: min 0.00132, max 0.217, ratio 165.2. The paper says «a factor of 60» and gives no rule; its Figure 8 draws the 26 Gaussians from about 0.003 to about 0.15 µm³. 283 spines are valid in all four trials.

Dorkenwald file: 1,961 rows (the paper's Table 1: 1,960 synapses), 1,736 distinct (pre, post) cell pairs: 1,547 with one synapse, 160 with two, 24 with three, 3 with four, 2 with five (paper: 1,546 / 160 / 24 / 3 / 2). All 1,961 rows have a positive `spine_vol_um3`. Dorkenwald et al.: «We quantified the size of each synapse by the volume of the spine head … In the following, ‘spine volume’ will serve as a synonym for spine head volume.» No pair statistic was computed on this file before the protocol.

Not computed before the protocol: any interval, any range rule other than the full range above, the across-trial floor for the paired spines, the size → strength bound, any Dorkenwald pair statistic, any random-pair statistic.

## Correction (2026-12-09, after the first pass of the independent check)

«15 groups (14 pairs, 1 triplet)» above is wrong: the 15 same-axon same-dendrite groups are 13 pairs and 2 triples (`a163`: `d000p_sy210`, `sy340P`, `sy434`, the triplet k–m; `a310`: `d000p_sy372`, `sy422`, `sy460`, of which `sy460` has no head volume, leaving the pair `sy372`/`sy422`). The ten pairs a–j are as listed in `results/pairs.csv`; nothing else changes. Also, the value «≈0.05 µm³» for `d000p_sy131P` is the mean of its three valid measurements; the plain four-file mean, which the analysis uses, is 0.025 µm³ (see the page and `results/pairs.csv`).

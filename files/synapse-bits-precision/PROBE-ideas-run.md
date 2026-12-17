# Q-085 — feasibility probe made by the ideas run (2026-12-09)

*Made by the ideas-generator worker before the task existed. Not a protocol and not a result: it only shows that the inputs are open and that the published numbers can be approached. The task worker writes `PROTOCOL.md` before any pair statistic.*

## Claim under check

Bartol, Bromer, Kinney, Chirillo, Bourne, Harris, Sejnowski, «Nanoconnectomic upper bound on the variability of synaptic plasticity», *eLife* 4:e10778 (2015), doi:10.7554/eLife.10778. In a 6 × 6 × 5 µm³ dense reconstruction of rat CA1 stratum radiatum (449 synapses; 287 spines fully inside the volume), 10 axon-coupled same-dendrite spine pairs (plus 7 pairs from two other animals) have a median pair CV of head volume 0.083; head volumes span a factor of ~60; signal-detection spacing at 69% discrimination gives N = ln 60 / ln(1 + 2 · 0.083 · z) ≈ 26 distinguishable sizes, i.e. 4.7 bits per synapse. The Salk press release (2016-01-20) turned this into «at least a petabyte» for the brain; the paper gives no total.

## Inputs found open (2026-12-09)

| Input | Where | Size / hash | Licence |
|---|---|---|---|
| Bartol et al. 2015 supplementary data: `suppfiles.tar.gz` (four `spine_head_analysis.trial_N.dat` tables, 449–453 synapses each, 33 columns incl. `head_vol`, `psd_az_area`, positions; four Blender reconstructions) | http://www.mcell.cnl.salk.edu/models/hippocampus-spine-analysis-2015-1/ (linked from the paper: «All data and software tools described here are available at …») | 544,987,970 bytes; SHA-256 `86bc9cb10233e1709a9d6cdf6e66b96cb81907c35dc2f83986807302fa455477` | not stated — do not redistribute; publish code, hashes, aggregates |
| `trial_1.dat` … `trial_4.dat` | inside the tarball | SHA-256 `5e55055f…45ba3`, `fd7a5d67…a4b7`, `8fb96650…0934`, `d991ad3b…9d47` (full hashes in the run log below) | as above |
| MICrONS Phase 1 (Dorkenwald et al., *eLife* 2022, doi:10.7554/eLife.76120): `soma_subgraph_synapses_spines_v185.csv` (proofread L2/3 PyC→PyC synapses with sizes and spine volumes) | Zenodo record 3710459 (also 7510511) | 0.3 MB | CC BY 4.0 |

Full SHA-256 of the four `.dat` files:

```
5e55055f46e6a7f1441ee6718b9426c42c38cbc8880ce45c6ce3350417845ba3  spine_head_analysis.trial_1.dat
fd7a5d67d0e09b0159f54a1824bc5a8f334aaab7e926568265ce69e23f4da4b7  spine_head_analysis.trial_2.dat
8fb9665df47d94c2e67a1b826a6b054619d158034af9e1035fef2db31f990934  spine_head_analysis.trial_3.dat
d991ad3b9f718192a63186643a844cda9da2137b915dd11cbab62b1fb1d89947  spine_head_analysis.trial_4.dat
```

## Probe output (`python3 -I probe_ideas_run.py <dir>`)

```
synapses per trial: {1: 449, 2: 453, 3: 449, 4: 450} in all four: 448
spines with head volume > 0 in all trials: 319; across-trial CV median 0.0197, quartiles 0.0099-0.0353
trial 1: 375 spines with head volume > 0; max/min ratio 174.7 (paper: ~60 over 287 fully contained spines)
```

What the four «trial» files are (independent manual reconstructions, or repeated runs of one analysis) is **not established** by this probe; the task must find out from the paper's Methods and the `neuropil_tools` repository before calling the across-trial CV a measurement floor. The 174.7 ratio is over all synapses with a non-zero head volume in trial 1, not over the 287 fully contained spines the paper used; the difference is exactly the sensitivity the task measures. Axon-coupled pairs are not identified by these tables alone (no axon column); the probe did not look for them.

## Arithmetic on published numbers (signal-detection formula of the paper, z = 1.0152)

| Range R | CV | N levels | bits | Note |
|---|---|---|---|---|
| 60 | 0.083 | 26.3 | 4.72 | paper — reproduced |
| 175 | 0.083 | 33.2 | 5.05 | range as in trial 1, all spines |
| 60 | 0.06 / 0.14 | 35.6 / 16.4 | 5.15 / 4.03 | CA1 CV 0.10 ± 0.04 (Bromer et al. *PNAS* 2018) spans this |
| 60 | 0.46 | 6.2 | 2.63 | dentate gyrus control CV (Bromer et al. 2018) |
| 60 | 0.81 | 4.2 | 2.07 | CV of strength given size if log-SD 0.71 (Holler et al. 2021 via our Q-078, SS-0071) — what a scan could *read* if size is the only measurement |

The last row is the new argument the task tests properly: the number of synaptic states a scan can recover is bounded by the size → strength link, not by how precisely sizes match.

## Novelty search (Keenable, 2026-12-09)

- Samavat, Bartol, Harris, Sejnowski, *Neural Computation* 36(5):781 (2024): same CA1 data, Shannon entropy, 4.1–4.59 bits, 24 sizes; uncertainty given for their entropy (4.1 ± 0.39), not for the 10-pair median CV or for the range.
- Bromer et al., *PNAS* 115:2410 (2018): CA1 SDSA CV 0.10 ± 0.04; dentate 2.7 → 3.7 bits after LTP. Samavat et al., bioRxiv 2024.01.12.574766 (PubMed 38260636): dentate 2 → 3 bits.
- Karbowski & Urban, *Sci Rep* 2023 (doi:10.1038/s41598-023-49321-9): entropy of spine-size distributions 1.9–3.4 bits, different method.
- Dorkenwald et al., *eLife* 2022: L2/3 PyC synapse size = binary + analog; binary parts of dual connections correlated, analog parts not. No «bits» computed.
- iqmetrics.org, 2026-11-03, «How Much Data Can the Human Brain Store? What Was Measured»: traces «petabyte» to the press release; 4.7 bits × cortical synapses ≈ 88 TB. Arithmetic on totals, no precision analysis.
- Not found: a sampling interval for the 26 levels from 10 pairs; the dependence of N on how the range is taken; the across-trial measurement floor of the same open files; the bound set by the size → strength link; the same formula on cortex dual connections.

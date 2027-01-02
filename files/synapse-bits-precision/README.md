# Q-085: how precise is «4.7 bits per synapse», and how much of it could a scan read?

A recomputation from the open files of Bartol, Bromer, Kinney, Chirillo, Bourne, Harris and Sejnowski, «Nanoconnectomic upper bound on the variability of synaptic plasticity», *eLife* 4:e10778 (2015), doi:10.7554/eLife.10778, with the same formula applied to the open table of Dorkenwald et al., *eLife* 11:e76120 (2022). It reproduces the paper's median pair CV (0.083) and its 26.3 levels, and adds: an interval for the levels from ten pairs, the dependence on how the range is taken, the share of the pair CV explained by the authors' repeat segmentations, what a size reading would say about strength under a borrowed scatter (from our Q-078), and the cortical pairs. Protocol: `PROTOCOL.md` (committed before the new rows were computed). What we had seen before it is in `PROBE-task.md` and `PROBE-ideas-run.md`: the two probes recorded the pair identities, the gate value and per-file medians, the full ranges, the cortical counts, a preliminary repeatability estimate and an illustrative 4.2-level strength calculation from published numbers. Page: https://secondsubstrate.org/articles/synapse-bits-precision/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/synapse-bits-precision
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.9 or later; no packages to install.

The scripts replace files in `results/`. Keep an untouched copy for comparison.

```sh
sh run_all.sh     # 13 unit tests, then the analysis
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission. The first run downloads the authors' archive `suppfiles.tar.gz` (545 MB, from the address given in the paper) and the cortical table (0.3 MB, Zenodo) into `inputs/`, and stops if the SHA-256 of these two files or of the four measurement tables differs from the value in the script (the hashes of the extracted Blender file and of the Q-078 table are recorded in `summary.json`, not compared); if you already have the archive, set `BARTOL_TARBALL=/path/to/suppfiles.tar.gz`. The archive has no licence statement, so it is not redistributed here. The size-to-strength row reads `results/loo_P.csv` of our Q-078 bundle (from the repository, or from https://secondsubstrate.org/files/synapse-size-strength/results/loo_P.csv). After the downloads the run takes about 15 seconds; resampling uses a fixed seed, so the numbers come out the same.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Data, what we had seen, gate, rows R1–R5, the words fixed for the page, kill criteria; amendment A1 (wording, after the check) |
| `PROBE-task.md`, `PROBE-ideas-run.md` | The probes before the protocol (the task's own, and the one made when the task was proposed): what the four measurement files are, how the pairs were found, the numbers seen |
| `analysis.py` | Everything: downloads and hash checks, reading the tables and the Blender file, statistics, results |
| `test_q085.py` | Known-answer tests: the paper's 26.3 and 4.72, the numbers of Bromer et al. 2018 by the same formula, z, χ² quantiles, order-statistic coverage, percentiles, the Blender region reader, pair selection, the hash check |
| `run_all.sh` | Tests, then analysis |
| `results/pairs.csv` | The ten pairs a–j and the three pairs of the triplet k–m: axon, the two synapse names as in the authors' tables, pair mean head volume (µm³, mean of the four measurements), pair CV |
| `results/rows.csv` | The main result rows: range R, CV, levels N, bits, interval of bits where there is one; the log-spacing variant and the random-pair baselines are in `summary.json` |
| `results/summary.json` | All numbers, including the identification counts, the gate, resampling intervals as CV, N and bits, the measurement floor, the size-to-strength row, the cortical rows and the random-pair baselines |
| `sources.csv` | The pages we read (full texts of Bartol et al. 2015 and Dorkenwald et al. 2022, six figure images, the accepted manuscript of Samavat et al. 2024, an excerpt of Bromer et al. 2018, the Salk press release, the IQ Metrics article): address, date, SHA-256 of our saved copy. The copies are not published |

## How the pairs are found

The authors' tables (`spine_head_analysis.trial_N.dat`) list synapses as `dNNNp_syMMM` (dendrite NNN, synapse MMM) with no axon. In the Blender file `neuropil_recon.trial_1.blend` each axon object `aNNN` carries a list of named surface regions, among them the `dNNNp_syMMM` of the synapses it makes. `analysis.py` reads the printable strings of the file in order (as `strings -n 6` would) and gives each synapse name to the last axon object named before it; 451 synapses come out on 256 axons, each on one axon. Pairs are synapses with the same axon and the same dendrite prefix, both spines complete; one spine (`d000p_sy131P`) has a negative head volume in measurement file 1 only and is kept (see `PROBE-task.md`).

## Main numbers

Gate: median pair CV 0.0829, 26.3 levels, 4.72 bits (paper: 0.083, 26.3, 4.72). 95% bootstrap interval over the ten pairs: 12.5 to 42.3 levels, 3.65 to 5.40 bits. Range from the largest and smallest of the 287 complete spines (165 instead of 60): 32.8 levels, 5.04 bits. Measurement floor from the four segmentations: pair CV 0.019; median CV with it subtracted (sensitivity check) 0.081. Strength given size, if the Holler et al. 2021 leave-one-out scatter (log SD 0.7132) applied to single CA1 spines: 4.2 levels, 2.06 bits (nominal 1.30 to 2.49). Cortex, 160 two-synapse connections: median CV 0.314, 8.3 levels, 3.05 bits (2.88 to 3.33); random pairs 0.376 (cortex) and 0.360 (CA1).

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

`PROBE-task.md`, which this README, `PROTOCOL.md` and `analysis.py` cite as the record of what was seen before the protocol, was missing from this folder from 12 December 2026, when the files of the independent checks were withdrawn from publication. It is published again. The only change to it is the heading of its last section, which named the AI model that did the check and now reads "after the first pass of the independent check". No number, result or verdict changed.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: the address of the published file or folder on this site. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

A comment in `analysis.py` ("fixed in research/q-080-shiu-weight-noise/PROTOCOL.md") and the field `loo_source` of `results/summary.json` ("research/q-078-synapse-size-strength/results/loo_P.csv") keep paths of our working repository: they are code and recorded output, so they are not changed. The files are published as `/files/shiu-weight-noise/PROTOCOL.md` and `/files/synapse-size-strength/results/loo_P.csv`.

## Note (17 December 2026): the project's previous web address

In `analysis.py`, the address from which the script downloads `/files/synapse-size-strength/results/loo_P.csv` when its local copy is absent (as it is in this folder) used the project's previous web address; it now uses https://secondsubstrate.org. The file at the new address is the same, nothing else in the script changed, and nothing was recomputed. The note of 16 December leaves paths in code as they were; this address is changed because a reader who runs the script from this folder downloads from it.

## Note (2 January 2027)

The section "Run" now says that a run replaces files in `results/`. No code, data file, result or conclusion changed.

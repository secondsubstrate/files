# Q-078: how precisely do ten connections let synapse size predict synapse strength?

A recomputation from the Source Data of Holler, Köstinger, Martin, Schuhknecht and Stratford, "Structure and function of a neocortical synapse", *Nature* 591, 111–116 (2021), doi:10.1038/s41586-020-03134-2. It reproduces the slope and correlation of the paper's Figure 3 and adds three things we did not find in the material open to us (the main text is behind a paywall): an interval for the correlation from a bootstrap over connections, the leave-one-out prediction error, and a prediction interval. Protocol: `PROTOCOL.md` (committed before the new rows were computed). Page: https://secondsubstrate.org/articles/synapse-size-strength-ten-connections/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/synapse-size-strength
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.9 or later; no packages to install.

```sh
sh run_all.sh     # 20 unit tests, then the analysis; a few seconds
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission. Network access is needed once: `analysis.py` downloads two Source Data files from the journal's server into `inputs/` (they are served without subscription) and stops if their SHA-256 differs from the values in the script. The files are not redistributed here. The run rewrites `results/`; the bootstrap uses a fixed seed, so the numbers come out the same.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Data, what we had seen before writing it, the reproduction rule, the new rows, what the result does not show |
| `analysis.py` | Everything: download and hash check, reading the .xlsx files (zip and XML), statistics, results |
| `test_q078.py` | Known-answer tests: regression, rank correlation, t quantile, exact permutation P against brute force, prediction interval, leave-one-out, the .xlsx reader, the hash check |
| `run_all.sh` | Tests, then analysis |
| `results/reproduction.csv` | Journal value and our value for each quantity of Fig. 3c, Fig. 3f and Extended Data Fig. 6a; `reproduced` is true if within 5% (for a P value: if it rounds to the printed value); empty where the journal value is printed only in an image we did not read |
| `results/loo_P.csv` | Primary data set (Fig. 3c), one row per connection: `x` summed PSD area (µm²), `measured` mean EPSP (mV), and the prediction for that connection from the other nine by three predictors: `line` (least squares), `no_size` (mean of the other nine), `proportional` (line through zero); `ratio_line` = line / measured; `rel_error_line` = \|line − measured\| / measured |
| `results/loo_S.csv` | The same for the secondary data set (Extended Data Fig. 6a): `measured` is the summed synaptic current (nA) that the authors estimated with their compartmental model |
| `results/summary.json` | All numbers: reproduction, fit, correlations, bootstrap intervals, leave-one-out summaries, prediction intervals at the mean, smallest and largest observed area, correlations with each connection left out |
| `sources.csv` | The pages we read (journal article page, figure page, figure image, Reporting Summary, two citing papers): address, date, SHA-256 of our saved copy. The copies themselves are not published |
| `census/` (added 10 December 2026, task Q-087) | Census of published studies that measured both an electron-microscopic size and a physiological measure of the same synapses: [`census/README.md`](census/README.md), inclusion rule `census/RULE.md`, tables `census/census.csv` and `census/excluded.csv`, `census/count.py`, `census/sensitivity.py`, results, search log (the independent check is kept in our working repository) |

In the authors' file the summed area is labelled in µm³ (sheet "Fig. 3c", cell M2; sheet "eFig. 6a", cell B1). We use µm², as on the axis of the paper's Figure 3c.

The ten areas and strengths in `loo_P.csv` and `loo_S.csv` are from the authors' Source Data (Holler et al. 2021); a prediction error cannot be shown without the values it is computed from.

## Main numbers

Primary data set, ten connections: slope 7.967 ± 2.439 mV/µm² and Spearman correlation 0.733 (journal: 7.97 ± 2.44, 0.73). 95% interval of the Spearman correlation from a bootstrap over connections: 0.16 to 0.99. Leave-one-out relative error of the line: median 18%, largest 473%; ignoring size: median 63%. 95% prediction interval for a connection of average area: −0.12 to 2.22 mV around 1.05 mV; the measured strengths run from 0.15 to 2.25 mV.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md` and `census/README.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue or our drafts. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

`census/other_pages.csv` lists, in three rows, two of our drafts by their paths on the date of the census (`docs/drafts/q-080-shiu-screen-weight-noise.md`, `docs/drafts/q-085-synapse-bits-precision.md`). This is recorded data, so it is not changed; the drafts were later published as `/articles/shiu-screen-weight-noise/` and `/articles/synapse-bits-precision/`.

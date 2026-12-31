# Q-030: wiring or proximity? The Creamer et al. worm model split by distance

Does the connectome-constrained linear model of Creamer, Leifer & Pillow (bioRxiv 10.1101/2024.09.22.614271) beat its shuffled-connectome control for pairs of neurons that are far apart, or only for neighbours? Protocol: `PROTOCOL.md` (committed before any score was computed). Page: https://secondsubstrate.org/articles/worm-wiring-or-proximity/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/worm-wiring-or-proximity
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.12+ with `requirements.txt` (`mpi4py` is optional: the analysis stubs it if no MPI runtime is installed).

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
PY=.venv/bin/python sh run_all.sh    # inputs (pinned, SHA-256 checked) -> tests -> analysis, about 1 minute once the inputs are downloaded; a first run, with the downloads, takes longer
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission. `git` and network access are needed for the inputs.

`inputs.py` clones the authors' repository at commit `bba4330` (MIT), extracts the earlier model release from commit `ce99a49` with `git show`, and downloads the neuron-position atlas of Skuhersky et al. (2022) at commit `65967d8`. Nothing from these is redistributed here.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Pre-registered tolerance, intervals, bootstrap and verdict rules; dated changes at the end |
| `stats.py` | Correlation, cluster bootstrap over stimulated neurons, distance intervals, wiring classes, verdict, distance-preserving edge swap |
| `analysis.py` | Step 2 (reproduction with the authors' own functions) and step 4 (split by distance and wiring class) |
| `test_q030.py` | Unit tests on synthetic data |
| `rebuilt_map.py` | Later check, outside the protocol: rebuilds the measured maps from the public recordings and scores the same models on them |
| `results/reproduction.csv` | Raw and relative correlations of the three published models (STAMs, correlation matrix) |
| `results/by_distance.csv` | Connectome minus shuffled (and minus fully connected) by distance interval and wiring class, 95% cluster-bootstrap intervals, noise ceiling |
| `results/wiring_by_distance.csv` | Fraction of directly connected pairs per interval, real and shuffled masks |
| `results/exploratory_v3_*.csv` | Not pre-registered: the same on the earlier model release (the one behind the 92% figure) |
| `results/summary.json` | Headline numbers and the verdict |
| `results/rebuilt_map.csv` | The rows of `by_distance.csv` for `stams`, scored on the rebuilt maps; same columns |
| `results/rebuilt_map.json` | How many pairs of the published held-out map the rebuilt one matches, the main differences with intervals, relative correlations, the verdict |
| `results/step5_timing.txt` | Timing of one training step with the authors' code (why the refits were deferred) |

## Columns of `by_distance.csv`

`metric` (`stams` = stimulus-triggered average maps, the causal measure; `corr` = matrix of correlation coefficients); `subset`; `n_pairs` (ordered pairs with a held-out value); `n_stimulated` (columns resampled in the bootstrap; for the symmetric `corr` matrix these intervals are descriptive only); `r_connectome`, `r_shuffled`, `r_fully_connected` (Pearson r with held-out data); `delta_conn_minus_shuf` with `delta_ci_lo`/`delta_ci_hi` (95% cluster bootstrap over stimulated neurons, 2,000 resamples, seed 20261207) and `delta_pair_boot_lo`/`hi` (pair-level bootstrap, 500 resamples, secondary); `delta_conn_minus_full` with interval; `noise_ceiling_train_test_r` (correlation of train vs held-out measured STAMs within the subset, over pairs measured in both; a benchmark, not an upper bound); `relative_delta` (delta / noise ceiling).

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

`PROTOCOL.md` (a new entry under "Changes after the commit") and `results/step5_timing.txt` (a correction line at the end) now say that the planned refits of section 4 were one refit of the real connectome plus five distance-preserving shuffles (seeds 1–5), six fits, about 71 hours; the earlier entry and the timing note said three to five shuffles. The protocol entry also gives the two dates of Ravi's page: the start of his project (September 2026) and the step that reports locality (6 October 2026). The earlier texts are kept as they were. No computed result or verdict changed.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (31 December 2026): the held-out map rebuilt from the recordings

`rebuilt_map.py` builds the measured response maps again from the public recordings and scores the published models on them with the code of `analysis.py` and `stats.py`, unchanged. It is not part of `run_all.sh`. After `inputs.py`:

```sh
.venv/bin/python rebuilt_map.py    # a few minutes; downloads about 160 MB and needs about 2 GB of disk
```

- **Recordings.** `2025_creamer_lds.zip`, https://osf.io/download/2hdqk/ (the authors' OSF project `qxhjd`), SHA-256 `7a80fd4c241ba0023dfba17960dbe8d8411dfc6379d0b3cbac227b343e688f7d`. The script downloads the file and checks the hash. We do not redistribute the recordings.
- **Preparation.** The authors' own functions at commit `bba43302d50a4947804d98b01779856e648237cc`: start index 120, photobleach correction, filter size 2.
- **Split.** 80 recordings for training and 30 held out. The authors' example parameter file names 10 of the 30; the other 20 follow from their loader with our settings. Their files do not list the recordings behind the released models or maps.
- **Result.** The rebuilt held-out map matches 8,869 of the 11,010 published pairs to within 0.0001. Another 1,917 differ, and 224 have no value in the rebuilt map. We do not know the reason. The verdict under the rule in `PROTOCOL.md` is the same. The earlier result files are unchanged.

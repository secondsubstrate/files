# Q-083b: overlap of output synapses with the inputs of MN9 against the Shiu et al. (2024) screen

The fly brain model of Shiu et al. (*Nature* 634, 210–219, 2024) was validated on a screen of 106 cell types of the
feeding region; 14 made flies extend the proboscis. Q-032 compared the model's published MN9 rates with a path
predictor (P2); Q-083 found that the distance between cell bodies does not rank the screen above chance. Cell bodies
of fly neurons lie far from their synapses, so this folder tests a finer geometric baseline that is still blind to
wiring: the share of a type's output synapses that lie within 5 µm of a synapse onto MN9 made by another neuron, with
the type's own synapses onto MN9 (and its output sites within 1 µm of them) removed.

Protocol: `PROTOCOL.md` (committed in `921f4e5` before any overlap score was computed; changes listed at its end).

**Result (primary predictor O_frac_5).** AP 0.27, AUROC 0.78, 2 of the 11 highest-scoring types positive. Model minus
overlap: AP +0.45 (95% interval +0.19 to +0.61), AUROC +0.07 (−0.05 to +0.18). Overlap minus chance: AUROC +0.28
(+0.17 to +0.37). Verdict by the rule fixed in advance (rule 3): **overlap ranks the screen above chance; the model is
not distinguishable from it by AUROC** (it is better by AP). Overlap's AUROC is above P2's (0.69), not
distinguishably. The secondary variants (2 and 10 µm, count, Gaussian overlap, wider exclusion) and both sensitivity
runs agree. Post hoc: 6 of the 9 negative types among the top 11 make inhibitory direct connections onto MN9 —
geometry finds the neighbours of MN9 but not the sign of their effect.


## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/shiu-screen-overlap
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

**Running from the published folders.** The scripts find the folders they read from by the names those folders have in our working repository. Download this folder and [`shiu-screen-baselines/`](https://secondsubstrate.org/files/shiu-screen-baselines/README.md) and [`shiu-screen-distance/`](https://secondsubstrate.org/files/shiu-screen-distance/README.md) side by side, each into a folder named as on the site (see "Get the files" in each README), then add the repository names once, in the parent folder, and go into this folder:

```sh
ln -s shiu-screen-baselines q-032-shiu-screen-baselines
ln -s shiu-screen-distance q-083-shiu-screen-distance
cd shiu-screen-overlap
```

`run_all.sh` and `posthoc.py` overwrite the files in `results/`. To compare your numbers with ours, copy that folder after the checksum check and before the first run: `cp -R results results-published`. In `results/summary.json`, the time, `commit` and the hash of `ids.py` will differ from ours even if every number agrees.

Then, in this folder:

```sh
sh run_all.sh            # or PY=/path/to/python sh run_all.sh; Python 3.12+ with numpy; about 10 minutes on one core
python3 posthoc.py       # post-hoc descriptive numbers
```

`commit` in `results/summary.json` is the latest commit of our working repository at the time of the run (empty if you run outside Git); it does not identify the code that ran. The published run, made on 9 December 2026, used the corrected `ids.py` before the correction was committed, so the commit it names (`2223cb9ff`) still has the old ID parsing. The hashes under `scripts` are computed from the listed files when the summary is written. The standard run uses the supplied subset and does not run `fetch_synapses.py`. The published `ids.py` no longer matches its hash there because we reworded one docstring on 12 December; its code is the same.

`data/synapses_subset.csv.gz` is committed (423,247 rows). To rebuild it from the remote file, run
`fetch_synapses.py` with pyarrow (it reads about 1 GB of column chunks of a 2 GB parquet file by HTTP range and
checks the remote object's size, MD5 and generation first; `fetch_rerun.log` is the log of the run that made the
committed file, after the correction of `ids.py` on 9 December 2026 described at the end of `PROTOCOL.md`;
`fetch.log` is the log of the first run, made before that correction, which kept 423,416 rows). The annotation tables are Q-083's inputs (`../q-083-shiu-screen-distance/inputs.py`, downloaded and SHA-256
checked, not redistributed). Types, labels, model scores, P1 and P2 come from `../q-032-shiu-screen-baselines/`; the
metrics and bootstrap are Q-032's `metrics.py`, unchanged (same seed, same draws).

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | definitions, verdict rule, what was looked at before; changes after the commit |
| `fetch_synapses.py`, `fetch_rerun.log`, `fetch.log` | extraction of the synapse subset by HTTP range reads; the log of the run that made the committed file, and the log of the first run (before the `ids.py` correction) |
| `data/synapses_subset.csv.gz`, `.sha256` | links whose presynaptic neuron is screened or MN9, or whose postsynaptic neuron is MN9 (FlyWire 783 IDs; presynaptic point in nm) |
| `ids.py` | FlyWire 630 → 783 IDs by supervoxel (one neuron by nucleus) |
| `overlap.py` | output sites, exclusion of direct synapses, MN9 input points, overlap scores |
| `analysis.py` | metrics, bootstrap, verdict, descriptive numbers |
| `posthoc.py` | post-hoc descriptive numbers (`results/posthoc.json`) |
| `test_q083b.py` | tests on toy data |
| `run_all.sh`, `requirements.txt` | how to rerun |
| `results/overlap_by_type.csv` | one row per type: label, all overlap scores, links, sites, direct links, model, P1, P2 |
| `results/metrics.csv`, `results/bootstrap.csv` | point metrics; paired differences with 95% intervals |
| `results/summary.json` | everything above plus descriptive numbers, hashes, constants, time, commit |
| `run.log` | output of the run |

Licence: code MIT; `data/` and `results/` CC BY-NC 4.0 with attribution to Buhmann et al. (2021), Dorkenwald et al.
(2024), Schlegel et al. (2024), FlyWire, the Lee lab compilation of the FlyWire 783 synapse table, and Shiu et al.
(2024).

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

This README said that the committed `data/synapses_subset.csv.gz` has 423,416 rows and that `fetch.log` is the log of the run that made it. That was the first build. The committed file is the one rebuilt on 9 December 2026 after the correction of `ids.py`: 423,247 rows, SHA-256 of the uncompressed table `1fa429c4…e9b4`, log `fetch_rerun.log`, as `PROTOCOL.md`, `data/synapses_subset.sha256` and `results/summary.json` already said. The results were computed from this file; this correction of the README changes neither the data file nor any published result.

## Note (16 December 2026)

The scripts read files from the folders of other tasks by their names in our working repository (`../q-0…/`), which a reader who downloads the published folders does not have. The section "Run" now says which published folders are needed and how to give them those names. `publish.sh`, our internal script that copied this folder to the site, is no longer published here: it works only inside our working repository. No analysis code, data file or result changed.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue, our fact-check log or the address of the published file or folder on this site. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (17 December 2026): one interval bound

The summary at the top of this README gave the 95% interval of the AUROC difference, model minus overlap, as −0.05 to +0.19. That was the bound of the first run; after the correction of `ids.py` on 9 December 2026 it is +0.1848 (`results/bootstrap.csv`), so the interval now reads −0.05 to +0.18, as the article and the entry of 9 December at the end of `PROTOCOL.md` already said. The entry of 8 December in `PROTOCOL.md` records the first run and keeps +0.19. No data file or result changed.

## Note (2 January 2027)

In the section "Run", the setup of the folders now comes before the command that needs it and ends with the step into this folder. The section also says that a run overwrites `results/`, and what `commit` and the hash of `ids.py` in `results/summary.json` refer to. No code, data file, number or conclusion changed.

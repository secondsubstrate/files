# Q-083: distance from cell bodies to MN9 against the Shiu et al. (2024) screen

The fly brain model of Shiu et al. (*Nature* 634, 210–219, 2024) was validated on a screen of 106 cell types of the
feeding region; 14 made flies extend the proboscis. Our Q-032 compared how well the model's published MN9 rates and a
sum of connectome paths (P2) rank those 14 types. This folder adds a geometric baseline: the distance from the cell
bodies of each type to the cell bodies of the two MN9 motor neurons, as in our worm checks (Q-030, Q-037, Q-077),
where distance alone did as well as or better than wiring-based predictors.

Protocol: `PROTOCOL.md` (committed before any distance of a screened type was computed; changes listed at its end).

**Result (primary predictor: minus the smallest soma-to-soma distance, µm).** AP 0.13, AUROC 0.50, none of the 11
nearest types is positive. Model minus distance: AP +0.59 (95% interval +0.32 to +0.79), AUROC +0.35 (+0.12 to
+0.58). Distance minus chance: AUROC −0.004 (−0.155 to +0.137). Verdict by the rule fixed in advance (rule 2):
**the model ranks the screen better than distance**; distance does not rank it above chance. The secondary variants
(mean distance, anchor points) and the run without the one type that has no soma coordinates agree.


## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/shiu-screen-distance
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

**Running from the published folders.** The scripts find the folders they read from by the names those folders have in our working repository. Download this folder and [`shiu-screen-baselines/`](https://secondsubstrate.org/files/shiu-screen-baselines/README.md) side by side, each into a folder named as on the site (see "Get the files" in each README), then add the repository names once, in the parent folder, and go into this folder:

```sh
ln -s shiu-screen-baselines q-032-shiu-screen-baselines
cd shiu-screen-distance
```

Then, in this folder:

```sh
sh run_all.sh            # or PY=/path/to/python sh run_all.sh; Python 3.12+ with numpy
```

`inputs.py` downloads two annotation tables of github.com/flyconnectome/flywire_annotations (tag `v1.1.0`, FlyWire
630 — the model's IDs; and commit `a83b2776`, FlyWire 783, used only to check coordinates) and checks their SHA-256.
They are not redistributed (FlyWire data: CC BY-NC 4.0). The type table, labels, model scores and P2 are read from
`../q-032-shiu-screen-baselines/` (`data/screen_types.csv`, `results/scores_by_type.csv`), and the metrics and
bootstrap are Q-032's `metrics.py`, unchanged (same seed, same draws).

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | definitions, verdict rule, what was looked at before; changes after the commit |
| `inputs.py` | sources and SHA-256 of the inputs |
| `distance.py` | coordinates (voxels 4 × 4 × 40 nm → µm), per-type distances to MN9, Spearman |
| `analysis.py` | metrics, bootstrap, verdict, descriptive numbers, check against the 783 file |
| `test_q083.py` | tests on toy data |
| `run_all.sh`, `requirements.txt` | how to rerun |
| `results/distances_by_type.csv` | one row per type: label, neurons, neurons with soma, distances (µm), model score, P2 |
| `results/metrics.csv`, `results/bootstrap.csv` | point metrics; paired differences with 95% intervals |
| `results/summary.json` | everything above plus descriptive numbers, hashes of inputs and scripts, time, commit |
| `run.log` | output of the run |

Licence: code MIT; `results/` CC BY-NC 4.0 with attribution to Shiu et al. (2024), Schlegel et al. (2024) and FlyWire.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

The scripts read files from the folders of other tasks by their names in our working repository (`../q-0…/`), which a reader who downloads the published folders does not have. The section "Run" now says which published folders are needed and how to give them those names. `publish.sh`, our internal script that copied this folder to the site, is no longer published here: it works only inside our working repository. No analysis code, data file or result changed.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue, our fact-check log or the address of the published file or folder on this site. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (2 January 2027)

In the section "Run", the setup of the folders now comes before the command that needs it and ends with the step into this folder. No code, data file, number or conclusion changed.

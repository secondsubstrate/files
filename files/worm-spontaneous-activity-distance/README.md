# Q-075: does cell-body distance predict spontaneous-activity correlations as well as the signal propagation atlas? (*C. elegans*)

An open check of the comparison behind the last sentence of the abstract of Randi, Sharma, Dvali & Leifer, "Neural signal propagation atlas of *Caenorhabditis elegans*", *Nature* 623:406 (2023), doi:10.1038/s41586-023-06683-4, Fig. 6: "our measured signal propagation atlas better predicts the neural dynamics of spontaneous activity than do models based on anatomy". The figure has no bar for the distance between cell bodies; this check adds one. Protocol: `PROTOCOL.md` (committed before any spontaneous-activity value was correlated with a predictor; later changes are dated at its end). Page: https://secondsubstrate.org/articles/worm-spontaneous-activity-distance/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/worm-spontaneous-activity-distance
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.12+ with `requirements.txt`.

For the Python environment only, you can replace the `uv` line with `python3.12 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt`. Keep the remaining commands unchanged.

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
PY=.venv/bin/python sh run_all.sh    # inputs (pinned, SHA-256 checked) -> 20 tests -> analysis; about two minutes after the downloads
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission. Network access is needed for the inputs (about 41 MB).

**What a run from this bundle gives.** The main rows use kernel-derived correlations built with the authors' own code from their 1.1 GB archive (`authors_code/`). That intermediate file is not in the bundle, because the archive carries no licence that lets us pass it on. Without it `analysis.py` uses the average kernels stored in the `wormneuroatlas` package and writes to `results_package_kernels/`; its `comparison.csv` should equal our `results/comparison_package_kernels.csv`, and its `reproduction.csv` the `package` rows of ours. To reproduce the main rows, rebuild the file as `authors_code/README.md` describes.

`inputs.py` downloads two archives of spontaneous-activity recordings from the authors' OSF repository (doi:10.17605/OSF.IO/E2SYT; no licence stated), the `wormneuroatlas` 0.0.7.3 wheel from PyPI (GPL-3.0-or-later; kernels, q-values, synapse counts) and the Skuhersky et al. (2022) position atlas at commit `65967d8`. Nothing from these is redistributed here: `results/pairs.csv` lists the pairs with their atlas distance but no value computed from the recordings or the package.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Question, inputs, matrices, reproduction gate, new rows, verdict rules; dated changes at the end, including the failed first reproduction attempt and the second one |
| `stats.py` | Spontaneous-activity matrix, kernel-derived correlations (the authors' steps), weighted statistics, node bootstrap, cross-validation over neurons, verdict |
| `analysis.py` | Reads the inputs, reproduces the values of Fig. 6, computes the new rows |
| `test_q075.py` | 20 unit tests on synthetic data |
| `inputs.py` | Downloads the pinned inputs and checks their SHA-256 |
| `authors_code/` | How the kernel-derived correlations were built with the authors' libraries: script, list of the 113 wild-type recordings, workarounds |
| `results/reproduction.csv` | The values of Fig. 6 for each kernel source (`authors_code`, `package`) and each spontaneous-activity matrix (`mean`, `as_written`, each recording alone), with the authors' values |
| `results/comparison.csv` | The new rows: every statistic with its 95% node-bootstrap interval |
| `results/comparison_as_written.csv` | The same table with the spontaneous-activity matrix as the authors' function computes it |
| `results/comparison_package_kernels.csv` | The same table with the package kernels (what a run from this bundle reproduces) |
| `results/sensitivity.csv` | The primary comparison under five variants, and one added after the independent check |
| `results/fold_sensitivity.csv` | Not pre-registered: the cross-validated distance spline under 200 other fold assignments |
| `results/pairs.csv` | The 2,418 pairs: neuron names, atlas distance, distance interval, membership of frame K and of the two top-6 sets |
| `results/summary.json` | Verdicts, gate, frames, chosen drivers, the primary numbers |

## Columns

`reproduction.csv`: `kernels` (source of the kernel-derived correlations), `S` (`mean`: average over the recordings in which both neurons are labelled; `as_written`: sum divided by the number of recordings plus one, as `Funatlas.get_signal_correlations` at pumpprobe `1dbc5e0` computes it; `recording_171720_only`, `recording_140320_only`), `predictor` (`synapse_count`, `kernels_all_driven`, `kernels_top6`, `kernels_top9`), `ours`, `authors` (value in their plotting script), `within_0.05`, `n_ordered_pairs` (each unordered pair counts twice), `gate_passed` (synapse count and all-driven both within 0.05 for this row's kernels and S).

`comparison*.csv` and `sensitivity.csv`: `frame` (`A`: pairs with a spontaneous-activity correlation and an atlas distance; `K`: those that also have an all-driven kernel-derived correlation), `atlas_predictor` (`atlas_all`, `atlas_top6_in` chosen on the same matrix it is scored on, `atlas_top6_cv` chosen on pairs outside the fold of one of the pair's neurons; empty for frame A), `subset` (`all`, `near` < 10 µm, `middle` 10–15 µm, `far` ≥ 15 µm), `statistic`, `value`, `lo`, `hi` (95% percentile interval, 10,000 resamples of neurons, seed 20261208), `n_pairs`, `n_neurons`, `n_valid_resamples` (resamples in which the statistic is defined; fewer than 10,000 only for partial correlations in small sets). Statistics: `r_` Pearson and `rho_` Spearman correlation of the spontaneous-activity correlation with the atlas predictor (`atlas`), the cross-validated spline of distance (`dist_spline_cv`), minus the distance (`minus_dist`) or the symmetrised synapse count (`synapse`); `delta_r_atlas_minus_dist` = `r_atlas` − `r_dist_spline_cv` (the pre-registered primary statistic when `atlas_predictor` is `atlas_all`, frame K, subset `all`); `delta_rho_atlas_minus_dist` = `rho_atlas` − `rho_minus_dist`; `delta_r_atlas_minus_synapse`; `partial_rank_…` and `partial_pearson_atlas_given_dist`: correlation with the atlas predictor after a spline of distance is removed from both. In `sensitivity.csv`, `variant` is `raw_traces`, `as_written`, `recording_171720_only`, `pairs_without_synapse`, `package_kernels` or `posthoc_finite_q_only` (not pre-registered: without the six pairs that have no q-value of 0.05 or less in either direction; the authors' mask keeps missing q-values).

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (2 January 2027)

The section "Run" gave the size of the downloads as about 13 MB; it is about 41 MB. It also gives a way to set up Python without `uv`. No code, data file, result or conclusion changed.

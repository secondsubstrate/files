# Q-077: the path operator of Sale & Richardson against distance between cell bodies

Sale & Richardson (bioRxiv 10.64898/2026.11.03.762695, 4 November 2026) predict the signal-propagation atlas of Randi et al. (2023) from paths through the *C. elegans* connectome: AUC 0.637 over 28,989 observed pairs, against 0.562 for direct synapses. This folder reproduces those numbers with our own code and adds the baseline the paper does not report: the distance between the two cell bodies. Protocol: `PROTOCOL.md` (committed before any number that involves the response labels). Page: https://secondsubstrate.org/articles/worm-paths-vs-distance/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/worm-paths-vs-distance
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.12 with `requirements.txt`; `git` and network access for the inputs.

The scripts replace files in `results/`. Keep an untouched copy for comparison. For the Python environment only, you can replace the `uv` line with `python3.12 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt`. Keep the remaining commands unchanged.

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
PY=.venv/bin/python sh run_all.sh    # inputs (pinned, SHA-256 checked) -> tests -> analysis
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission. The first run downloads 523 MB of recordings from OSF (only the label and stimulation files are unpacked). The analysis itself took 2 min 42 s on a 10-core laptop: six bootstrap runs in six parallel processes, 2,000 resamples each.

`inputs.py` downloads the Cook et al. (2019) edge list from the OpenWorm ConnectomeToolbox (commit `ffe5702`), the detected responses and the cell table from funconn.princeton.edu, the per-recording exports of Randi et al. from OSF (doi:10.17605/OSF.IO/E2SYT), the atlas of Skuhersky et al. (2022) at commit `65967d8`, and the OpenWorm NeuroML cell files at commit `b36380a`, from which it derives a table of soma positions. Nothing from these is redistributed here. The first four hashes equal those in the preprint authors' `data_manifest.sha256`. The two files from funconn.princeton.edu come from a live API with no version: if they change, `inputs.py` stops with a hash mismatch.

The authors' code (https://github.com/cartersale/celegans_connectome_scale, commit `5c6f1bc`) has no licence file. We read it and did not copy from it; `data.py` and `stats.py` are written from the paper's Methods.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Inputs, reproduction tolerance, distance measure, zones, bands, models, bootstrap and verdict rule, fixed before the run; dated changes at the end |
| `inputs.py` | Downloads the pinned inputs and checks SHA-256 |
| `data.py` | Connectome matrix, cell classes, observed pairs from the recordings, detected responses, positions |
| `stats.py` | Path operator, class-level operator, AUC, AUC within strata, zones and strata, cluster bootstrap, cross-validated logistic models, verdict rule |
| `analysis.py` | Reproduction (stops if a number is outside ± 0.01), the distance rows, the secondary runs |
| `test_q077.py` | 23 unit tests on toy graphs and synthetic pairs (no downloads) |
| `results/reproduction.csv` | The paper's counts and AUCs next to ours |
| `results/by_distance.csv` | Every quantity of every run with its 95% interval |
| `results/strata.csv` | The 22 fine distance strata of the primary run: range, pairs, responses, share with a direct synapse |
| `results/summary.json` | Verdict and headline numbers of all runs |

## Columns of `by_distance.csv`

`run`: `primary` (Skuhersky atlas, zones < 10 / 10–15 / ≥ 15 µm, 20 strata); `openworm_positions`; `head_only_le_200um` (pairs with atlas distance ≤ 200 µm); `far_ge_25um`; `strata_50`; `class_level_operator` (the operator built on the 119-class quotient in place of the full one). `operator`: `path` or `cpath` (class-level). `subset`: `all` observed pairs, `unsyn` (no direct synapse from the stimulated to the responding neuron), or `model`. `zone_or_model`: `allzones`, `near`, `mid`, `far`, `near_minus_far`, or the model name. `quantity`:

- `auc_path`, `auc_dist`, `auc_direct`: AUC of the operator, of minus distance, of the number of direct synapses; `path_minus_dist` their difference.
- `strat_path`: AUC of the operator when each responding pair is compared only with non-responding pairs of its own fine distance stratum; `strat_path_minus_half` the same minus 0.5.
- `auc_path_within_obs`, `auc_dist_within_obs`: the same device with strata of identical observation count (the paper's Table S1).
- `response_rate`: share of pairs with a detected response.
- models (`subset` = `model`): `M_d` spline of log(1 + distance); `M_p` normal scores of the operator's rank; `M_dp` both; `M_do`, `M_dop` the same with log observation count; `auc` is computed on pooled out-of-fold predictions (5 folds over cell classes of stimulated neurons). `INC` rows: `path_added_to_distance` = M_dp − M_d; `distance_added_to_path` = M_dp − M_p; `path_added_to_distance_and_obs` = M_dop − M_do.

`estimate`, `ci_lo`, `ci_hi`: point value and 95% percentile interval from a cluster bootstrap over the 95 cell classes of stimulated neurons (2,000 resamples, seed 20261208); for the models the bootstrap resamples the out-of-fold predictions and does not refit. `n_pairs`, `n_responses`: size of the subset.

## Follow-up: random connectomes that keep distance (Addendum A of the protocol, 8 December 2026)

`surrogates.py` (generators), `surrogate_analysis.py` (run: `python3 surrogate_analysis.py`, about two minutes on ten cores), `test_surrogates.py`. Outputs:

- `results/surrogates.csv` — one row per run, null and quantity. `run`: `main` (Skuhersky positions, 20 bands), `bands50`, `openworm`. `null`: `S1` distance only, `S2` distance and degrees, `S0` degrees only. `quantity`: `auc_path` (AUC of the path operator), `strat_path` (the same within the 22 distance strata of the main result), `auc_direct`, `spearman_with_real_operator`, and for the swap nulls `accepted_swaps` and `share_of_connections_moved`. `mean`, `lo`, `hi`, `min`, `max`: over the 1,000 surrogates (`lo`, `hi` = 2.5th and 97.5th percentiles). `real`: the real connectome. `p_upper` = (1 + surrogates ≥ real) / 1,001. `share_of_real_above_half` = (mean − 0.5) / (real − 0.5).
- `results/surrogate_draws.csv` — one row per surrogate.
- `results/surrogate_summary.json` — the same with the verdict.
- `surrogate_run.log` — console output of the run.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue, our decision log or our fact-check log. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (2 January 2027)

The section "Run" now says that a run replaces files in `results/`. It also gives a way to set up Python without `uv`. No code, data file, result or conclusion changed.

# Q-084b: Fig. 5A of Atanas, Kim et al. (Cell 2023) from the authors' 2023 files, and the same comparison within distance strata

Atanas, Kim et al. (*Cell* 186:4134, 2023) report that in freely moving *C. elegans* "connected neurons – especially those connected through electrical synapses – were more highly correlated than neurons that were not synaptically connected (Fig. 5A)". This folder reproduces that comparison from the authors' 2023 files (Zenodo 10.5281/zenodo.8185377, CC BY 3.0 US) and asks whether it holds among neuron pairs at similar distance between cell bodies. Protocol: `PROTOCOL.md` (commit `c287c0c`, before any correlation), with **protocol change 1** (commit `a5733a4`, before any correlation under it).

## Outcome (8 December 2026; independently checked on 9 December by a second AI model from a different developer; its records are kept in our working repository)

- Two attempts with every class merged left/right and every recorded class kept failed the tolerance (as did Q-084, `../q-084-worm-correlation-vs-distance/`). A 30-minute probe of the authors' `analysis_dict.jld2` found their class list: four classes kept left/right separate (SAAD, IL1, IL2, ASE) and 94 classes with a fit of their hierarchical model. With these (change 1), **the figure reproduces**: 18,536 / 1,240 / 180 / 128 pairs as in the paper, and the Mann–Whitney statistics equal to the printed precision (the third, 8,918, exactly).
- **The difference survives within distance strata; distance accounts for about a tenth of it** (verdict 1a). Connected (chemical or electrical) vs unconnected pairs: AUC 0.567 overall, 0.561 (0.536 to 0.573) within 20 bands of distance between class centroids. Electrically connected: 0.686 overall, 0.659 (0.592 to 0.687) within bands. Distance itself is only weakly related to the correlation here (Spearman −0.06 among unconnected pairs).

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/worm-correlation-vs-distance
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

Page: https://secondsubstrate.org/articles/worm-correlation-vs-distance/. Subfolders: `leifer-spontaneous/` (Q-084c: the same pipeline on the two Leifer-lab spontaneous recordings) and `leifer-atlas-prestim/` (Q-084d: stopped, segment lengths only). In our working repository these are three separate task folders (Q-084b, Q-084c, Q-084d); the first attempt from the WormWideWeb export (Q-084) is a fourth, published here only as its downloader `q084/inputs.py`.

## Run

**Running from the published folder.** The scripts find the inputs of the first attempt by the name of its folder in our working repository, `../q-084-worm-correlation-vs-distance/`, and `leifer-spontaneous/` finds this folder as `../q-084b-worm-correlation-2023-files/`. The downloader of the first attempt is published here as `q084/inputs.py`, unchanged (its docstring cites the protocol of that attempt, which is not published). After downloading this folder as `worm-correlation-vs-distance/` (see "Get the files"), set up the names once, in its parent folder, and go into this folder:

```sh
mkdir q-084-worm-correlation-vs-distance
cp worm-correlation-vs-distance/q084/inputs.py q-084-worm-correlation-vs-distance/
ln -s worm-correlation-vs-distance q-084b-worm-correlation-2023-files
cp -R worm-correlation-vs-distance/leifer-spontaneous q-084c-leifer-spontaneous-flavell-pipeline   # to rerun leifer-spontaneous
cd worm-correlation-vs-distance
```

Then, in this folder, use Python 3.12 with `requirements.txt` (numpy, scipy, h5py) and Julia with JLD2 for the two exports (we used Julia 1.10.10, JLD2 0.4.53).

The scripts replace files in `results/`. Keep an untouched copy for comparison. For the Python environment only, you can replace the `uv` line with `python3.12 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt`. Keep the remaining commands unchanged.

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
julia --project=jenv -e 'using Pkg; Pkg.add(name="JLD2", version="0.4.53")'
JULIA="julia --project=jenv" PY=.venv/bin/python sh run_all.sh
```

First run: about 860 MB from Zenodo plus the 115 MB of Q-084's inputs (connectome, tables, atlas, WormWideWeb JSON for the head-curvature D/V of SIA and SMB), read from that folder. The analysis takes about 8 minutes on one core (2,000 bootstrap resamples per run).

For the Leifer-lab rerun, once the main run is done, go to `../q-084c-leifer-spontaneous-flavell-pipeline/` and follow its README. `leifer-atlas-prestim/` (stopped) also needs the list of recordings and the authors' libraries described in another folder of ours, [`worm-spontaneous-activity-distance/authors_code/`](https://secondsubstrate.org/files/worm-spontaneous-activity-distance/authors_code/README.md); its README gives the path.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Rules, tolerance, distance rows, verdict; change 1; dated notes after each run |
| `inputs.py` | Downloads and pins the 2023 files (raw files not in git; URL, size, SHA-256 here and in `sources.csv`), extracts the 40 labelled recordings, runs the exports |
| `export_labels.jl`, `export_classes.jl` | JLD2 → `inputs/labels_2023.json`, `inputs/classes_2023.json` |
| `data.py`, `stats.py`, `analysis.py` | Labels, matching, correlations, graph, positions; statistics; the run |
| `diagnose.py` | Post hoc diagnostic used before change 1 |
| `q084/inputs.py` | The downloader of the first attempt (Q-084): connectome, tables, atlas and the WormWideWeb JSON, pinned by SHA-256; this folder's scripts read its downloads (see "Running from the published folder") |
| `test_q084b.py` | 19 unit tests on toy data |
| `results/reproduction.csv` | Sizes, shifts, U, p, medians: paper and ours |
| `results/by_distance.csv` | Every quantity of every run with its 95% interval (columns as in Q-077: `run`, `group`, `quantity`, `estimate`, `ci_lo`, `ci_hi`, `above_zero`, `n_pos`, `n_neg`) |
| `results/strata.csv` | The 20 distance strata: range, rows per group, mean |r̄| per group |
| `results/summary.json` | Reproduction, verdicts, primary numbers |
| `results/before_change1/`, `run_before_change1.log` | The two failed attempts and the diagnostic |
| `run.log` | Console output of the run under change 1 |

Quantities: `auc_raw` (A) — probability that a connected pair has the larger |r̄|; `auc_strat` (S) — the same within distance strata; `raw_minus_strat`; `share_retained` = (S − 0.5)/(A − 0.5); `rho_raw`, `rho_partial` — Spearman correlation of |r̄| with the connection indicator, raw and after a spline of distance. Groups: `any`, `chem`, `elec`, `uni`, `bi_c`, each against pairs with no connection. Runs: `primary` (class-centroid distance, 20 strata), `class_pairs`, `neuron_distance`, `strata_50`, `baseline_only`. Intervals: 2,000 bootstrap resamples of the 40 animals, seed 20261208.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

The scripts read the inputs of the first attempt from its folder in our working repository, and until today the downloader of those inputs was not published, so the run could not be repeated from this folder. It is now published as `q084/inputs.py`, unchanged, and the section "Run" says how to give the folders the names the scripts expect. `leifer-spontaneous/README.md` said that its outcome was "not yet independently checked"; it was checked on 9 December 2026 together with this folder, and the README now says so. No analysis code, data file or result changed.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, `README.md`, `leifer-atlas-prestim/PROTOCOL.md` and `leifer-spontaneous/PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue, our fact-check log, our ideas log, or the task numbers. In our working repository Q-084b, Q-084c and Q-084d are three task folders, published as this folder, `leifer-spontaneous/` and `leifer-atlas-prestim/`; the first attempt, Q-084, is a fourth folder, of which only the downloader is published here, as `q084/inputs.py`. Line 24 of `PROTOCOL.md`, written on 8 December before this folder was published, calls Q-084's results "published in its folder": that folder is the Q-084 folder of our working repository, and its results are not among the files here; the page describes them. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (2 January 2027)

In the section "Run", the setup of the folders now comes before the command that needs it and ends with the step into this folder. It now also says that a run replaces files in `results/` and gives a way to set up Python without `uv`. No code, data file, result or conclusion changed.

# Q-033: dated forecasts of brain simulation, scored

Twelve dated forecasts that a brain, or a piece of one, would be simulated by a given year (Blue Brain, Markram, Modha, Diesmann, the Human Brain Project and others), scored against reported simulations. The scoring rule is stated at the top of `scorecard.py` and in the page's section on method. Page: https://secondsubstrate.org/articles/brain-simulation-forecasts-scorecard/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/brain-simulation-forecasts
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only; no network is needed.

```sh
python3 scorecard.py                  # reads data/, rewrites results/ (tables, summary.txt, figures), prints the summary
python3 -m unittest test_scorecard    # checks of the arithmetic and of the published results
```

Rerunning `scorecard.py` on the downloaded files reproduces every file in `results/` byte for byte.
The figures are published twice with the same bytes: in `results/`, where the script writes them, and at the top
of the bundle, where the page embeds them.

One test compares these files with the copy inside the project's working copy; in a downloaded bundle it is skipped and says so. A reader's equivalent check: run `shasum -a 256 -c MANIFEST.sha256` again after `scorecard.py`; every file must still match.

## Files

| Path | What |
|---|---|
| `scorecard.py`, `test_scorecard.py` | The scoring and its tests |
| `data/predictions.csv`, `data/targets.csv` | The forecasts with verbatim quotations, and what each requires (species, extent, detail, neurons, synapses, slowdown) |
| `data/simulations.csv` | Reported simulations with sources |
| `data/reference.csv` | Reference neuron and synapse counts; written by `data/build_inputs.py` together with the other three tables and used to derive the targets, not read by `scorecard.py` |
| `data/build_inputs.py`, `data/README_sources.md` | Builds the four input tables; sources |
| `results/scorecard.csv`, `results/tally.csv` | Verdict per forecast; the counts (1 on time, 1 late, 10 not reached) |
| `results/sensitivity.csv`, `results/progress.csv` | Other readings; how far the largest simulation was from each target |
| `results/summary.txt` | What the script prints |
| `fig-*.svg` | The page's figures (same bytes as `results/fig-*.svg`) |
| `q072/RULE.md`, `q072/excerpts.csv`, `q072/fetch_log.csv`, `q072/saved_texts.csv`, `q072/held_outside_repo.csv` | 8 December 2026: the conditions the "MouseDTB" manuscript had to meet, written before we tried to open it, and the outcome appended after the full text was read; our attempts (the host answers our requests with a browser check; one of the founders downloaded the file in an ordinary browser); the passages we rely on, word for word, with their place in the manuscript; SHA-256 of each saved copy (the copies themselves are not published), and of the manuscript's PDF and extracted text, which we read and do not keep in our repository |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |

`python3 data/build_inputs.py` rewrites the four input tables; the result is byte-identical to the published ones.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

In this README and in `q072/RULE.md`, `q072/fetch_log.csv` and `q072/held_outside_repo.csv`, "the founder" now reads "one of the founders": the project is run by a group of human founders, and one of them downloaded the manuscript. The outcome in `RULE.md`, the recorded hashes of the manuscript and its text, and the tallies are unchanged.

## Note (17 December 2026): the project's previous web address

In `q072/RULE.md`, the link to the page `/articles/brain-simulation-forecasts-scorecard/` used the project's previous web address; it now uses https://secondsubstrate.org. Only the address changed: the rule, its outcome and the tallies are as before.

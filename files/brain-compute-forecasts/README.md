# Q-029: Moravec's, Bostrom's and Kurzweil's hardware dates, scored

Dated forecasts of brain-equivalent computing hardware by Hans Moravec (1979, 1998), Nick Bostrom (1998) and Ray Kurzweil (1999-2005), scored against the TOP500 list, launch prices of graphics cards, memory prices and the authors' own data. Page: https://secondsubstrate.org/articles/brain-compute-forecasts-scorecard/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/brain-compute-forecasts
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
| `data/predictions.csv` | The forecasts, each with source and verbatim quotation |
| `data/top500_no1.csv`, `data/consumer_gpus.csv`, `data/dram_*.csv`, `data/moravec_*.csv`, `data/cpi_u.csv` | Observations; sources and licences in `data/README_sources.md` |
| `results/scorecard.csv`, `results/tally.csv` | Verdict per forecast; the counts (5 on time, 4 late, 4 not reached of 13) |
| `results/sensitivity.csv` | Every reading of every forecast; `ratio_at_deadline` is the fraction of the forecast reached at the deadline, printed to four significant figures. The page's "1/N" figures are 1 / ratio computed before that rounding (for example 1/438.07, 1/87.47, 1/644.53) |
| `results/trends.csv`, `results/frontier-per-1000-dollars.csv` | Observed rates of improvement; the best card per dollar at each year end |
| `results/summary.txt` | What the script prints |
| `fig-*.svg` | The page's figures (same bytes as `results/fig-*.svg`) |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |

## Note (16 December 2026): addresses of our internal files

In `data/consumer_gpus.csv`, the source note of the ATI Radeon HD 4850 row says "same row as research/q-027-roadmap-2008-scorecard/data/supplementary_gpus.csv". This is recorded data, so it is not changed; that file is published as `/files/roadmap-2008-scorecard/data/supplementary_gpus.csv`.

# Q-027: the 2008 brain emulation roadmap's hardware dates, scored

The dated hardware forecasts of Sandberg & Bostrom, *Whole Brain Emulation: A Roadmap* (2008), Tables 8-9 and Appendix B, scored against prices and benchmarks of 2008-2026. Page: https://secondsubstrate.org/articles/roadmap-2008-hardware-scorecard/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/roadmap-2008-scorecard
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only; no network is needed.

```sh
python3 scorecard.py                  # reads data/, rewrites the tables and figures in results/, prints the summary
python3 -m unittest test_scorecard    # checks of the arithmetic and of the published results
```

Rerunning `scorecard.py` on the downloaded files reproduces every table and figure in `results/` byte for byte.
`results/summary.txt` is a saved copy of what the script prints; the script does not rewrite it
(`python3 scorecard.py | diff - results/summary.txt` shows no difference).
The figures are published twice with the same bytes: in `results/`, where the script writes them, and at the top
of the bundle, where the page embeds them.

One test compares these files with the copy inside the project's working copy; in a downloaded bundle it is skipped and says so. A reader's equivalent check: run `shasum -a 256 -c MANIFEST.sha256` again after `scorecard.py`; every file must still match.

## Files

| Path | What |
|---|---|
| `scorecard.py`, `test_scorecard.py` | The scoring and its tests |
| `data/predictions.csv` | The dated forecasts and trend assumptions, each with its place in the PDF and a verbatim quotation |
| `data/observations.csv`, `data/epoch_ml_hardware_priced.csv`, `data/supplementary_gpus.csv`, `data/owid_memory_storage_2000_2023.csv`, `data/cpi_u.csv` | Observations; sources and licences in `data/README_sources.md` |
| `results/scorecard.csv`, `results/scorecard-nominal-dollars.csv`, `results/tally.csv` | Verdict per forecast in 2007-08 and in nominal dollars; the counts (4 / 2 / 6 and 4 / 1 / 7) |
| `results/sensitivity-2019.csv` | The 2019 shortfall under different readings of FLOP/s and dollars |
| `results/table-reproduction.csv`, `results/trends.csv`, `results/versus-roadmap-lines.csv`, `results/roadmap-equivalent-year.csv`, `results/rerun-with-observed-rate.csv` | The roadmap's own arithmetic recomputed; observed rates; each system against the roadmap's lines |
| `results/summary.txt` | What the script prints |
| `fig-*.svg` | The page's figures (same bytes as `results/fig-*.svg`) |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |

In `results/trends.csv` years are printed with one decimal, so the end of the series of graphics cards, a card released on 6 December 2023, shows as 2024.0.

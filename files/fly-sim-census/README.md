# Q-026: fly-brain simulations posted in autumn 2026, a census and five reruns

Every preprint or record we could find that ran a simulation on a *Drosophila* connectome and was first posted between
1 September and 6 December 2026 (74 works), with what each says it did, and the records of five attempts to rerun the code
behind one stated number. Method: `PROTOCOL.md`. Page: https://secondsubstrate.org/articles/fly-connectome-simulations-census-2026/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/fly-sim-census
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only; no network is needed (licence and commit lookups come from the cache
`raw/github_cache.json`).

```sh
python3 build_census.py               # writes results/census.csv, results/screening.csv, results/summary.txt, results/census_table.md
python3 -m unittest test_census       # 9 tests; one compares with the site copy in our working copy and is skipped in a download
```

The script writes into `results/`; the same three tables are published at the top of the bundle, where the page links
to them. After a run, `results/census.csv`, `results/screening.csv` and `results/summary.txt` must be byte-identical to
`census.csv`, `screening.csv` and `summary.txt` (`cmp results/census.csv census.csv`). `results/census_table.md` is the
table as it appears on the page and is not published separately. `summary.txt` holds the page's counts: 74 works, 59
with a single author, 59 first posted as Zenodo records, 27 and 31 that say nothing about a comparison with randomised
wiring or with real flies.

## What a reader can and cannot rerun here

- **The census** is rebuilt from `raw/sources.json` (the stored titles, abstracts and metadata) and `coding.py` (our
  coding; a test checks that every quoted claim is a verbatim part of the stored text).
- **The five reruns** (`repro/C01`, `C02`, `C07`, `C08`, `C09`) are records, not a rerunnable package: each folder has
  `TARGET.md` (the number and the tolerance, fixed before the run), `RESULT.md` (what we ran and what came out) and the
  output files. The code is the authors' own, from their repositories or archives at the commit or version named in each `RESULT.md`; rerunning it
  takes from minutes to hours per work. `reproductions.csv` gives the five outcomes (four reproduced, one outside the
  tolerance). `repro/WALK.md` says how the five were chosen.

## Files

| Path | What |
|---|---|
| `PROTOCOL.md` | Search, inclusion rule, coding fields, the rule for choosing reruns; amendments at the end |
| `census.csv`, `screening.csv`, `summary.txt` | The 74 works with 27 coded fields; every screened record with its decision; the counts |
| `reproductions.csv`, `repro/` | The five reruns |
| `build_census.py`, `coding.py`, `test_census.py` | The builder, the coding, the tests |
| `raw/` | Stored search results and metadata (`sources.json`), duplicates and versions on Zenodo, extra texts, the GitHub cache |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (25 December 2026): the GitHub link for RELIC returned 404

Work C71 (RELIC): on 25 December 2026 the GitHub address in column `code` of `census.csv` returned HTTP 404. The code is still public: the archive in the Zenodo record <https://doi.org/10.5281/zenodo.24898025> carries the commit we recorded on 6 December 2026 (`1aa5c07496c7`). We added this to column `note` and kept the GitHub URL we used on 6 December in column `code`. No classifications, counts or results changed.

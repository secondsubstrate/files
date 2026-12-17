# Q-036: the "40% of neuroscientists" number

What the survey by Zeleznikow-Johnston, Kendziorra & McKenzie (PLOS ONE 2025, doi:10.1371/journal.pone.0326920) asked, a recount from its open data, and a coded table of 26 texts that retell the number. Page: `/articles/survey-40-percent-neuroscientists/`. Method fixed in `PROTOCOL.md` before any retelling was collected.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/survey-40-percent
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## What a reader can rerun from these files

Python 3.12 with numpy, scipy and diptest for the recount; the rest needs only the standard library.

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
mkdir -p raw && curl -fsSL -o raw/memory_survey_data_public.csv https://osf.io/bas2u/download   # the authors' response file, from OSF
.venv/bin/python analyze.py                 # stops unless the file's SHA-256 is the one pinned in analyze.py; -> results/summary.json, results/distribution.csv
python3 coding/agreement.py                 # two coders + reconciliation + overrides -> coding/final_codes.csv, coding/agreement.json
.venv/bin/python -m unittest test_q036      # 12 tests
```

`analyze.py` rewrites `results/` byte for byte: medians 41, 62 and 40; 312 respondents, 226 and 223 answers; the dip
tests under each rule for answers of exactly 0 and 100. `coding/agreement.py` rewrites the final codes and the agreement
(159 of 182 cells). In `coding/agreement.json`, `cells_overridden_after_review` counts the entries of `coding/overrides.csv` (two), one of
which restates a value without changing it; one code was changed.

The tests that need what the bundle does not carry are skipped and say why: the two tests that rebuild the retellings table from the saved page texts (other authors' texts, not
republished, so `retellings/build_table.py` cannot be rerun; the 26 texts are the rows of `retellings/retellings.csv`),
the test of the page's source, and the test of the order of commits in our repository, which is private.


**Saved texts.** We do not republish other authors' texts, so the checks of our quotations against them cannot be rerun from this folder. `retellings/saved_texts.csv` lists the saved page texts in `retellings/texts/` (not the survey's question file and the two articles in `raw/`, which are downloaded from OSF and the journals): for each file the SHA-256 and size of our copy and, where our fetch log records them, the address it was fetched from, the date and the method (added 7 December 2026 by `tools/saved_texts.py` of our repository). The hashes were computed on 7 December 2026 from the copies we hold, not at the moment of download. The hash is of our saved copy, that is, of the text as extracted by the method named; a page fetched again today will usually give different bytes, so the hash identifies our copy and is not a way to verify a new download.

## The full pipeline (in our working copy)

These are the steps as we ran them. Several need files that are not republished (other authors' texts, raw model answers) or our repository (`render_table.py` writes into the page's source; `publish.sh` copies the files to the site), so a reader cannot run all of them; see the section above.

```sh
uv venv -p 3.12 .venv && uv pip install -r requirements.txt   # numpy, scipy, diptest
.venv/bin/python analyze.py                 # recount -> results/summary.json, results/distribution.csv
python3 retellings/build_table.py          # passages cut from retellings/texts/ -> retellings.csv, screening.csv
python3 coding/agreement.py                # two coders + reconciliation -> final_codes.csv, agreement.json
.venv/bin/python -m unittest test_q036     # checks (recount test skipped without the packages)
sh publish.sh                              # copies to site/public/files/survey-40-percent/, refreshes the page table
```

The OSF response file (`raw/memory_survey_data_public.csv`, SHA-256 pinned in `analyze.py`) and question PDF are from https://osf.io/bas2u and https://osf.io/agkrn. The saved page texts (`retellings/texts/`) are kept for checking quotes and are not republished, so `build_table.py` and the quote test run only in the full working copy; the published files contain the resulting table.

## Files


This table describes our working copy. A file that is not in `MANIFEST.sha256` is not published (saved texts of other authors, raw model answers, search responses).

| Path | What |
|---|---|
| `PROTOCOL.md` | Method, written and committed before the search |
| `analyze.py`, `results/` | Recount: medians, quartiles, shares, dip test, cohorts |
| `retellings/candidates.csv`, `search_log.md`, `fetch.py`, `import_keenable.py`, `fetch_log.csv` | Search and retrieval |
| `retellings/build_table.py`, `retellings.csv`, `screening.csv` | Included texts and the passage carrying the number; reasons for exclusion |
| `coding/codebook.md`, `codes_a.csv`, `codes_b.csv`, `*_round2.csv` | The two independent codings (round 2: four texts added after the review) |
| `coding/reconciliation.csv`, `overrides.csv`, `final_codes.csv`, `agreement.json` | Decisions on disagreements, one change after review, final codes, agreement |
| `render_table.py` | Writes the table into the page from the CSVs |

## Beginning and end of saved copies against the live pages (2026-12-07)

A saved copy can lose its opening or closing part without any mark. For the copies behind our conclusions that something is absent (the 13 screening exclusions that say a text gives no number from this survey), the pages were fetched again on 7 December 2026 and lined up with the saved copies by `tools/compare_saved_with_live.py`: 13 copies, 13 with the same beginning and end as the live page (what the live page has beyond the copy is navigation, headers and footers; each case is described in `retellings/head_tail_check.csv`), 0 whose page could not be read that day by either route and which were checked only from the inside (the copy runs from the title to the end of the text). No copy was found to have lost its beginning or end, and no conclusion changes. Limits: a missing middle is only visible as a lower `shared` value, which we read for the lowest cases and found to be markup and line-break hyphenation; for pages closed to direct download the second reading came from the same page reader as the first.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

`test_q036.py` still names `docs/backlog.md`: it looks for that file two folders up only to tell whether it runs inside our working repository; in a downloaded copy of this folder the file is absent and the tests that need the repository are skipped. This is code, so it is not changed.

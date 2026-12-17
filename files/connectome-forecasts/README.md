# Q-058: dated forecasts of brain mapping, scored

Dated forecasts and goals for mapping a brain's wiring, scored against published maps. Rules: `RULES.md` (fixed before collection; later changes to how they were applied are listed at its end). Page: https://secondsubstrate.org/articles/connectome-forecasts-scorecard/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/connectome-forecasts
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only; no network is needed.

```sh
python3 scorecard.py                  # reads data/, rewrites results/ (tables, summary.txt, figures), prints the summary
python3 -m unittest test_scorecard    # checks of the arithmetic, the quotations and the published results
```

Rerunning `scorecard.py` on the downloaded files reproduces every file in `results/` byte for byte.
The figures are published twice with the same bytes: in `results/`, where the script writes them, and at the top
of the bundle, where the page embeds them.

One test compares these files with the copy inside the project's working copy; in a downloaded bundle it is skipped and says so. A reader's equivalent check: run `shasum -a 256 -c MANIFEST.sha256` again after `scorecard.py`; every file must still match.

## Files

| Path | What |
|---|---|
| `scorecard.py`, `test_scorecard.py` | The scoring and its tests |
| `RULES.md` | The scoring rules |
| `data/forecasts.csv`, `data/targets.csv`, `data/maps.csv` | Forecasts, what each requires, and the maps with the date of first public report; written by `data/build_inputs.py` |
| `data/sources/*.txt` | The saved passage behind every quotation (one file per forecast and per map; all listed in `MANIFEST.sha256`); a test checks each quotation against its passage |
| `ABSTRACT_SEARCH.md`, `abstract_search.py`, `test_abstract_search.py`, `abstract_search/` | The search of conference abstract volumes for earlier first reports (added 7 December 2026): the rule, the script, its tests, the list of volumes with the SHA-256 of each downloaded file, the search log and what the readers read. The volumes themselves (about 1 GB) are not republished; `python3 abstract_search.py fetch CACHE` downloads them from the organisers and needs `curl` and `pdftotext`. The scorecard does not need them |
| `checks/second_verdicts.csv` | The second model's blind verdicts (the prompts and findings of the independent check are kept in our working repository) |
| `results/scorecard.csv`, `results/tally.csv`, `results/not_due.csv` | Verdict per forecast; the counts (5 on time, 5 late, 2 not reached of 12 due; 6 not yet due) |
| `results/sensitivity.csv`, `results/agreement.csv` | Other readings; our verdicts against the second model's blind ones (12 of 14) |
| `results/summary.txt` | What the script prints |
| `fig-*.svg` | The page's figures (same bytes as `results/fig-*.svg`) |
| `q072/RULE.md`, `q072/excerpts.csv`, `q072/fetch_log.csv`, `q072/saved_texts.csv`, `q072/check_excerpts.py` | 8 December 2026: the conditions written before we opened the optic-lobe data archive and three light-microscopy sources that the page had named as not examined; the verbatim passages used; what was fetched and how; SHA-256 of each saved copy (the copies are not published, so `check_excerpts.py` has nothing to check outside our working copy and says so); the second model's check of these edits and of the MouseDTB edit on the brain-simulation scorecard, two passes (records kept in our working repository) |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |

`python3 data/build_inputs.py` rewrites the three input tables; the result is byte-identical to the published ones. `RULES.md` says the rules were fixed before collection and refers to the history of our repository, which is private: a reader can check the arithmetic and the quotations, not that order.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (17 December 2026): the project's previous web address

In `q072/RULE.md`, the link to the page `/articles/connectome-forecasts-scorecard/` used the project's previous web address; it now uses https://secondsubstrate.org. Only the address changed: the rules, their outcome and the tallies are as before.

# Q-035: *Permutation City* against AI as of December 2026

Eleven elements of Greg Egan's novel read against what is documented in deployed products, research experiments and
institutions around AI. Page: https://secondsubstrate.org/articles/permutation-city-ai-column/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/permutation-city-ai-column
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only.

```sh
python3 check_rows.py                 # checks data/rows.csv against the labelling rules, prints the labels and the count of rows that change status
python3 -m unittest test_check_rows   # 12 tests
```

Expected: eleven rows; nine change status (eight D, one U); R = 0, N = 2; no forecasts.

## Files

| Path | What |
|---|---|
| `rows.csv` (= `data/rows.csv`) | The eleven rows: the novel's reference, label, sources, exact quotations, what each source does not show |
| `check_rows.py`, `test_check_rows.py` | The checker and its tests |
| `ROWS_AND_LABELS.en.md` | The list of elements and the labelling rules in English (see below) |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |

`ROWS_AND_LABELS.en.md` states the list of elements and the labelling rules that were fixed before the sources were collected, with the later deviations at its end. The working document in which they were fixed is kept in our repository and is not republished. That it was committed before the sources were collected rests on the history of our repository, which is private.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `ROWS_AND_LABELS.en.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue or our decision log. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

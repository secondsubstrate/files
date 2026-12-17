# Q-052: the legal map, and Oregon's funeral-service law

Two things: a new word-for-word reading of Oregon's funeral-service law (ORS chapter 692, OAR chapter 830, ORS 97.170-97.200), and a map that puts the results of this and five earlier notes in one table by stage. Page: https://secondsubstrate.org/articles/legal-map/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/legal-map
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only.

```sh
python3 check_table.py                # checks every quotation against sources/, validates both readings, prints their agreement, rewrites data/table.csv
python3 check_table.py --quotes       # quotations only
python3 -m unittest test_check_table  # 14 tests
```

`check_table.py` prints the number of answers on which the two readers agree, which is the figure the page gives, and
rewrites `data/table.csv` byte for byte.

## Files

| Path | What |
|---|---|
| `texts.csv` (= `data/texts.csv`) | One row per text: verbatim quotations, dates, links |
| `reading_a.csv`, `reading_b.csv` (= `data/…`) | The two independent readings |
| `final.csv` (= `data/final.csv`) | Differences settled by the letter of the rules, with the reason; differences left open stay in the table as two answers |
| `table.csv` (= `data/table.csv`) | The merged table shown on the page; written by `check_table.py` |
| `sources/` | The saved official texts the quotations are checked against. `sources/SHA256SUMS` and `SHA256SUMS.check` pin the Secretary of State's PDF compilation of chapter 830, which is not republished; `fetch_sources.sh` downloads that one PDF and checks it (the SHA-256 of the saved texts themselves are in `MANIFEST.sha256`) |
| `READING_RULES.en.md` | The reading rules in English (see below) |
| `check_table.py`, `test_check_table.py`, `data/make_texts.py` | The checker, its tests, and the script that wrote `texts.csv` |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |
| `map.csv`, `map_answers.csv`, `map_cells.csv` (= `data/…`), `data/map_table.md` | The map as shown on the page; every coded answer the map shows, with the value expected in the note's own table; the wording of each cell |
| `build_map.py`, `test_build_map.py` | Builds the map and checks every coded answer against the notes' tables |

The page links to the tables at the top of the bundle; `check_table.py` reads the same files from `data/`. Both sets are published and are byte-identical; the commands above download both.

`READING_RULES.en.md` states the rules under which the questions, the allowed answers and the choice of texts were fixed before the answers were written. The working document in which they were fixed is kept in our repository and is not republished. That the rules were committed before the answers rests on the history of our repository, which is private: a reader can check the table against the rules, not that order.

## Checking the map against the notes

`build_map.py` compares the 116 coded answers on the map with the tables of the six notes. The table of this note is in
this bundle; the other five are in their own bundles. Download them next to this one, so that the folders
`state-personhood-laws/`, `neural-data-laws/`, `anatomical-gift-hipaa/`, `brain-bank-consent-forms/` and
`oregon-assisted-dying-preservation/` stand beside `legal-map/` (each bundle's README gives the same three download lines; only
`data/table.csv`, or `data/texts.csv` for `state-personhood-laws`, is needed from each):

```sh
cd ..
for b in neural-data-laws anatomical-gift-hipaa brain-bank-consent-forms oregon-assisted-dying-preservation; do
  curl -fsS --create-dirs -o $b/data/table.csv https://secondsubstrate.org/files/$b/data/table.csv
done
curl -fsS --create-dirs -o state-personhood-laws/data/texts.csv https://secondsubstrate.org/files/state-personhood-laws/data/texts.csv
cd legal-map
python3 build_map.py                  # checks the 116 answers, rewrites data/map.csv and data/map_table.md
python3 -m unittest test_build_map    # 8 tests; two need the page's Markdown source and are skipped outside our working copy
```

Without the five tables `build_map.py` stops and says which are missing. In `READING_RULES.en.md` the expected-answer columns are attributed to `map_cells.csv`; the bracketed
note in its Part A says they are in `map_answers.csv`.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `READING_RULES.en.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

`test_build_map.py` still names `docs/backlog.md`: it looks for that file two folders up only to tell whether it runs inside our working repository; in a downloaded copy of this folder the file is absent and the tests that need the repository are skipped. This is code, so it is not changed.

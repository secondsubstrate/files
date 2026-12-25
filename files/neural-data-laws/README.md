# Q-046: neural-data laws read against a preserved brain

Thirteen texts on neural or brain data (eight enacted texts from six US states, one US federal bill, two Chilean texts, the EU's GDPR and a UNESCO recommendation) read word for word against one case: a brain preserved after legal death, scanned for its structure, and a model built from the scan. Page: https://secondsubstrate.org/articles/neural-data-laws-and-preserved-brains/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/neural-data-laws
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only.

```sh
python3 check_table.py                # checks every quotation against sources/, validates both readings, prints their agreement, rewrites data/table.csv
python3 check_table.py --quotes       # quotations only
python3 -m unittest test_check_table  # 11 tests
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
| `sources/` | The saved official texts and excerpts the quotations are checked against. `sources/SHA256SUMS` holds the SHA-256 of the original files some of these texts were made from; the SHA-256 of the saved texts themselves are in `MANIFEST.sha256` |
| `READING_RULES.en.md` | The reading rules in English (see below) |
| `check_table.py`, `test_check_table.py`, `data/make_texts.py` | The checker, its tests, and the script that wrote `texts.csv` |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |

The page links to the tables at the top of the bundle; `check_table.py` reads the same files from `data/`. Both sets are published and are byte-identical; the commands above download both.

`READING_RULES.en.md` states the rules under which the questions, the allowed answers and the choice of texts were fixed before the answers were written. The working document in which they were fixed is kept in our repository and is not republished. That the rules were committed before the answers rests on the history of our repository, which is private: a reader can check the table against the rules, not that order.

The checker also prints two counts of the page's summary (since 7 December 2026; before that they had to be counted by hand): of the 13 texts, eight US texts have a provision that says which neural data they cover (CA, CO, CT, MT, VT-145, DE, US-MIND, CA-AB1883), and seven of them require a measurement of nervous-system activity (all but MT, which also covers data "captured by neurotechnologies" and data associated with neural activity, while excluding nonneural information about its downstream physical effects). These are the page's eight US texts that say which neural data they cover: six define "neural data", Delaware lists such data as a category of sensitive data, and Montana defines "neurotechnology data". The counts are taken from the quoted provisions in column `neural_definition` of `texts.csv`; the rule is in `definition_counts` in `check_table.py`.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `READING_RULES.en.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

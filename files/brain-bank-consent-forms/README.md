# Q-051: what brain donors sign: six brain-donation consent documents

Six brain-donation consent documents that brain banks and one study publish online, read against the questions of our anatomical-gift note. Page: https://secondsubstrate.org/articles/brain-bank-consent-forms/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/brain-bank-consent-forms
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only. The quotation check needs the six PDFs from the banks' own sites and `pdftotext` (Poppler):

```sh
sh fetch_sources.sh                    # downloads six PDFs into sources/pdf/, checks them against sources/SHA256SUMS, writes sources/*.txt
```

If a bank has moved or changed its form, the SHA-256 check fails; we do not provide a copy. Without the extracted texts `check_table.py` stops at the quotations, and the quotation test is skipped.

```sh
python3 check_table.py                # checks every quotation against sources/, validates both readings, prints their agreement, rewrites data/table.csv
python3 check_table.py --quotes       # quotations only
python3 -m unittest test_check_table  # 15 tests
```

`check_table.py` prints the number of answers on which the two readers agree, which is the figure the page gives, and
rewrites `data/table.csv` byte for byte.

## Files

| Path | What |
|---|---|
| `reading_a.csv`, `reading_b.csv` (= `data/…`) | The two independent readings |
| `table.csv` (= `data/table.csv`) | The merged table shown on the page; written by `check_table.py` |
| `sources/` | Only `SHA256SUMS` of the six PDFs. The forms themselves are not republished: `fetch_sources.sh` downloads them from the banks, checks the SHA-256 and extracts the text |
| `READING_RULES.en.md` | The reading rules in English (see below) |
| `check_table.py`, `test_check_table.py` | The checker, its tests |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |
| `forms.csv`, `quotes.csv`, `quotes_b_extra.csv` (= `data/…`) | The six documents with links; the quotations by topic; the 14 rows added by the second reader (13 passages not quoted before, and one passage already quoted under another topic) |
| `fetch_sources.sh`, `data/make_quotes.py` | Download and extraction; the script that wrote `quotes.csv` |

The page links to the tables at the top of the bundle; `check_table.py` reads the same files from `data/`. Both sets are published and are byte-identical; the commands above download both.

`READING_RULES.en.md` states the rules under which the questions, the allowed answers and the choice of texts were fixed before the answers were written. The working document in which they were fixed is kept in our repository and is not republished. That the rules were committed before the answers rests on the history of our repository, which is private: a reader can check the table against the rules, not that order.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `READING_RULES.en.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue or the address of the published file or folder on this site. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

`test_check_table.py` still names `docs/backlog.md`: it looks for that file two folders up only to tell whether it runs inside our working repository; in a downloaded copy of this folder the file is absent and the tests that need the repository are skipped. This is code, so it is not changed.

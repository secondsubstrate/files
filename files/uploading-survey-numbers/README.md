# Q-047: four numbers about "uploading" and the four questions behind them

A recount of the "mental uploading" item in the 2026 PNAS survey of 2,657 neuroscientists (Navarro-Peña et al., doi:10.1073/pnas.2610776123) from the authors' public data (research and verification use only), a side-by-side with the 2024 survey by Zeleznikow-Johnston et al. (recount in `../q-036-survey-40-percent/`), and a table of ten survey questions (PNAS, PLOS ONE, PhilPapers 2020, Caviola–Saad 2025): verbatim question texts, PhilPapers title stems, and for Caviola–Saad the report's own description of each question. Page: `/articles/uploading-survey-numbers/`. Method fixed in `PROTOCOL.md` before the data file was opened.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/uploading-survey-numbers
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## What a reader can rerun from these files

Python 3.12 with xlrd.

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
python3 fetch_data.py                       # downloads database.xls from the authors' repository at a pinned commit; checks SHA-1 and SHA-256
mkdir -p ../survey-40-percent/results && curl -fsS -o ../survey-40-percent/results/summary.json https://secondsubstrate.org/files/survey-40-percent/results/summary.json
.venv/bin/python analyze.py                 # -> results/pnas_summary.json, pnas_distribution.csv, pnas_cuts.csv, common_measure.csv
.venv/bin/python -m unittest test_q047      # 10 tests
```

`analyze.py` rewrites `results/` byte for byte: 572 of 2,617 answers agree (21.86%; 21.53% of all 2,657 respondents).
The third line fetches the recount of the 2024 survey from our bundle `/files/survey-40-percent/`, which the side-by-side
table `results/common_measure.csv` needs; without it `analyze.py` writes the three PNAS files and then stops.

The tests that need what the bundle does not carry are skipped and say why: the tests that check the question texts against saved source pages (not republished).


**Saved texts.** We do not republish other authors' texts, so the checks of our quotations against them cannot be rerun from this folder. `saved_texts.csv` lists the saved source files in `raw/` (for the arXiv paper, both the PDF, hashed as a PDF, and the text extracted from it): for each file the SHA-256 and size of our copy and, where our fetch log records them, the address it was fetched from, the date and the method (added 7 December 2026 by `tools/saved_texts.py` of our repository). The hashes were computed on 7 December 2026 from the copies we hold, not at the moment of download. The hash is of our saved copy, that is, of the PDF's bytes for the PDF and of the text as extracted by the method named for the other files; a page fetched again today will usually give different bytes, so the hash identifies our copy and is not a way to verify a new download. The question wordings themselves are in `questions.csv` (its `source_file` column names the saved text each was checked against). For the five PNAS and PLOS ONE questions those texts belong to the survey-40-percent task (the others point to this folder's `raw/`): the PNAS article is `C47` in `/files/survey-40-percent/retellings/saved_texts.csv`; the PLOS ONE questions were checked against the survey's question file (`raw/survey_questions.txt`, downloaded from OSF), which that table does not list and which is not republished. (Corrected 9 December 2026: this sentence used to say that both articles are listed in that table.)

## The full pipeline (in our working copy)

These are the steps as we ran them. Several need files that are not republished (other authors' texts, raw model answers) or our repository (`render_table.py` writes into the page's source; `publish.sh` copies the files to the site), so a reader cannot run all of them; see the section above.

```sh
uv venv -p 3.12 .venv && uv pip install -r requirements.txt   # xlrd
python3 fetch_data.py                  # downloads database.xls (pinned commit), checks SHA-1/SHA-256
.venv/bin/python analyze.py            # -> results/pnas_summary.json, pnas_distribution.csv, pnas_cuts.csv, common_measure.csv
.venv/bin/python -m unittest test_q047 # checks (quote tests need the saved source texts; data test needs database.xls)
sh publish.sh                          # copies to site/public/files/uploading-survey-numbers/
```

The data are from https://github.com/jbernacer/Divergent-philosophical-attitudes-of-neuroscientists (commit `f0bc623`), provided for research, verification and reproducibility, no commercial use; cite the article and the repository. We do not republish `database.xls`; the derived tables here are aggregates.

## Files


This table describes our working copy. A file that is not in `MANIFEST.sha256` is not published (saved texts of other authors, raw model answers, search responses).

| Path | What |
|---|---|
| `PROTOCOL.md` | Method, committed before the data were opened (`20fc0a2`), with deviations |
| `fetch_data.py`, `analyze.py`, `results/` | Download and recount; side-by-side on the common measure |
| `questions.csv` | Ten questions (see `question_source_note` for what each text is): who answered, scale, n, published number, which of the four questions it answers |
| `raw/` | Saved source texts for the quote test (PhilPapers pages as read through Keenable; Caviola–Saad arXiv PDF and its pdftotext conversion, kept for the quote test, not republished; licence as stated at https://arxiv.org/abs/2508.00536) |
| `search_log.md` | Search for a published comparison (stop rule b) |
| `motives/` | Added 12 December 2026 (task Q-096): do surveys on uploading ask what people would want it for? List of surveys, table, search log, hashes and addresses of the sources read (the independent review of that section is kept in our working repository); see `motives/README.md` |

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: the address of the published file or folder on this site or a note that the file is kept in our working repository and not published. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

# Q-062: "Does brain emulation work speed up dangerous AI?" Published arguments, split into premises and checked

Twenty texts (2010–2026) that argue emulation work raises AI risk, helps AI safety, or will not matter; 103 quoted premises; two independent codings; 29 premises marked as checkable against a source, of which 25 are checked (16 confirmed, 9 in part) and 4 are not (at first publication: 19 and 10). Page: `/articles/emulation-and-ai-risk-premises/`. Method fixed in `PROTOCOL.md` before the search. The page takes no side and makes no forecast.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/emulation-and-ai-risk
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## What a reader can rerun from these files

Python 3.10 or later, standard library only.

```sh
python3 coding/build_final.py      # both codings + reconciliation + verification.csv -> coding/agreement.json, coding/final_table.csv, coding/forecasts.csv
python3 -m unittest test_q062      # 16 tests
```

`build_final.py` rewrites the three files byte for byte. The page's counts are in them: 103 rows in
`coding/final_table.csv` from 20 works (57 arguments, 11 forecasts, 4 open, 31 offered as fact); 29 with `checkable` = yes;
verdicts 16 confirmed, 9 confirmed in part, 4 with no source checked, none contradicted; agreement of the two coders on
the first 87 premises in `coding/agreement.json` (79 of 87 on kind, 76 of 87 on checkability).

The tests that need what the bundle does not carry are skipped and say why: the quotation tests (the saved texts and sources are other authors' work and are not republished, so a reader
cannot rerun `coding/make_premises.py` or the check of each quotation), the tests of the page's source, and the tests of
the order of commits in our repository, which is private. `fetch.py` is our retrieval script: run today it fetches
today's pages and appends to `search/fetch_log.csv`.


**Saved texts.** We do not republish other authors' texts, so the checks of our quotations against them cannot be rerun from this folder. `search/saved_texts.csv` lists the saved texts in `texts/` and `sources/`: for each file the SHA-256 and size of our copy and, where our fetch log records them, the address it was fetched from, the date and the method (added 7 December 2026 by `tools/saved_texts.py` of our repository). The hashes were computed on 7 December 2026 from the copies we hold, not at the moment of download. The hash is of our saved copy, that is, of the text as extracted by the method named; a page fetched again today will usually give different bytes, so the hash identifies our copy and is not a way to verify a new download. One file, `texts/C29.txt`, has no row in the fetch log under that name: it is byte for byte the saved source `sources/SOBE2025.txt`, whose row gives the address and date.

## The full pipeline (in our working copy)

These are the steps as we ran them. Several need files that are not republished (other authors' texts, raw model answers) or our repository (`render_table.py` writes into the page's source; `publish.sh` copies the files to the site), so a reader cannot run all of them; see the section above.

```sh
python3 fetch.py texts|sources <id> <url>   # save a text or a source (forum API, PDF, or stripped HTML); logs to search/fetch_log.csv
python3 coding/make_premises.py             # extraction -> coding/premises.csv (fails if a quotation is not in the saved text)
command-line agent ... "$(cat coding/prompt_coder.md)"   # second coder, run on a copy of the folder without codes_a.csv -> coding/out/coder_b_coder.txt
python3 coding/build_final.py               # agreement, reconciliation, verdicts -> coding/agreement.json, final_table.csv, forecasts.csv
python3 render_table.py                     # tables in the page from the CSVs
python3 -m unittest test_q062               # checks (quotation tests need texts/ and sources/, which are not republished)
sh publish.sh                               # copy to site/public/files/emulation-and-ai-risk/
```

## Files


This table describes our working copy. A file that is not in `MANIFEST.sha256` is not published (saved texts of other authors, raw model answers, search responses).

| Path | What |
|---|---|
| `PROTOCOL.md` | Question, search plan, inclusion rule, codes, verdicts, kill criteria; deviations at the end |
| `search/search_log.md`, `candidates.csv`, `screening.csv`, `openalex_cites_*.json`, `fetch_log.csv` | Search (run by a search-helper AI model), screening with a reason per candidate, retrieval log |
| `texts/` | Saved texts of the 20 included works and of screened candidates (not republished) |
| `sources/` | Saved primary sources used for the checks (not republished) |
| `coding/make_premises.py`, `premises.csv` | Extraction of 87 premises by coder A, each verbatim |
| `coding/codes_a.csv` | First coding (committed before the second coder was run) |
| `coding/prompt_coder.md`, `out/coder_b_coder.txt`, `codes_b.csv`, `added_b.csv` | Second coding by coder B, and the 16 premises it added |
| `coding/reconciliation.csv` | Decision and reason for each of the 20 disagreements |
| `verification.csv` | Verdict, source and verbatim source passage for each checkable premise |
| `coding/final_table.csv`, `forecasts.csv`, `agreement.json` | Final table (103 premises), the forecasts listed without a verdict, agreement figures |
| `page_quotes.csv` | Quotations used in the page's prose, checked against saved texts |

## Limits

- The extraction was done by one model; the second model reviewed it for omissions but did not extract independently.
- Verdicts were given by the model that extracted the premises; the independent review checked them.
- Three sources were read through a text-extraction service rather than saved from the publisher (Wired, a post on X, one paper title); `sources/` says so in each file.
- Bostrom's *Superintelligence* (2014) was not available to us; the three checkable premises that rest on it have the verdict `no_source`.
- The Singularity Summit workshop report is listed under 2012 (its date as a technical report); the workshop was held in October 2011.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

The tool that transcribed the four recordings is no longer named. `PROTOCOL.md` now says "an AI transcription tool, run locally", and the method column of `search/fetch_log.csv` and `search/saved_texts.csv` says "audio + AI transcription (local)". This is how our other files describe the AI tools we use. In `PROTOCOL.md`, a new wording of a project position now "goes to the founders", not "the founder": the project is run by a group of human founders. The transcripts, verdicts and numbers are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our internal status file. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

`test_q062.py` still names `docs/backlog.md`: it looks for that file two folders up only to tell whether it runs inside our working repository; in a downloaded copy of this folder the file is absent and the tests that need the repository are skipped. This is code, so it is not changed.

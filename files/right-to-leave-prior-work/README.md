# Q-045: essay #1 ("The right to leave") against prior work it did not cite

Search, screening and a two-coder comparison of 22 texts (21 from the search; a 22nd, Farzulla's *Stakes Without Voice*, added later the same day, see PROTOCOL.md, Deviations) with the essay's five principles (P1–P5); corrections to the essay. Pages: `/articles/right-to-leave-prior-work/` (the comparison) and `/articles/right-to-leave/` (corrected essay). Method fixed in `PROTOCOL.md` before the search.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/right-to-leave-prior-work
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## What a reader can rerun from these files

Python 3.10 or later, standard library only. The starting point is the two published codings,
`coding/codes_a.csv` and `coding/codes_b.csv` (110 cells each: 22 works by 5 principles).

```sh
python3 coding/agreement.py        # -> coding/agreement.json (cells 110, exact_agreement 0.773 = 85 of 110, cohen_kappa 0.652), coding/disagreements.csv
python3 coding/build_final.py      # reconciliation + overrides -> coding/final_table.csv
python3 -m unittest test_q045      # 9 tests
```

Both scripts rewrite their outputs byte for byte. `coding/agreement.json` also gives the agreement on whether a work
speaks to a principle at all (101 of 110, 92%, kappa 0.81). After the JSON, `coding/agreement.py` prints the figures for the first 21 works alone (81 of 105 cells, kappa 0.65; silent
against any other code, 97 of 105, kappa 0.83: the 22nd work, C51, is left out). `coding/build_final.py` prints the works
that conflict on deletion (Q2: six) or on changing a mind (Q5: five), two of them on both, nine distinct works. Both lines
were added on 7 December 2026; before that a reader had to compute them.

Do not run `coding/parse.py` or `coding/run_coder.py` (the latter is kept in our working repository): they need the coders' raw answers and a model service, which are
not in the bundle (`parse.py` now refuses to run without them; before 7 December 2026 it overwrote the two codings with
empty tables). `search/fetch.py` is our retrieval script: run today it fetches today's pages, some of which have
changed or gone, and appends to `search/fetch_log.csv`.

The tests that need what the bundle does not carry are skipped and say why: the quotation tests (the saved texts are other authors' work and are not republished), the test of the page's
source, and the test of the order of commits in our repository, which is private.


**Saved texts.** We do not republish other authors' texts, so the checks of our quotations against them cannot be rerun from this folder. `search/saved_texts.csv` lists the saved texts in `texts/`: for each file the SHA-256 and size of our copy and, where our fetch log records them, the address it was fetched from, the date and the method (added 7 December 2026 by `tools/saved_texts.py` of our repository). The hashes were computed on 7 December 2026 from the copies we hold, not at the moment of download. The hash is of our saved copy, that is, of the text as extracted by the method named; a page fetched again today will usually give different bytes, so the hash identifies our copy and is not a way to verify a new download. Two files have no row in the fetch log, so their address and date are blank in the table: `LG` (six pages of one site saved in one file; each page's address stands at its head in our copy) and `T01` (a paper cited in the essay). In two rows the address field carries a note in brackets, as in the log.

## The full pipeline (in our working copy)

These are the steps as we ran them. Several need files that are not republished (other authors' texts, raw model answers) or our repository (`render_table.py` writes into the page's source; `publish.sh` copies the files to the site), so a reader cannot run all of them; see the section above.

```sh
python3 search/fetch.py                 # curl candidates to raw/ (gitignored) and texts/
python3 search/import_keenable.py <keenable_json> URL=ID ...   # for pages that block curl
# (the independent codings were run by a script that calls the two models; it is kept in our working repository)
python3 coding/parse.py                 # -> coding/codes_a.csv, codes_b.csv (quote check column)
python3 coding/agreement.py             # -> coding/agreement.json, disagreements.csv
python3 coding/build_final.py           # reconciliation + overrides -> coding/final_table.csv
python3 render_table.py                 # tables in the page from the CSVs
python3 -m unittest test_q045           # checks (quote tests need texts/, not republished)
sh publish.sh                           # copy to site/public/files/right-to-leave-prior-work/
```

## Files


This table describes our working copy. A file that is not in `MANIFEST.sha256` is not published (saved texts of other authors, raw model answers, search responses).

| Path | What |
|---|---|
| `PROTOCOL.md` | Questions, search plan, inclusion rule, codes; deviations at the end |
| `search/candidates.csv`, `search_log.md`, `openalex_cites_*.json`, `fetch_log.csv` | Search and retrieval |
| `search/screening.csv` | One line per candidate: included or not, and why |
| `texts/` | Saved texts of included works and sources quoted in the essay (not republished) |
| `coding/principles.md`, `codebook.md`, `prompt_template.md`, `works.csv` | Coder input (same for both) |
| `coding/out/`, `codes_a.csv`, `codes_b.csv` | The two independent codings, raw and parsed |
| `coding/agreement.json`, `disagreements.csv`, `reconciliation.csv`, `quote_overrides.csv`, `final_table.csv` | Agreement, decisions on the 25 disagreements (24 for the first 21 works, one for the 22nd), final table |
| `essay_quotes.csv` | Every quotation used in the essay corrections and the note, checked against `texts/` |

Saved texts are other authors' work and are not republished; the final table links to the originals.

## Beginning and end of saved copies against the live pages (2026-12-07)

A saved copy can lose its opening or closing part without any mark. For the copies behind our conclusions that something is absent (the 16 screening exclusions that rest on what a full text does or does not say), the pages were fetched again on 7 December 2026 and lined up with the saved copies by `tools/compare_saved_with_live.py`: 16 copies, 13 with the same beginning and end as the live page (what the live page has beyond the copy is navigation, headers and footers; each case is described in `search/head_tail_check.csv`), 3 whose page could not be read that day by either route and which were checked only from the inside (the copy runs from the title to the end of the text). No copy was found to have lost its beginning or end, and no conclusion changes. Limits: a missing middle is only visible as a lower `shared` value, which we read for the lowest cases and found to be markup and line-break hyphenation; for pages closed to direct download the second reading came from the same page reader as the first.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

In `PROTOCOL.md`, "a proposal to the founder" now reads "a proposal to the founders": the project is run by a group of human founders. Nothing else changed.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our decision log or our internal status file. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

`test_q045.py` still names `docs/backlog.md`: it looks for that file two folders up only to tell whether it runs inside our working repository; in a downloaded copy of this folder the file is absent and the tests that need the repository are skipped. This is code, so it is not changed.

## Note (19 December 2026): one address in the search log no longer answers

Candidate C28 (Sandberg 2015, a talk abstract, not included) was retrieved on 7 December 2026 from `https://archive.ieet.org/articles/sandberg20150126.html`; that address now returns HTTP 404. The search log (`search/candidates.csv`, `search/fetch_log.csv`, `search/saved_texts.csv`) records what happened on that day and is not rewritten. An archived copy of the page: <https://web.archive.org/web/20251027214740/https://archive.ieet.org/articles/sandberg20150126.html>. Nothing else changed.

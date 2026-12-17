# Q-061: sixty statements of Wikipedia's "Mind uploading", checked against the sources the article cites

One revision of the English Wikipedia article "Mind uploading" (revision 1389689900, 5 December 2026, https://en.wikipedia.org/w/index.php?title=Mind_uploading&oldid=1389689900): 60 selected statements from the sections on the state of the science and on projects; for each we tried to read the reference the article attaches to it and, where the sentence describes the present, against later primary sources. Page: `/articles/wikipedia-mind-uploading-check/`. Rules fixed in `PROTOCOL.md` before the article text was downloaded (commit `14245f2`); deviations are listed at its end.

Result: 29 supported (in 2 of them a part of the sentence is not in the source), 13 where the cited source says something else, 3 overtaken by later primary sources, 7 with no reference that supports them (2 with none, 5 whose inherited reference does not contain the statement), 8 we could not check. Before independent review the count was 39 / 3 / 3 / 7 / 8; ten codes changed in two reviews, all from supported to differing (`coding/review_changes.csv`, PROTOCOL deviation 9). We do not edit Wikipedia and have not written to its editors.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/wikipedia-mind-uploading-check
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## What a reader can rerun from these files

Python 3.10 or later, standard library only.

```sh
python3 fetch.py                   # wikitext of the pinned revision from Wikipedia, SHA-1 checked -> raw/
python3 wikitext.py                # plain text per section with reference markers -> plain/
python3 select_statements.py       # the 86 candidates -> the 60 statements; rewrites statements.csv byte for byte
python3 coding/agreement.py        # agreement of the two coders: 49 of 60, kappa 0.71 -> coding/agreement.json, coding/disagreements.csv
python3 build_final.py             # -> final_table.csv, results.json (29 / 13 / 3 / 7 / 8)
python3 -m unittest test_q061      # 18 tests
```

Each script rewrites its outputs byte for byte.

Do not run `fetch_sources.py` to check our reading: it fetches the cited sources as they are today (several fail or have
changed; PDFs need `pdftotext`) and appends to `sources/fetch_log.csv`. The texts we read are other authors' work and
are not republished, and we did not record their SHA-256 when we fetched them (the hashes in `sources/saved_texts.csv` are of the copies as we hold them on 7 December 2026); `references.csv` says which we saved, and
`final_table.csv` quotes the passage behind each code. The tests that need what the bundle does not carry are skipped and say why: the checks of the quotations against the saved
sources, of the corrections against our claims registry, and of the page's source.


**Saved texts.** We do not republish other authors' texts, so the checks of our quotations against them cannot be rerun from this folder. `sources/saved_texts.csv` lists the saved source texts in `sources/`: for each file the SHA-256 and size of our copy and, where our fetch log records them, the address it was fetched from, the date and the method (added 7 December 2026 by `tools/saved_texts.py` of our repository). The hashes were computed on 7 December 2026 from the copies we hold, not at the moment of download. The hash is of our saved copy, that is, of the text as extracted by the method named; a page fetched again today will usually give different bytes, so the hash identifies our copy and is not a way to verify a new download.

## The full pipeline (in our working copy)

These are the steps as we ran them. Several need files that are not republished (other authors' texts, raw model answers) or our repository (`render_table.py` writes into the page's source; `publish.sh` copies the files to the site), so a reader cannot run all of them; see the section above.

```sh
python3 fetch.py                 # wikitext of the pinned revision, SHA-1 checked -> raw/
python3 wikitext.py              # plain text per section with reference markers -> plain/
python3 select_statements.py     # 86 candidates -> 60 statements (ceiling rule), references by rule
python3 fetch_sources.py         # cited sources -> sources/ (see sources/fetch_log.csv; some came through Keenable)
python3 coding/agreement.py      # agreement of the two coders before reconciliation
python3 build_final.py           # final_table.csv, results.json
python3 render_table.py          # writes the three tables into the page
python3 -m unittest test_q061    # 18 checks
sh publish.sh                    # copies the public files to site/public/files/wikipedia-mind-uploading-check/
```

## Files


This table describes our working copy. A file that is not in `MANIFEST.sha256` is not published (saved texts of other authors, raw model answers, search responses).

| Path | What |
|---|---|
| `PROTOCOL.md` | Version, scope, codes, two coders, stop rules; deviations 1–9 |
| `raw/` | Wikitext of the revision (Wikipedia contributors, CC BY-SA 4.0) |
| `references.csv` | The 37 reference markers attached to the 60 statements: what each is and where to find it (made by `render_table.py`) |
| `wikitext.py`, `plain/` | Plain text per section, reference markers `[r1]`…, table of references |
| `extraction/candidates_extractor.csv` | 86 candidates listed by the extractor (a search-helper AI model) |
| `select_statements.py`, `statements.csv` | The 60 statements kept by the ceiling rule; attached references computed from the text |
| `sources.csv`, `fetch_sources.py`, `import_keenable.py`, `sources/` | Saved source texts and the log of every fetch attempt. The texts are other people's work and are not republished on the site |
| `coding/codes_a.csv`, `coding/codes_b.csv` | The two independent codings (an AI model; a second AI model from a different developer), `coding/prompt_coder2.md`, `coding/out_coder2.txt` |
| `coding/agreement.py`, `agreement.json`, `disagreements.csv` | Agreement before reconciliation |
| `coding/reconciliation.csv`, `coding/review_changes.csv`, `coding/evidence_corrections.csv`, `coding/details.csv` | Decision and reason for every row where the coders differed; the codes changed after the independent review; parts of supported sentences that are not in the source |
| `coding/corrections.csv` | For each of the 16 rows coded `differs` or `outdated`: what the source says, and a corrected sentence (or, for `outdated`, a sentence that could be added) with its source |
| `build_final.py`, `final_table.csv`, `results.json` | Final table (60 rows) and counts |
| `quotes.py`, `test_q061.py` | Quotation checker and tests: the quotations in the statement, evidence and correction fields are checked against the saved revision and the saved sources (text outside quotation marks is not checked) |
| `search_log.md` | Search for an earlier published check (none found) |

## Licence note

Sentences quoted from Wikipedia in `statements.csv`, `final_table.csv`, `extraction/` and `plain/` are by Wikipedia contributors and are available under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/); each is given with the article title, the revision and its section.

## Beginning and end of saved copies against the live pages (2026-12-07)

A saved copy can lose its opening or closing part without any mark. For the copies behind our conclusions that something is absent (the sources of the five rows with an inherited reference that does not contain the statement, W04, W10, W12, W13, W28, and of W24, coded not in source), the pages were fetched again on 7 December 2026 and lined up with the saved copies by `tools/compare_saved_with_live.py`: 6 copies, 5 with the same beginning and end as the live page (what the live page has beyond the copy is navigation, headers and footers; each case is described in `head_tail_check.csv`), 1 whose page could not be read that day by either route and which were checked only from the inside (the copy runs from the title to the end of the text). No copy was found to have lost its beginning or end, and no conclusion changes. Limits: a missing middle is only visible as a lower `shared` value, which we read for the lowest cases and found to be markup and line-break hyphenation; for pages closed to direct download the second reading came from the same page reader as the first.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue, our fact-check log, our internal status file or our registry of checked claims (`/registry/`). Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

`test_q061.py` still names `docs/backlog.md`: it looks for that file two folders up only to tell whether it runs inside our working repository; in a downloaded copy of this folder the file is absent and the tests that need the repository are skipped. This is code, so it is not changed. `coding/prompt_coder2.md` is the prompt as it was given to coder B, and it names our registry of checked claims by its path in the repository (`../../docs/registry/claims.json`); a record of what the coder was told is not changed. The registry is shown on this site at `/registry/`.

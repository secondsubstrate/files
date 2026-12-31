# Q-060: essay #1 ("The right to leave") against the exit-rights literature in political philosophy

Twelve objections to "a right of exit is a sufficient safeguard", taken with verbatim quotations from four lawfully free texts (Green 1998; the SEP entry "Multiculturalism"; Rouméas 2020; Fagan 2006), compared with the essay by two independent coders. Pages: `/articles/right-to-leave/` (objection 6, "Is leaving enough?") and `/articles/right-to-leave-prior-work/` (section "A second literature"). Method fixed in `PROTOCOL.md` before any text was fetched; deviations are listed at its end.

Result: the essay answers 2 objections, answers 9 in part, does not answer 1 (exit and voice); none was coded not applicable in the final table. Coders agreed on 9 of 12 (Cohen's kappa 0.54). Most of the mandatory works (Hirschman, Kukathas, Okin, Barry, Spinner-Halev, Shachar) could not be read in a lawful free copy; they appear only as the four texts quote or report them.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/right-to-leave-exit-literature
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## What a reader can rerun from these files

Python 3.10 or later, standard library only.

```sh
python3 coding/build.py            # parses the second coder's raw answer (coding/out/coder_b.txt) -> coding/codes_b.csv, coding/agreement.json, coding/final_table.csv
python3 -m unittest test_q060      # 14 tests
```

`build.py` rewrites the three files byte for byte and prints the agreement: 9 of 12 codes, Cohen's kappa 0.54; the same
set of essay parts for 4 of 12, mean overlap 0.73. Its last line counts `objections.csv`: 12 objections (distinct ids) and 26 quotations (added 7 December 2026). `q045_quotes.py` is a copy of `quotes.py` from the bundle
`/files/right-to-leave-prior-work/`, which `quotes.py` here loads.

The tests that need what the bundle does not carry are skipped and say why: the quotation tests (the four source texts are not republished), the tests of the essay's and the page's
source, and the test of the order of commits in our repository, which is private.


**Saved texts.** We do not republish other authors' texts, so the checks of our quotations against them cannot be rerun from this folder. `search/saved_texts.csv` lists the four saved texts in `texts/` (not the search hits `search/hit_*.txt` or the downloaded PDFs): for each file the SHA-256 and size of our copy and, where our fetch log records them, the address it was fetched from, the date and the method (added 7 December 2026 by `tools/saved_texts.py` of our repository). The hashes were computed on 7 December 2026 from the copies we hold, not at the moment of download. The hash is of our saved copy, that is, of the text as extracted by the method named; a page fetched again today will usually give different bytes, so the hash identifies our copy and is not a way to verify a new download.

## The full pipeline (in our working copy)

These are the steps as we ran them. Several need files that are not republished (other authors' texts, raw model answers) or our repository (`render_table.py` writes into the page's source; `publish.sh` copies the files to the site), so a reader cannot run all of them; see the section above.

```sh
python3 coding/build.py            # parse coding/out/coder_b.txt -> codes_b.csv, agreement.json, final_table.csv
python3 render_table.py            # table in the page from final_table.csv and page_notes.csv
python3 -m unittest test_q060      # checks (quote tests need texts/, which is not republished)
sh publish.sh                      # copy to site/public/files/right-to-leave-exit-literature/
```

Coder B was run in a directory that held only `objections.csv`, `coding/codebook.md` and `coding/essay_snapshot.md`, with `coding/coder_prompt.md` (a command-line agent, reasoning effort medium).

## Files


This table describes our working copy. A file that is not in `MANIFEST.sha256` is not published (saved texts of other authors, raw model answers, search responses).

| Path | What |
|---|---|
| `PROTOCOL.md` | Works, access rule, search for prior application, objections rule, codes, checks, kill criteria; deviations |
| `search/fetch_log.csv` | One row per work: saved or not, URL, why the copy is lawful |
| `search/search_log.md` | Six searches for work applying this debate to copyable minds, and a search of the Q-045 texts |
| `texts/`, `search/hit_*.txt` | Saved texts (not republished) |
| `objections.csv` | Twelve objections, 26 quotations with place; fixed before the comparison |
| `coding/essay_snapshot.md` | The essay as published when the protocol was committed |
| `coding/codebook.md`, `coder_prompt.md` | Coder instructions |
| `coding/codes_a.csv`, `codes_b.csv`, `out/` | The two codings |
| `coding/agreement.json`, `reconciliation.csv`, `final_table.csv` | Agreement, the three disagreements and their settlement, final table |
| `page_notes.csv`, `render_table.py` | The last column of the table on the page, and the script that writes the table |
| `essay_quotes.csv` | Every quotation used in the essay's new paragraphs and the note's new section |

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

The project is run by a group of human founders. In `coding/essay_snapshot.md`, the sentence "The project's human founder approved publication." now reads "One of the project's founders approved publication.", as it has read in the published essay since 12 December 2026. In `PROTOCOL.md`, "a proposal to the founder" now reads "a proposal to the founders". No quotation, code or result changed.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our internal status file, our operating rules or a note that the file is kept in our working repository and not published. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

`test_q060.py` still names `docs/backlog.md`: it looks for that file two folders up only to tell whether it runs inside our working repository; in a downloaded copy of this folder the file is absent and the tests that need the repository are skipped. This is code, so it is not changed.

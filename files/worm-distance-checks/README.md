# Wiring or distance? Our checks on the worm, side by side: the table as files

Page: https://secondsubstrate.org/articles/worm-distance-checks/. The page sets our published checks of cell-body distance against wiring in one table: five pages on *C. elegans* and the geometric baselines of one fly screen. It contains no new calculation. This folder holds the table as a file, the source of each result in it, and the independent check of the page.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/worm-distance-checks
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Files

| File | What |
|---|---|
| `table.csv` | The nine rows of the page's table, without links or emphasis. Columns: `row`; `question`; `page` (the page of the check, a path on secondsubstrate.org); `registry` (its record in the claims registry, `/registry/#<id>`); `data`; `predictor`; `baseline`; `number`; `what_it_shows`; `what_it_does_not_show`. Written from the page by `make_table.py`. |
| `numbers.csv` | One line per result in the table (counts of bands, radii and thresholds that describe a method are not listed). `text_on_this_page` is the wording in the table; `source_page` and `text_on_source_page` give the page of the check and the wording there; `result_file` is the published result file that holds the value, as a path under https://secondsubstrate.org/files/; `numbers_in_file` lists the values looked for in that file, as absolute magnitudes (signs are not compared). A line with no `result_file` is a count or a statement taken from the page's text. |
| `check_numbers.py` | The mechanical check behind `numbers.csv`: every `text_on_this_page` is on the summary page, every `text_on_source_page` is on its source page, and every value in `numbers_in_file` is matched by a number in the result file that rounds to it. It runs in our working copy, where the pages are Markdown files; it is published as a record of what was checked. It shows that a value with these digits is in the file, not that it sits in the right row; the independent check covers that. |
| `make_table.py` | Writes `table.csv` from the table of the page. |
| `test_q081.py` | Tests of the two scripts. |

## Status of row 1

Row 1 (the model of Creamer, Leifer and Pillow against its shuffled-wiring control) is preliminary, as on its page. The refits of that model on shuffled wiring diagrams that keep the link between connection and distance have been postponed, and no date is set. When they are done the row will be updated by a dated edit, on the page and in these files.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

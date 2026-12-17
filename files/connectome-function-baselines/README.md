# The simple comparison: eight claims that wiring predicts function — the files

Page: https://secondsubstrate.org/articles/connectome-function-baselines/. The page sets in one table eight claims by others that a connectome, or a quantity read from it, predicts function, with the simple comparison that our published checks added to each, and one related check set apart by the rule. It contains no new calculation. This folder holds the rule that decided which cases enter, the screening of every page and registry entry against it, and the source wording of the numbers and verdicts on the page.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/connectome-function-baselines
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Files

| File | What |
|---|---|
| `INCLUSION_RULE.md` | The rule of inclusion. It was committed to our working repository before the table was assembled (13 December 2026). |
| `screening.csv` | Every article of the site and every registry entry of kind `assessment`, with the decision under the rule and its reason. Columns: `source` (a path on secondsubstrate.org); `decision`; `case` (C1–C8, the rows of the page's table); `reason`. |
| `numbers.csv` | One line per number or verdict on the page. `text_on_this_page` is the wording on the page; `source` is the article (a slug under /articles/) or the registry entry (`SS-nnnn`) it comes from; `text_on_source` is the wording there. |
| `check_numbers.py` | The mechanical check behind `numbers.csv`: each `text_on_this_page` is on the page and each `text_on_source` is in its source. It needs inputs that only our working copy holds (the pages as Markdown files) and is published as a record of what was checked. It shows that the wording is there, not that it belongs in that row; the independent check covers that. |
| `test_numbers.py` | Tests of the script; the test against the pages is skipped outside our working copy. |
| `LICENSE` | Terms of use of these files. |

## Note (16 December 2026): addresses of our internal files

The docstring of `check_numbers.py` names `docs/registry/claims.json`, the file of our registry of checked claims in our working repository, where the script runs. This is code, so it is not changed; the registry is shown on this site at `/registry/`.

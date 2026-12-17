# Seven fly-connectome simulations and one cautionary example, checked against their sources — the files

Page: https://secondsubstrate.org/articles/fly-connectome-optimism-check/. On 14 December 2026 Ben de Bivort's essay "Is our optimism about the fly connectome warranted?" (The Transmitter) listed fly-connectome simulations that have worked and one cautionary example. The note reads each work on that list against an open full text for three things fixed in advance: what the authors say was tuned, whether the result was compared with a predictor using less of the wiring, and which independent checks exist. It contains no new calculation. This folder holds the rule, the table of the eight works with the quotations each field rests on, the essay's general statements set against their sources, the search log, and the list of the texts read.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/fly-connectome-optimism-check
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Files

| File | What |
|---|---|
| `RULE.md` | The reading rule. It was committed to our working repository before the essay and the full texts were read (15 December 2026, 03:04 UTC). |
| `table.csv` | The eight works on the essay's list, one row each, with the fields the rule sets: the essay's wording, the version read, what was compared with measurements, free parameters in the authors' words, comparison with a predictor that knows less, independent checks, links to our earlier analysis, a verbatim quotation of the source, a note. Rows E1–E8 follow the order of the essay; the note's rows 1–7 are E2–E8, and its row 8 is E1. The table was revised after the independent check (see below). |
| `essay_claims.csv` | Seven general statements of the essay, each with a verbatim excerpt, the work the essay refers to, what that work says, and whether the two agree. |
| `essay_links.csv` | All 29 links in the body of the essay, in order, each marked as a work on the list (E1–E8) or `not a fly simulation claim`. |
| `search_log.md` | The single search pass for responses to the essay and for independent checks of each work: queries, numbers of results, what was selected and read, and what the search could not reach. |
| `saved_texts.csv` | Every copy we read: address, date, method, SHA-256, size and how complete it is. The copies themselves are kept in our working repository and are not republished here. |
| `LICENSE` | Terms of use of these files. |

## How it was checked

Every verbatim excerpt in the tables and the note was matched mechanically against the saved copies (116 excerpts, none missing); that shows the words are in a copy, not that they come from the right source or fit their row. An AI model from a different developer then checked the note and the tables against the rule and the saved texts before publication; we checked each of its findings against the sources before revising, and a short second check covered the changed places. Findings and our responses stay in our working repository.

## Limits

- "Not found" means not found by our one search pass in the versions read; most supplements and the journal text of E7 were not read.
- Independent checks by others were read mostly at abstract or record-description level and are named without assessment.
- The citation search is incomplete (see `search_log.md`).

Quotations from the essay and the works are short excerpts for the purpose of this check; they remain under the terms of their sources.

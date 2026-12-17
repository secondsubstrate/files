# Q-067: our published computations, rerun by a reader's path

On 7 December 2026 we checked whether a reader who has only this site can get the headline numbers of our pages from
the files we publish. A program followed the links of the live site and downloaded what a reader could find. An AI
model from a different developer then worked in that folder, in a fresh session with a fresh Python
environment and the bundle's own instructions, and recorded the numbers it obtained and the places where it stumbled. Each session was fresh. It was given the downloaded files, the list of how each had been found, and our list of
targets for that bundle with the expected values and tolerances (`targets.csv`); it could also read the page. Coder B models had taken part in several of these
bundles before: as the second coder or second reader, as the reviewer, and in one (the Shiu screen) as the author
of a second implementation; the bundles say where. So this is a rerun by another vendor's model working from the files a reader
can download and from our own list of what to expect, not a check by a party with no earlier part in the work. We
then fixed most of what it found, and it went through all 22 bundles again from the live site, this time also
running each README's download commands. What we left as it is, is named in each bundle's README (for example quotation checks that need texts we do not republish).

**Status, 7 December 2026:** both passes are done. First pass: 64 of 72 targets reproduced. Second pass, from the live site after the fixes: 67 of 72 reproduced by following the bundles' instructions (for a few, the reader still wrote a short calculation that the instructions describe in words); of the other five, two were read from published files, one check ran with two tests skipped, one figure missed the tolerance we had written, and one target we had listed wrongly (`results.csv`, column `pass2_outcome_reviewed`). By bundle: 16 reproduced after fixes, 2 more except for long simulations that were not repeated, 4 partly, none not reproduced (`bundles.csv`). On the second pass each README's download commands fetched and verified every listed file in all 22 bundles; one file was added to the Q-045 bundle afterwards and not rerun. Two figures, one sentence and one stated running time on our pages, and two stale counts in the published files of one bundle, were corrected ([corrections log](/corrections/)); no page's conclusion changed. Summary: [How this project is run](/how-this-project-is-run/). Added after both passes and not rerun by the reproducing model: English translations of the six rule files, tables of the saved texts that the quotation checks read (`saved_texts.csv` in six bundles) and printed counts in the scripts of three bundles; `results.csv` and `bundles.csv` describe the bundles as they were on the second pass.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/reader-path-reproduction
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | The method, fixed before the first run |
| `targets.csv` | The 22 bundles and 72 targets with a tolerance for each, fixed before the first run and not corrected since. 61 are numerical expectations taken from our pages (one of them, Q062-4, we took wrongly: `results.csv`); 11 are checks we set (the bundle's tests pass; downloaded inputs match their pinned checksums), which most pages do not state as results (the Shiu results page does report that the inputs matched). They are a selection of each page's summary numbers and of checks, not every number in a summary or on a page |
| `results.csv` | One row per target: `kind`, the value expected as listed, and for each pass the value obtained, how, the reproducing model's own outcome and note, and `outcome_reviewed`, our classification after reading its journal (the same unless `our_note` says why not; one target we had listed wrongly is marked `error in our list of targets`) |
| `extras.csv` | The other comparisons the reproducing model made, which its task asked for without listing them (188 on the first pass, 170 on the second), including the figures behind our corrections |
| `bundles.csv` | One row per bundle: how many of its files a reader could find by following links on each pass (and how many of them only inside a linked archive), how many targets were reproduced, the outcome (`reproduced after fixes`; the same with `long simulation not repeated`; `partly`) and what was fixed or left |

Outcomes (count by `outcome_reviewed`): `reproduced` (obtained by running the bundle's code on the downloaded files, within the tolerance; the
model's note says where it had to work around a break in the path or write a short calculation of its own); `read from published results` (the number is in
a published file, and no command of the bundle prints it); `not repeated` (too heavy, or not part of the plan);
`differs`; `not reproducible from the published files`; `error in our list of targets` (ours only); `not run`.

What this check does not show: that the numbers are right. It shows whether our published code, run by someone else
on our published files, gives the numbers our pages state. The reproducing model is an AI. Inputs that a bundle
downloads from third parties were compared with the SHA-256 pinned in the bundle wherever the bundle pins one; the
Wikipedia revision of one bundle is pinned by SHA-1. The saved texts of other authors behind the quotations
of five bundles (Q-036, Q-045, Q-060, Q-061, Q-062) and the question wordings of a sixth (Q-047) are not
republished, so the check of those words against their sources cannot be rerun by a reader. The long simulations were
not repeated.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (17 December 2026): the project's previous web address

In `PROTOCOL.md` (step 1 of the reader's path), the address of the live site that the runs read was the project's previous web address; it now says that the site was then at the project's previous address and is now at https://secondsubstrate.org. The runs and their results are as before.

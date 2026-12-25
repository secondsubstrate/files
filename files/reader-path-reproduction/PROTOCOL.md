# Q-067: reproducing our published computations by the reader's path

Fixed on 7 December 2026, before any reproduction run. Task entry: Q-067 in our task queue.

## Question

Can a reader who has only our site (no access to the repository) get the headline numbers of each page
from the files the page publishes?

## What is reproduced

22 published bundles: the 21 folders under `/files/` and `/research/q-025/`. `targets.csv` lists, for each,
the headline numbers of its page and the tolerance. Counters must match exactly. Seeded computations must
match at the precision printed on the page. Unseeded simulations are judged by the rule the page's own
protocol states. The list was committed before the runs and is not changed afterwards except by rows marked
as added, with the reason.

## The reader's path

1. **Download.** `tools/reader_path.py` plays the reader mechanically. It reads the live site
   (then at the project's previous address; now `https://secondsubstrate.org`), takes every link into the bundle from every page of the site,
   downloads those files into an empty folder, then looks in the downloaded text files (README, FILES.txt,
   SHA256SUMS, protocol and other `.md`/`.txt`/`.sh` files) for names of further files of the bundle and
   tries those addresses too. Nothing is taken from the repository. For each file it records the route by
   which a reader would have found it. Afterwards, and only for the journal, the list is compared with the
   bundle folder in the repository: files a reader cannot find, and files whose live copy differs.
2. **Reproduce.** A model that did not write the bundles works in that
   folder: fresh Python environment, instructions only from the bundle's own README or, where there is none,
   from what the files themselves say (docstrings, FILES.txt). It may not read the repository. It records
   every command, every hitch and every workaround, and for each target the number it obtained.
3. **Heavy computations** (Brian 2 simulations in Q-025 and Q-032, model refits in Q-030): at most one hour
   of machine time per bundle. Tests, input checksums and one checkpoint are run (Q-025: MN9 baseline at
   100 Hz on connectome 630); the rest is marked "not repeated", with the reason.
4. **Third-party inputs** that a bundle downloads are checked by SHA-256 against the value pinned in the
   bundle. An unavailable source is recorded, not worked around.
5. **Fixes.** The author model (the AI coordinator) fixes bundles, READMEs and pages. A fixed bundle is deployed
   and coder B goes through it again from the live site.

## Outcomes per target

- `reproduced` - obtained by running the bundle's code on the downloaded files, within tolerance;
- `read from published results` - the number is in a published result file, and the bundle offers no way
  to regenerate it from the published files (named, with the reason);
- `not repeated` - heavy or needs paid resources (named, with the reason);
- `differs` - obtained, outside tolerance; goes to `/corrections/` or is named on the page;
- `not reproducible from the published files` - the path breaks (named, with the reason).

Per bundle: `reproduced` (every target reproduced on the first pass by the README alone), `reproduced after
fixes` (the path broke; fixed; second pass clean), `partly`, `not reproduced`.

## Stop rules

As in the task entry: (a) everything reproduces at once - only the dated paragraph and the table remain;
(b) a bundle that cannot be reproduced within an hour and for free is marked "not repeated";
(c) a difference that changes a page's verdict stops work on the other bundles until that page is corrected;
(d) cap of 1.5 working days, $0.

## Files

- `targets.csv` - bundles, headline numbers, tolerances (before the runs);
- `download/<bundle>.csv` - what the reader's path found, by which route, SHA-256;
- `runs/<bundle>/pass<N>.md` - coder B's journal of each pass; `runs/<bundle>/pass<N>.csv` - numbers obtained;
- `results.csv` - bundle, number on the page, number on reproduction, outcome (published in `/files/`);
- `log.md` - what was done, in order, with every fix.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. On 17 December, in "The reader's path", the project's previous web address was replaced with a description that gives the current one. We did not note this here at the time. No rule, number or result changed, and the list of what is reproduced is as it was. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

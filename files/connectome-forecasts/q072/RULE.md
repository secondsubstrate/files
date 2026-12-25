# Q-072, parts 2 and 3. The optic-lobe data archive and the light-microscopy examples: what would change a date or a verdict

*Written on 8 December 2026 and committed before we opened the archive record or the three sources (see the
file's history). Both concern sentences of
[`/articles/connectome-forecasts-scorecard/`](https://secondsubstrate.org/articles/connectome-forecasts-scorecard/)
that say what we had not read. The scoring rules (`../RULES.md`) are not changed.*

## What we already know, and from whom

We have not opened any of these. The second model's reports (kept in our working repository) say: the optic-lobe team archived its "Cell Type
Explorer" on 28 March 2024 (a versioned Zenodo archive, about 3.4 GB; DOI 10.5281/zenodo.10891950, record
10892015); the paper describes static HTML pages; the reviewer "could verify the March resource's identity,
but not a complete neuron-level graph in that archive". For light microscopy it named three links: a
whole-brain optical imaging paper (doi 10.1093/nsr/nwz053, "capable of visualizing synaptic spines"), the
Mouse Brain Synaptome Atlas, and a review of whole-brain imaging methods (PMC11955263). These are the
reviewer's readings, and this rule was written knowing them.

## Part 2. The archive (forecast JAN23b, the optic lobe "expected in 2023")

The page's main reading counts the conference abstract of 12 November 2023: on time. The reading without
abstracts takes the preprint of 18 April 2024: late by 0.30 years ("under four months"). Only that second
date can move.

The archive replaces the preprint as the first report in the reading without abstracts if all hold:

1. **Public and dated.** The record is open without logging in, and the publication date of its *first*
   version, as Zenodo shows it, is before 18 April 2024. The first version's date is used, not the date of
   whichever version the DOI resolves to.
2. **Own team.** Its creators are the FlyEM optic-lobe authors (the target is the project's own map).
3. **It presents the neurons of the optic lobe and the connections between them** (rule 3 of `RULES.md`, as
   clarified after the check). We read that as: the archive's own description, or its files, give for the
   optic lobe's cell types (at least 90% of the number the paper reports) the neurons of each type and their
   synaptic partners with synapse counts. Connections summarised by cell type count: an abstract that reports
   the work as done already counts in the main reading, and a preprint is itself a description, not a graph.
   A catalogue of cell shapes, images or neuron lists without connections does not count. Neither does
   software or page templates without the data.

How the contents are established: first from the record's description and file listing. If that is not
enough, from the files, without downloading the whole archive if its format allows listing it; then the
pages read are the first, the middle and the last by sorted file name among the cell-type pages, and the
number of such pages is counted. If the contents cannot be established either way, condition 3 is "not
established" and the archive stays an alternative.

What follows:

- **All three hold:** the archive is entered in `data/maps.csv` (kind connectome, report "data release")
  with its date; the reading without abstracts gets the new delay from the script; the page's "late by under
  four months" is replaced by the computed figure. If the first version is dated on or before 31 December
  2023, JAN23b becomes on time in the reading without abstracts too and that tally (now 4 on time, 6 late,
  2 not reached) changes with it; the main tally (5/5/2) does not depend on the archive.
- **Condition 1 or 2 fails, or 3 fails or is not established:** `maps.csv` keeps the preprint; the page says
  what the archive is, its date, and what in it did not meet the rule.
- **The imaging forecast (HHMI20b)** moves only if the archive's text itself reports that the whole male
  central nervous system had been imaged; its reading without abstracts would then take the archive's date.
- The record cannot be opened without logging in: the caveat stays with the date of the attempt.

## Part 3. Light microscopy of whole mouse brains (forecast DENK12)

The page says: "Whole mouse brains have been imaged by light microscopy, in some cases finely enough to show
dendritic spines (the second model's report lists examples we did not check); that is not what the authors
asked for". DENK12 is scored not reached; its target is an image volume of a whole mouse brain (loose: a
tenth of one) that gives "the structural information needed to reconstruct the network of cellular connections".

For each of the three sources we record, with verbatim passages: (a) whether it is a whole mouse brain or
what part; (b) the resolution or voxel size stated; (c) whether its authors say spines or synapses are
visible; (d) whether its authors say, or show, that the data set lets one identify which neuron connects to
which across the imaged volume (tracing synaptic partners), not only that single neurons, axons, spines or
synapse proteins can be seen.

- **The verdict changes** only if (d) holds for a volume of at least a tenth of a mouse brain (50 mm³; whole
  brain for the main reading), reported after 22 February 2012 and by 7 December 2026: on time if dated by
  22 February 2022, late after. That would change a main verdict: we stop and report to the coordinator
  first (kill criterion (c) of the task).
- **Otherwise** the verdict stays, and the sentence is rewritten to say only what the sources' own words
  support. "Finely enough to show dendritic spines" stays only if a source says so about a whole mouse
  brain, and is then quoted with its place; if none does, the sentence is corrected and logged.
- A review article is read for what it says about the methods; a claim taken from it is attributed to the
  review, not to the primary work, unless we also read the primary work.
- A source that cannot be opened without logging in is named as not read, with the date of the attempt.

Every statement taken from a source is quoted verbatim with its place in `excerpts.md`; the saved copies
are listed with their SHA-256 in `saved_texts.csv`. No row is added to the tables of forecasts, and no
calculation of anyone's model is repeated.

## Outcome (added on 8 December 2026, after reading; nothing above was changed)

Saved copies are listed in `saved_texts.csv`, attempts in `fetch_log.csv`, passages in `excerpts.csv`
(`check_excerpts.py` finds each passage in its saved copy).

**Part 2, the archive.** Condition 1 holds, with a case the rule did not foresee. The record (10892015,
v0.9.1) is open and its publication date is 28 March 2024, but its files were under embargo until 10 April
2024, and the first version (10891951, v0.9, same day) is restricted and lists no files. The rule says to use
"the publication date of its first version, as Zenodo shows it"; the scoring rules ask for a *public* report.
We enter 10 April 2024, the first day the archive could be opened, and give the record's date beside it. Both
dates are before the preprint and after the deadline, so the choice moves the delay (101 or 88 days) and not
the verdict. Condition 2 holds: the creator is the second author of the preprint. Condition 3 holds: the zip
(3,101 entries, listed without downloading it) has 770 cell-type pages for 727 distinct type names, the
number of types in the preprint (100%, against the 90% required); the first, middle and last pages by file
name each give the number of cells and tables of input and output partner types with connection counts.
Limits: we read three pages of 770 and did not check the other 767; connections are by cell type, as the
rule allows; the pages do not state how much was proofread (entered as unknown); equal totals of 727 do not show the names are the preprint's types one by one; the zip also holds 773 further HTML files in subfolders, not read.
Result: `OL_ARCH` is entered in `data/maps.csv`; JAN23b in the reading without abstracts is met on
10 April 2024 instead of 18 April, 0.28 years late instead of 0.30; still late; no tally changes. The
archive's pages say nothing about imaging of the whole nervous system, so HHMI20b is unchanged.

**Part 3, light microscopy.** (a)–(d) for each source are in `excerpts.csv` (rows L01–L13).
Wang et al. 2019 (read in full, PMC copy): whole mouse brains; voxels 0.5 × 0.5 × 3.5 µm, optical resolution
1 µm lateral and 5 µm axial; spines "can be clearly visualized"; no claim that connections between neurons
can be identified, and the authors say the resolution "should be improved" for spines and single axons.
The Synaptome Atlas (its home page; the article behind it was not read): two labelled synapse proteins in
five coronal sections; not a volume, no connections. Collins et al. 2025 (read in full): a review; only
electron microscopy has produced whole-brain connectomes, none of a mammal; the largest light-microscopy
volume it describes is a mouse olfactory bulb which, by the review's account, was not enough for synapses.
(d) holds for none, so DENK12 stays not reached in both readings. The page's sentence about spines is
supported by one source and is now a quotation from it.

*Note added 24 December 2026.* Two references in the opening part of this file have changed since the outcome was added on 8 December 2026. On 12 December the names of the files of an independent check, which are no longer published, were replaced with a statement that we keep them in our working repository. On 17 December the project's previous web address in one link was replaced with the current one. The rules and the outcome have not changed.

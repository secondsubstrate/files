# Q-058. Scoring rules for dated forecasts of connectome mapping

*Fixed on 7 December 2026, before the forecasts and the list of published connectomes were collected
(this file is committed first; see the git history). Later changes are listed at the end, with the reason.
Before this file was written we ran three web searches to check whether such a scorecard already exists
(kill criterion (a) of the task; none found). Those searches showed us snippets of some of the sources below.*

## 1. What counts as a dated forecast

A row is **scored** only if all four hold:

1. **Named source, first hand.** The author's own text (paper, book, report, funding call, press release of
   the author's institution, the author's own post), or a direct quotation of a named person in an interview
   or news article (words inside quotation marks). A journalist's paraphrase without quotation marks is
   listed as a retelling and not scored.
2. **Measurable object.** The species and the extent are named: a whole brain or nervous system, a named
   region, or a volume (for example 1 mm³), and what is to be delivered: an image volume, or a
   reconstructed wiring diagram (connectome).
3. **A deadline or a cost.** A calendar date, a duration counted from the statement, or a price for the
   named object.
4. **The object did not already exist** (by section 3) on the day the forecast was made.

Listed but not scored, each with the reason: retellings; statements with no deadline and no cost ("some
day", "a few years later"); statements about a different kind of map (section 3); statements whose stated
condition was not met (for example "if funded at $X" and no such funding followed), unless the object
appeared anyway; cost statements for objects that have not been delivered or whose cost was never published.

The same forecast repeated by the same author counts once, in its earliest first-hand form. Different
deadlines or objects from one author are separate rows. Forecasts are not independent of one another and
the rows are not a random sample; the page must say so.

## 2. Deadlines

- "by YEAR", "in YEAR": 31 December of that year. "early YEAR": 30 April. "mid-YEAR": 31 August.
  "end of YEAR", "late YEAR": 31 December.
- "within N years", "in N years", "N years from now", "N-year programme": the date of the statement plus N
  years. For a funded programme with a stated start, N years from that start.
- "the next decade", "within a decade": statement date plus 10 years. "next year", "over the next year":
  statement date plus 1 year.
- A range ("10 to 15 years", "a decade or two"): the **main** deadline is the upper end (the forecast has
  failed only after it); the lower end is recorded as the strict deadline.
- "a few years", "several years", "soon", "decades": no deadline; not scored.
- If the statement is dated only to a month, the month's last day is used; only to a year, 31 December.
- Status date: **7 December 2026**. A forecast whose main deadline is later is **not yet due** and gets no
  verdict; these are listed separately, with what exists so far. We make no forecast of our own.

## 3. What counts as the object being delivered

- **Connectome** (main reading): a dense reconstruction at synaptic resolution of the named object: the
  tissue is imaged at a resolution that resolves synapses (electron microscopy, or another method whose
  report shows synapse detection), the neurons in it are segmented, and the synapses between them are
  identified, in a public report: a peer-reviewed paper, a preprint, or the team's own dated public data
  release. The first such report gives the date. **How much of it was proofread by people is recorded for
  every map and is not required in the main reading.**
- **Strict reading:** in addition, the authors state that the whole named object was proofread (all or
  nearly all of its neurons; at least 90% where a share is given), or call the result complete or finished
  for the whole named object.
- **Loose reading**, only where the forecast's wording allows it: the image volume alone (acquired and
  reported), or a named number met within a factor of two.
- **Image volume:** if the forecast is about imaging, a report that the named volume was imaged at
  synaptic resolution is enough.
- **Size:** a named number (volume, neurons, synapses) is met at 90% of it, as in our earlier scorecards.
  "Whole brain" means the whole brain of that species at the stage named (adult unless the text says
  otherwise); "whole central nervous system" means brain and nerve cord (or spinal cord) of one animal or,
  in the loose reading, of the same species in separate animals.
- **Not connectomes in this sense**, so not used to score these forecasts: maps from diffusion or
  functional MRI (the Human Connectome Project), tracer-based "mesoscale" projection maps, light-microscopy
  reconstructions of single-neuron shapes without synapses, and sparse tracing of selected neurons in an
  image volume. Forecasts about such maps are listed, not scored.
- Only maps reported **strictly after** the forecast was made and **no later than the status date** count.
- A forecast about one's own project ("we will ...") is scored against that project's maps; a general
  statement ("it will be possible", "the field will have ...") against anyone's.

## 4. Verdicts

- **on time**: the first qualifying map is dated on or before the deadline.
- **late**: after the deadline; the delay in years is given.
- **not reached**: the deadline has passed and no qualifying map exists by the status date.
- **not yet due**: the main deadline is after the status date; no verdict.
- Sensitivity, always shown: one year of grace; the strict reading; the loose reading and the strict
  (lower-end) deadline where they exist.
- **Cost** forecasts get a separate verdict, only when the object was delivered and its cost was published
  by the project or its funder: **at or under** (published cost not above the forecast, or within its
  range), **over** (above), with both figures in the currency and year of their sources. No inflation
  adjustment unless the source gives one.

## 5. How the data are collected and checked

- Every forecast row has: the verbatim quotation, where it is in the source (section, page or paragraph),
  the URL, and the date. A passage of the source that contains the quotation is saved in `data/sources/`;
  a test checks that every quotation (each part between `[...]`) is found in the saved passage.
- Every candidate statement we examined is kept in the table, scored or not, with the reason.
- The list of published connectomes is not a census. Every row used for a verdict is checked against its
  first-hand source: date of first public report, species, extent, volume, neurons, synapses and the
  proofreading the authors report.
- Verdicts are computed by a script from these two tables (`scorecard.py`, with tests).
- **Second verdict:** another model receives the rules, the forecasts and the list of maps
  without our verdicts and gives its own verdict for every scored and not-yet-due row. Disagreements are
  shown on the page, not smoothed over.
- We do not write to the authors; the page says so.

## Changes after the first commit

No rule was changed. Two applications of the rules were changed on 7 December 2026 after the second
model's blind verdicts, both in its favour: RUBIN20 (the object, a mouse connectome, is in the reporter's
words, not in the quotation: rules 1.1 and 1.2) and HELM24 ("mammalian" names a class, not a species:
rule 1.2) are now listed and not scored; both would have been "not yet due". The date of the male fly
central nervous system connectome was moved from the preprint (9 October 2025) to the project's data
release (5 October 2025), which the second model found. The second model's file is the check's records in our working repository.

**After the independent check (7 December 2026).** A second model checked the draft page against the sources
and found errors in our inputs and three gaps in the rules. These changes were made after we had seen the
results, so both versions of every affected verdict are published (`results/sensitivity.csv`).

1. *Clarification of rule 3, "the neurons in it are segmented".* As first written, the rule would count an
   automated segmentation into fragments with predicted synapses, released as a resource for later tracing.
   For the whole fly brain such a release existed in December 2019, while its users still called the data
   set "sparsely reconstructed" in 2023. The main reading now requires that the authors present the neurons
   of the object and the connections between them (a neuron-level wiring diagram). Automated segmentations
   with synapses are entered as kind `auto` and count in the **permissive** reading (rule 3 as first
   written). That reading is computed from each main target by lowering the kind of map required and
   changing nothing else (own team, proofreading and activity requirements stay), and is shown for every
   row, including a row that rule 1.4 would then exclude ("already existed").
2. *Conference abstracts.* Rule 3 listed papers, preprints and dated data releases. A dated, published
   conference abstract by the team that reports the object as done is now also counted as a public report.
   The reading without abstracts is shown (`no_abstracts`).
3. *Targets of several parts.* If one part already existed when the forecast was made and another did not,
   the forecast is scored on the outstanding part (rule 1.4 excluded only forecasts whose whole object existed).
4. *Activity.* Where a goal names recorded activity, the main reading takes the extent literally (across the
   brain, or every neuron); recording from part of the neurons counts only in the loose reading.
   *Proofreading.* Where a forecast says "finished", "complete" or "proofreading", the main reading requires
   that the authors present the whole object as proofread.
5. *Inputs corrected:* the 2022 zebrafish reconstruction did come from an animal with recorded activity (one
   region); the whole fly brain connectome was first reported on 27 June 2023, three days before the main
   paper; the MICrONS programme started in January 2016; the male fly central nervous system volume and
   optic lobe were reported in a conference abstract of 12 November 2023. Four first-hand forecasts were
   added (WT23b, E11_24 after the first pass of the check; SEUNG20 and WT23d after the second), and two
   maps (the draft zebrafish wiring diagram, reported in conference abstracts of 9 July 2026 and announced as a
   preliminary data set on 3 September 2026, which after the third pass is counted
   in the main reading as a report of the object in draft; a 2022 conference abstract on the fly nerve cord).
6. *Proofread share.* Where a forecast requires proofreading, the first version of the whole fly brain
   connectome (June 2023) is counted under the 90% convention already in rule 3: it held 92% of the neurons of
   the final version. The alternative deadline for ECK23 was dropped: the second model read version 2 of
   that preprint and the sentence is not in it.

*Note added 24 December 2026.* On 12 December 2026 we changed how this file refers to our AI tools, our team or our internal files. One of these changes, on 12 December, mistakenly replaced the reference to the second model's verdict file with a general reference to records in our working repository. The verdict file is still published: https://secondsubstrate.org/files/connectome-forecasts/checks/second_verdicts.csv (in this folder). We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

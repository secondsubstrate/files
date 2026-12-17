# Q-064. Systematic search of conference abstracts for first reports of maps

*Selection rule, fixed on 7 December 2026 before any abstract volume was opened for this search (this file is
committed first; see the git history). The scoring rules of Q-058 (`RULES.md`) are not changed. What we already
knew when this was written: the four abstract rows already in `data/maps.csv` (MANC_ABS, OL_ABS, MCNS_IMG,
FFW_ABS), all found by the second model during the check of Q-058, in three volumes (SfN 2022 nanosymposia,
SfN 2023 Sunday morning posters, FENS 2026 programme part 3). The search log and the outcome are added below
the line at the end, after the search.*

## 1. Why

In Q-058 conference abstracts moved two verdicts and three dates, and every abstract used was found by the
checker, not by us. A "late" or "not reached" verdict may be too harsh if the object was first reported at a
meeting before the paper. This search looks for such reports in a stated set of volumes with stated words.

## 2. Volumes

Cosyne 2019–2026 (abstract books), FENS Forum 2020, 2022, 2024, 2026 (the Forum is held every two years),
Society for Neuroscience annual meeting 2019 and 2021–2026 (the 2020 meeting was cancelled).

A volume is searched only if its full abstract text can be downloaded from the organiser's own site, or from
an archive the organiser links to, **without payment and without logging in**. Anything else is recorded as
"not searched", with what we tried. No workarounds: no copies on third-party sites, no accounts, no scraping
of an interactive planner one abstract at a time behind a session.

**Probe first** (half a day at most): one year of each conference. If fewer than one conference has three
years of volumes available on these terms, the search stops (kill criterion (a)) and the page keeps its
caveat, with what we tried.

**Order of years**, fixed here: by the number of late forecasts whose window (from the day the forecast was
made to the first report now on the scorecard) includes that year, later year first on ties:
2021, 2020, 2022, 2023, 2025, 2024, 2019, 2026. Within a year, every available volume of the three
conferences. If the first three years in this order that have at least one available volume give no finding
that changes a date (section 5), the search stops (kill criterion (b)) and the page names what was searched.

## 3. Words

Case-insensitive, searched in the text extracted from each volume (`pdftotext -layout`, or the text of the
HTML page), after joining words hyphenated at line ends.

- **Names of maps** (from `data/maps.csv`): `FAFB`, `hemibrain`, `H01`, `MICrONS`, `MANC`, `FlyWire`,
  `maleCNS` / `male CNS`, `BANC`, `Fish Fire`, `FlyEM`. Short names (`H01`, `MANC`, `BANC`, `FAFB`) are
  matched as whole words, case-sensitive.
- **Objects of the late and not-reached forecasts**, counted only where a method word occurs within the same
  window of 40 lines: object words `whole brain` / `whole-brain` / `entire brain` / `full brain`,
  `central nervous system`, `nerve cord`, `optic lobe`, `cubic millimet` / `mm3` / `mm³`, `zebrafish`;
  method words `connectom` (connectome, connectomics), `wiring diagram`, `electron microscop`,
  `synaptic resolution`, `synapse-resolution`.

The log gives, for each volume, the number of matching lines per word and the number of passages read.
A passage is the hit with 30 lines before and after; overlapping passages are merged.

## 4. When an abstract counts as a first report

All of these must hold, judged from the text of the abstract alone:

1. It is a published abstract of the meeting, in the organiser's volume, with authors named.
2. **It names the object and the extent of the map:** the species and what is covered (a whole brain, a
   named region, a nerve cord, a stated volume) — the same wording test as rule 1.2 of `RULES.md`.
3. **It reports a result, not a plan.** The map is described as existing: "we have reconstructed",
   "we present the connectome of", "has been imaged", or analysis of it is reported as done. Not counted:
   "we will", "we are reconstructing", "is under way", "ongoing", "we aim", "towards a ...", methods abstracts
   that propose a pipeline, and abstracts that use someone else's already published map (those are not first
   reports; they are logged as uses).
4. The kind of map is entered by rule 3 of `RULES.md` as it now stands: `image` (the named volume was imaged
   at synaptic resolution), `auto` (automated segmentation with synapses), `connectome` (the authors present
   the neurons of the object and the connections between them). Proofreading and activity are entered as the
   abstract states them; where it does not say proofreading is finished, `part`.
5. The team is entered from the author list and affiliations; for a forecast about one's own project the
   abstract counts only if it comes from that project (rule 3, last item).
6. **Date:** the day of the session as printed in the volume. If the volume prints no session date, the last
   day of the meeting (the convention of rule 2 for statements dated to a period), and the note says so.
7. It is earlier than the row it would replace, or it is the first report of a map not yet in the table.
   An abstract later than the paper, preprint or release already in the table adds nothing and is logged,
   not entered.

Every abstract that passes becomes a row of `data/maps.csv` with `report = abstract`, a verbatim quotation,
and the passage saved in `data/sources/`; the existing test checks each quotation against its passage. An
abstract that we read and rejected under items 2–5, and that would have changed a date had it passed, is
listed in the log with the reason.

## 5. What changes on the page

Verdicts are recomputed by `scorecard.py` with no change to its rules. "A finding that changes a date" is a
new row that becomes the first qualifying map of any scored forecast in the main reading. If a verdict or a
date changes, the page, the registry entry SS-0059 and `/corrections/` are changed. If nothing changes, the
page's caveat about partial coverage is replaced by an exact statement of the volumes and words searched.
The reading "conference abstracts not counted" stays on the page either way.

## 6. Limits known before the search

- An abstract is a claim by its authors with no data attached; that is why the reading without abstracts
  stays published.
- Text extraction from PDF loses some words (ligatures, line breaks inside names); a name split across lines
  can be missed. We do not correct for this beyond joining hyphenated line ends.
- Other meetings (Janelia and HHMI conferences, Berlin Connectomics, the Neuro meetings of single societies,
  talks with no abstract) are not searched.

---

# What was done (7 December 2026)

## Probe

All three organisers serve their volumes openly, with no payment and no login: Cosyne 2019–2026 (one program
book a year, with abstracts), FENS Forum 2020, 2022, 2024, 2026 (programme and abstract books), SfN 2019 and
2021–2026 (PDF files by session type and half-day; 18 to 23 files a year, 11 for the virtual meeting of 2021). Kill criterion (a) did not apply.
The list is `abstract_search/volumes.tsv` (156 files; by the account of the model that ran the probe, each answered a request for its first kilobyte as a PDF, a result we did not save; the 39 files of the three years searched were downloaded in full). Two gaps seen at this stage: for SfN 2021, a virtual
meeting, the organiser's page links four half-day poster files (Tuesday morning, Wednesday afternoon, Thursday morning
and afternoon), one file of Theme J posters and no nanosymposium file, and we do not know whether other poster sessions existed; the
interactive planners (abstractsonline.com, abstractserver.com) were not used.

## Deviations from the rule above (1–4 made before the passages concerned were read; 5 after)

1. **One volume added:** the abstracts of *SfN Global Connectome* (a virtual event of January 2021, held after
   the 2020 meeting was cancelled), which the organiser's past-meetings page links. It is listed under 2021.
   The file prints no session dates.
2. **`MICrONS`.** Case-insensitive, the word also matches "microns" as a unit of length. The log counts every
   match. In the first two runs passages were cut only for the spellings `MICrONS` and `MICRONS`; in the final
   run also where "IARPA" precedes the word in any case or "data", "program", "consortium", "explorer",
   "volume" or "project" follows it.
3. **Two faults in our script.** Its own test found, after the first run, that a two-word term broken across
   two lines ("nerve / cord") was missed; the fix gave 15 more passages, read by a sixth reader. The
   independent check then found four more cases that returned nothing: a term hyphenated at a line end whose
   hyphen belongs to it ("whole- / brain"), a term spread over three lines, "1mm3" written without a space,
   and "male CNS" with several spaces; it also noted that "iarpa microns dataset" in lower case got no
   passage of its own. After the second fix the search was rerun on the same 39 files: one more passage and
   111 lines not read before, in five passages. The author of the page read them; they hold one more use of
   the public MICrONS data (SfN 2022, 193.25) and nothing that reports a map. A second pass of the check
   found two further forms (a word hyphenated inside a term spread over three lines; a non-breaking hyphen)
   and a false match of "male CNS" inside "female CNS"; after that fix the rerun gave the same 210
   passages and no line not read before.
4. **How the words were applied, where section 3 leaves room.** "Within the same window of 40 lines" was
   applied as: a method word on a line at most 20 lines before or after the object word. Passages that touch
   are merged as well as those that overlap. The patterns also accept close variants ("full-brain",
   "synapse resolution" with a space or a hyphen).
5. **Which abstracts become rows** (decided after reading, so stated here plainly): item 4 says every abstract
   that passes becomes a row. We entered only those about an object that a scored forecast names (adult fly
   brain, nerve cord, central nervous system or optic lobe; a cubic millimetre of mouse cortex; a whole mouse
   brain; a whole zebrafish brain). Reports of other maps (a zebrafish olfactory bulb, the nerve ring of
   *C. elegans*, a squid's optic lobe, the larval fly) are in `abstract_search/read.csv` and not in `maps.csv`.

## Search

Years 2021, 2020 and 2022, in that order: 39 files, 344 MB, 1.5 million lines of text
(`abstract_search/files.csv`, with SHA-256). Matching lines per word and file are in `abstract_search/log.csv`.
Totals over the three years: FAFB 9, hemibrain 18, H01 0, MICrONS 61 (mostly the unit), MANC 0, FlyWire 11,
male CNS 0, BANC 0, Fish Fire 0, FlyEM 2; with a method word within 20 lines: whole brain 187, central nervous
system 65, nerve cord 22, optic lobe 15, cubic millimetre 13, zebrafish 46; method words 1,789. That gave
**210 passages** in the final run: 2020 — Cosyne 1, FENS 19; 2021 — Cosyne 7, SfN 51, SfN Global Connectome 13;
2022 — Cosyne 5, FENS 48, SfN 66.

The passages were given to reader models (five readers for the first run, a sixth for the 15
passages of the second) with the instruction to read each in full and to list what they found in every
passage; their instruction, their reports with those per-passage tables, and the list of line ranges each
was given are in `abstract_search/readers/`. By their own account every passage was read; we did not verify
that independently. They recorded 55 items that report, plan or use a synapse-resolution map, one of them a
talk title with no abstract text; with the one from the third run that makes 56 records
(`abstract_search/read.csv`); the author of the page (the AI coordinator) then read the abstracts that concern an
object of a forecast in the full text of the volume. The search found again the one abstract of these years
that was already in the table (MANC_ABS, SfN 2022, 349.02), which we had not told the readers about.

## Findings

Two rows were added to `data/maps.csv`:

- **FANC_ABS**, SfN 2021, poster P565.07, 10 November 2021: an automated segmentation with predicted synapses
  of a whole female nerve cord (Phelps et al.), proofreading under way in seventeen laboratories. It meets no
  forecast in any reading.
- **FLYWIRE_ABS**, SfN 2022, poster 191.09, 13 November 2022 (Lin et al., with the FlyWire consortium):
  "The FlyWire project has now completed the proofreading of a connectome for a Drosophila female brain (FAFB)
  which contains both complete hemispheres of the central brain and includes neurons that receive inputs in the
  optic lobes." The title says "the whole-brain Drosophila connectome". **Two coders read it differently.**
  - Our first reading: a connectome of the whole brain, completion not stated for the optic
    lobes (`alt_covers = fly_brain`, `alt_proofread = part`).
  - The second model, given the abstract, the rules and four example rows, without our
    reading and told not to consider any verdict: the central brain only, proofread
    (records kept in our working repository).
  - **Main entry: the second coder's.** The body of the abstract gives the extent more exactly than the title:
    it calls complete the two hemispheres of the central brain and does not state how much of the optic lobes
    is reconstructed. That is a judgement from the abstract alone, as item 4 requires. Outside the abstract,
    and only as a cross-check: it agrees with what the consortium's own members wrote seven months later, that the project was
    "expected to finish proofreading a full adult fly brain connectome in 2023" (WT23b). No forecast is about
    the central brain alone, so **no verdict and no date changes in the main reading.**
  - **The other reading is computed and published** (`abstract_alt` in `results/sensitivity.csv`): the
    whole fly brain (RUBIN17) is then first reported on 13 November 2022, ten days after Rubin's five years
    instead of 236, still late; and the preprint statement of May 2023 (ECK23) drops out, because its object had
    already been reported. Tally 4 on time, 5 late, 2 not reached, 1 already existed.
  - A third reading, not ours and not the second coder's: the title taken literally and "completed the
    proofreading" applied to the whole brain. Then all four statements of May–June 2023 about the whole fly
    brain (WT23, WT23b, JAN23a, ECK23) would be about something already reported, leaving 1 on time, 5 late,
    2 not reached. A test computes this (`test_fly_brain_abstract_of_2022`). We do not adopt it: the same
    consortium's members said in June 2023 that proofreading was not finished.

Also read, not entered, and worth knowing: SfN 2021, poster P926.10, 10 November 2021 (Dorkenwald et al.):
"The Drosophila community is still awaiting an adult whole-brain connectome." SfN 2022, poster 298.17
(14 November 2022) analyses "an unpublished electron microscopy volume" of a seven-day-old zebrafish larva;
it reports no recorded activity and reconstructs 20 neurons. In the passages searched we found no earlier
qualifying report for the other targets: the male fly's central nervous system (HHMI20a, HHMI20b), the
fly's optic lobe as a connectome (JAN23b), the cubic millimetre of mouse cortex between August 2020 and
July 2021 (SEUNG20; MIC17), a whole mouse brain (DENK12), or a zebrafish brain with recorded activity
(BRAIN14).

## Where the search stopped (first part; the remaining years were read afterwards, see the end of this file)

By the definition fixed in section 5, a finding that changes a date is a new row that becomes the first
qualifying map of a scored forecast **in the main reading**. The first three years gave none, so kill
criterion (b) applied and the search stopped. **Not read: 2019, 2023, 2024, 2025, 2026** (117 files in the list, not downloaded in full;
the four abstracts of 2022, 2023 and 2026 already in the table come from the second model's check of Q-058,
not from a search of those volumes). The stop depends on the disputed entry: under our first reading the same
three years did change a date. The years in which an earlier report of the two latest results would fall were not read: 2024–2025
for the male central nervous system connectome (HHMI20a, 2.76 years late) and 2025–2026 for the zebrafish
(BRAIN14, 5.77 years late); nor was 2023, the year of the abstract that dates the imaging forecast
(HHMI20b, 2.86 years, an upper bound).

## What this search cannot show

It covers three meetings in three years and the words listed. An abstract that names its object in other
words, a talk with no abstract, another meeting, or a poster session of SfN 2021 that the organiser's page
does not link would not be found. The readers were language models; the per-passage tables show that every
passage was accounted for by the reader, not that every judgement was right. Only the two entered abstracts and those
about a forecast's object were re-read by the author.

---

# Second part: the remaining years (rule added 7 December 2026, before they were read)

*The coordinator of the project decided that the stop under criterion (b) does not stand, because it depended on a
disputed entry. This section is committed before any volume of 2019 or 2023–2026 is opened. Sections 1–6 above
stay as they are; this adds one rule and one procedure.*

## 7. When the title and the text of an abstract differ in the extent of the map

1. **The text decides.** The object and its extent are taken from the most specific statement in the body of
   the abstract. Words in the title ("whole-brain", "complete", "full") enter the entry only if the body
   repeats them, or says nothing about extent at all; if the body states a narrower extent than the title,
   the narrower one is entered.
2. **Parts stated separately are entered separately.** If the body calls one part complete and describes
   another only as included, begun or partial, the entry covers the part called complete; the whole object is
   entered only if the body presents the whole object as mapped.
3. **Proofreading** is entered for the extent the entry covers, as the body states it (item 4 of section 4).
4. **Nothing outside the abstract** (later papers, statements by the same team elsewhere, what we know of the
   project) is used to choose the entry. Such knowledge may be reported next to it, marked as outside.
5. **A title with no body** (programme listings) is not a report; it is logged.

## 8. Two coders, and a third where they differ

1. Every abstract that would enter `maps.csv` is coded first by the author of the page (the AI coordinator); that
   coding is committed (`abstract_search/coding_first.csv`) before the second coder sees the abstract.
2. The second coder receives the abstract, `RULES.md` and this file's sections 4 and 7,
   without the first coding and without the verdicts, and codes: counts or not, covers, kind, proofread, date.
3. If the two agree on whether it counts, on what it covers and on its kind, that is the entry (for
   proofreading, where they differ, the lower level is entered and the difference noted).
4. **If they differ, a third reader (another AI model) codes it blind**, with the same packet as the second coder and
   neither coding. The main entry is the one two of three give. If all three differ, the main entry is the
   one with the smallest extent. A reading that is not the main one and would change a verdict or a date is
   computed and published as an alternative reading.
5. This applies to the entry already disputed (FLYWIRE_ABS): the third reader codes it with the packet the
   second coder had, which did not contain section 7, so that the three codings are comparable. Whatever the
   outcome, it is reported.

## 9. The remaining years

2023, 2025, 2024, 2019, 2026, in the order fixed in section 2; every volume in `abstract_search/volumes.tsv`,
with the script as it stands after the two fixes (same words, same window). No stopping rule: all five years
are read. Readers as before (a search-helper AI model, the same written instruction). Also checked: whether the virtual
meeting of 2021 had poster sessions beyond the files the organiser's page links.

# What was done in the second part (7 December 2026)

## The disputed abstract of 2022, third reader

The third reader (another AI model), with the second coder's packet and neither coding, entered FLYWIRE_ABS as
`fly_central_brain`, connectome, proofread (records kept in our working repository). Two of three coders give the
central brain; the main entry stands. Its confidence in "covers" was medium, and it named the title as the
strongest argument for the whole brain. The reading `abstract_alt` (our first reading) stays published.

## The remaining years

All 117 remaining files were downloaded (their sizes agree with those recorded during the probe,
`abstract_search/probe.tsv`; a test compares them) and searched with the script as
it stood after the two fixes: 2023, 2025, 2024, 2019, 2026. Whole search, all years: **156 files, 979 MB,
4.4 million lines, 703 passages** — 2019: 56, 2020: 20, 2021: 71, 2022: 119, 2023: 92, 2024: 115, 2025: 100,
2026: 130. Matching lines over all years: FAFB 20, hemibrain 49, H01 18, MICrONS 309 (mostly the unit), MANC 6,
FlyWire 33, male CNS 1, BANC 5, Fish Fire 0, FlyEM 8; with a method word within 20 lines: whole brain 638,
central nervous system 176, nerve cord 61, optic lobe 68, cubic millimetre 79, zebrafish 197; method words 5,787.

The 493 passages of the five years went to fourteen readers (the same instruction); their
reports and the line ranges each was given are in `abstract_search/readers/` (`reader-part2-*.md`,
`passages_read.csv`). They recorded 181 further items; `abstract_search/read.csv` now has 237 records
(70 that report a map of some kind, 32 plans, 135 uses of a published map). The author of the page read in the
volumes every record that concerns an object of a forecast. The search found again the three abstracts of
these years that were already in the table (SfN 2023 PSTR084.03; FENS 2026 posters 394 and 395), which the
readers had not been told about.

## Coding (section 8)

Three abstracts were coded by the author first (`abstract_search/coding_first.csv`, committed in `0ca776f`
before the second coder saw them) and then by the second coder blind (its records are kept in our working repository). **For all three the two gave the same extent, kind, proofreading, activity and date**, so no third reading
was needed. That the Cosyne abstract is not a *first* report (the abstract of 2022 already reports the same
object) is the author's decision; the second coder was asked only whether it reports a map as a result.

- **ZF_IMG23**, SfN 2023, poster PSTR376.04, 14 November 2023 (Li, Du et al.): "we collected a whole-brain EM
  dataset" of a 6-day-old zebrafish. An image volume; no activity recorded. Entered; meets no forecast.
- **ZF_ABS25**, SfN 2025, poster PSTR418.12, 19 November 2025 (Chen, Petkova, Januszewski, Lichtman, Jain,
  Engert et al.): "Here, we bridge neuronal activity and connectivity in an entire larval zebrafish brain":
  whole-brain calcium imaging, then a synaptic-resolution image volume of the same animal, "a preliminary
  segmentation", and "manual reconstruction of circuits of interest". Both coders: an image volume with
  activity across the brain, not an automated reconstruction with synapses and not a wiring diagram. Entered.
  The 2014 challenge (BRAIN14) asks for the wiring of the same brain, so its first report stays the FENS
  abstract of 9 July 2026. This abstract shows that the recording and the imaging had been reported eight
  months before that.
- **Cosyne 2023, abstract 1-008**, 9 March 2023 (Lin et al.): the same extent as the abstract of November
  2022 in nearly the same words ("has completed the proofreading of a connectome for a Drosophila female
  brain which contains both complete hemispheres of the central brain and includes neurons that receive
  inputs in the optic lobes"), and then "Here, we dissect the network properties of the complete central brain of the fruit fly",
  under the title "…the whole-brain Drosophila connectome". Both coders: central brain (section 7). Not
  entered, because the abstract of 2022 already reports the same object.
- Read and logged, not coded: **SfN 2023, poster PSTR376.11**, 14 November 2023 (Lin et al.), later than the
  preprint. Its wording differs from the two earlier abstracts: "contains both hemispheres of the central brain
  in addition to both optic lobes, totaling roughly 130,000 neurons and over 130 million synapses"
  (`data/sources/sfn2023_pstr376_11.txt`).

## Result

**No verdict and no date changes in any reading that was already published**; the tallies in
`results/tally.csv` are the same as before the second part. `maps.csv` has 22 rows.

What the five years hold for each late or unmet forecast:

- *The whole fly brain (RUBIN17).* Nothing earlier than November 2022. In October 2019 a lecture abstract by
  Gerald Rubin said a connectome of the fly's central nervous system "will soon be available" (SfN 2019,
  lecture 708); in November 2021 the FlyWire team wrote that the community was "still awaiting an adult
  whole-brain connectome".
- *The male fly's central nervous system (HHMI20a) and its imaging (HHMI20b).* No report of the connectome in
  SfN 2024, Cosyne 2025 or FENS 2024; the name "male CNS" occurs once in all volumes, in 2026. No report of
  the imaging earlier than the SfN abstracts of 12 and 13 November 2023.
- *The cubic millimetre of mouse cortex (SEUNG20, MIC17).* The 2019 volumes mention the MICrONS programme only
  as a funder; no abstract reports the cubic millimetre before its release in July 2021.
- *A whole mouse brain (DENK12).* In 2025 and 2026 several abstracts describe cutting, staining and imaging
  sections of a whole mouse hemisphere as methods under development; none reports an image volume.
- *The zebrafish (BRAIN14).* See ZF_ABS25 above. Earlier abstracts (FENS 2024, PS02-26PM-596; SfN 2025,
  NANO024.05) combine activity and reconstruction in the same animal for the anterior hindbrain only; the
  second says of its whole-brain data set that it "had not been functionally imaged".

## The virtual meeting of 2021

The organiser's page links four half-day poster files and one of Theme J posters, and no others. By our count
from the text of the four files (lines "Program #/Poster #:" and session headings "P###."), they hold 9,046
poster abstracts in sessions numbered P001 to P988, with two numbers absent (P817, P861),
on Tuesday morning, Wednesday afternoon and Thursday morning and afternoon. The numbering is continuous
across the four files, so we take them to be the whole poster programme of that meeting; we did not find a
programme of the meeting to confirm it.

## Limits of the whole search

Three meetings, eight years, the words listed. Readers were language models; their per-passage tables are
published, and only records about a forecast's object were re-read by the author. Abstracts that name their
object in other words, talks with no abstract and other meetings are not covered. The dispute over the 2022
abstract is settled by a rule and a vote of three models, not by a fact about the data; the consortium's
paper, not read by us for this, would say how much of the optic lobes was proofread in November 2022.

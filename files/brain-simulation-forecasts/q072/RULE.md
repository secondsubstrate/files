# Q-072, part 1. The "MouseDTB" manuscript: what it must say for the alternative tally to become the tally

*Written on 8 December 2026 and committed before we opened the manuscript (see the file's history). The page
[`/articles/brain-simulation-forecasts-scorecard/`](https://secondsubstrate.org/articles/brain-simulation-forecasts-scorecard/)
says that our reviewer found a point-neuron simulation of a whole mouse brain, about 71 million neurons,
submitted to ICLR 2026, "which we could not open; if it holds", the loose tally 4/4/4 becomes 4/5/3.
This file fixes what "holds" means.*

## What we already know, and from whom

We have not read the manuscript. What we know of it comes from the reviewing model's reports
(records kept in our working repository): about 71 million
leaky integrate-and-fire neurons, 1.02 trillion synapses, 640 GPUs, "an executed whole-mouse simulation".
Those figures are the reviewer's reading, not ours, and this rule was written knowing them.

## The target it is tested against

Only one row can move: the loose reading of HBPm (European Commission, January 2014: platforms "designed to
allow reconstruction and simulation of the whole mouse brain by 2020"). That target is already in
`../data/targets.csv` and is not changed: species mouse, extent whole brain, any team, point neurons or
better, at least 63 million neurons (90% of 70 million), no synapse count, no speed. Deadline 31 December 2020.
No new forecast, target or reading is added.

## Conditions. All five must hold in the text we save

1. **Run, not planned.** The manuscript reports results from a simulation that was executed at the stated
   size. A design, a memory or cost estimate, a projection from a smaller run, or a run of part of the model
   does not count. If the full-size run and a smaller fitted or validated version are both described, the
   size of the executed full run is what is tested, and the smaller one is recorded in the note.
2. **Whole mouse brain.** The authors describe the model as a model of the whole mouse brain and its neurons
   are assigned to regions across the brain (not the cortex alone, not a generic network of the same size).
3. **Neuron by neuron.** Every neuron is simulated as its own unit (a point neuron such as leaky
   integrate-and-fire, or more detailed). Population or neural-mass models do not count.
4. **Size.** At least 63 million neurons in the executed run, by the manuscript's own number.
5. **A public date.** A date on which the manuscript was publicly readable can be read from the hosting
   page (OpenReview's publication date, or its submission date if that is the only one shown), and it is
   after January 2014 and not after 7 December 2026. That date is the report date. If the page shows
   several, the earliest date on which the text was public is used and the others go in the note.

An anonymous manuscript under review counts as a preprint: the target is "any team", and the page already
counts preprints. Its status (under review, accepted, rejected, withdrawn) is recorded as found and shown on
the page; it does not decide the condition. We must have the full text (operations §4: a copy cut off by the
reader does not support "the source says" or "the source does not say").

## What follows

- **All five hold:** the manuscript is entered in `data/simulations.csv` with its date, counts, speed and
  validation as the text gives them; HBPm loose becomes "late" with the delay the script computes; the loose
  tally becomes 4/5/3 and is the tally the page states. The sentence "which we could not open; if it holds"
  is replaced by what we read.
- **Any one fails:** nothing is entered; the tally stays 4/4/4; the page says which condition failed, with
  the passage.
- **The text cannot be opened lawfully without logging in:** the caveat stays and gets the date of the
  attempt (kill criterion (a) of the task). We do not work around access controls.
- **Main verdicts** require reconstructed, multi-compartment neurons. If the manuscript reports those for a
  whole mouse or other mammal brain, a main verdict would change: we stop the other parts of the task and
  report to the coordinator first (kill criterion (c)).
- Everything else the manuscript reports (synapses, hardware, speed, comparison with recordings) is
  recorded and quoted, and changes no verdict: no target of the mouse rows names them in the loose reading.

Every statement we take from the manuscript is quoted verbatim with its page or section in `excerpts.md`;
the saved copy is listed with its SHA-256 in `saved_texts.csv`.

## Outcome (added on 8 December 2026, after the attempt; nothing above was changed)

The text could not be opened. OpenReview answered every request (the PDF by its id and by its file name, the
forum page, both API hosts) with a browser check ("Verifying your browser"; HTTP 403); a search service's
reader was refused as well and has no extracted copy. We did not work around the check. All attempts are in
`fetch_log.csv`. What we could read is the abstract, in a third party's public table of OpenReview
submissions (saved copy `texts/mousedtb_abstract.txt`, listed in `saved_texts.csv`; passages in `excerpts.csv`).

Against the five conditions, on the abstract alone: 1 (run at the stated size) not established: a simulation
was run, the abstract does not say at what size; 2 (whole mouse brain) and 3 (neuron by neuron) are what
the abstract says, as far as an abstract goes; 4 (at least 63 million neurons) not established: the abstract
gives no number, and the figure of about 71 million is still the reviewer's reading and one line of a search
result; 5 (a public date) not established. The rule requires the full text, so nothing is entered:
`data/simulations.csv` is unchanged, `scorecard.py` rerun gives the same files, the loose tally stays 4/4/4,
and the page keeps the caveat with the date of the attempt and what was read (third outcome of "What follows").

## Outcome after the full text was read (added later on 8 December 2026; nothing above was changed)

One of the founders downloaded the manuscript in an ordinary browser, where the host's check passes without logging in
(26 pages). The manuscript is another party's text, so neither the PDF nor the text extracted from it is kept in
this repository: `held_outside_repo.csv` gives the SHA-256 of both, and `excerpts.csv` (M05 to M24) the passages
we rely on, word for word, with their place in the manuscript (`mousedtb_manuscript.txt` there is the name of
the extracted text). Our own requests to the host were refused again.

1. **Run, not planned: holds.** "Simulations of the full-scale mouse DTB with approximately 71 million neurons and
   1.02 trillion synapses are performed on a GPU-based high-performance computing (HPC) system comprising 160 nodes
   and 640 GPUs" (section 3.2). Table 2 gives a measured firing rate (4.251 Hz) and speed (12.96 times slower than
   real time) for the run at full synaptic degree, and section 4.2 a result for it (correlation 0.901 with the
   recorded signal). What varies between the runs of Table 2 is the number of synapses per neuron; 71 million
   neurons at the full degrees in the stated proportions give 1.02 trillion synapses (our arithmetic). The smaller
   version the rule asks us to record: the parameters were fitted on a model with 100, 175 and 200 synapses per
   neuron (1/80 of the full degree) and scaled up, and the stimulation experiments of Figure 3d used that version.
2. **Whole mouse brain: holds.** "a single-neuron resolution, whole-brain mouse DTB"; neurons assigned to 580
   regions of cerebrum, brainstem and cerebellum.
3. **Neuron by neuron: holds.** "Each neuron in the mouse DTB follows a leaky integrate-and-fire (LIF) model".
4. **Size: holds.** "approximately 71 million neurons" (at least 63 million required).
5. **A public date: holds, with a departure from the wording above that we state.** The rule says the date is read
   from the hosting page. We still cannot open that page. We read the host's submission date, 20 September 2025, in
   a third party's public table of ICLR 2026 submissions copied from the host's records and dated 14 November 2025
   (`texts/mousedtb_openreview_record.txt`); the same table carries five public reviews of the manuscript dated 16
   to 31 October 2025; the file we read is dated 25 September 2025 in its own metadata; and a copy of an OpenReview
   profile page acquired by a search service on 19 May 2026 lists the manuscript with "Readers: Everyone". The
   submission date is the only date of the manuscript itself in the record, so by the rule it is the report date:
   **20 September 2025**. It need not be the day the text became public: the file we read is dated 25
   September 2025 in its own metadata, which dates this file, not the moment anyone could read it; the reviews of October show that reviewers had it, not that everyone did; the table of 14
   November 2025 carries those reviews and the address of the PDF; and the first copy we hold that says "Readers:
   Everyone" is of 19 May 2026. The delay is 4.72 years by the submission date and 5.38 years by the last of these
   dates; the verdict, "late", is the same with any of them. We
   judged that a copy of the host's own date field meets what the condition is for (a dated public report inside
   the window); a reader who holds to the letter of the rule should read condition 5 as not established and the
   loose tally as 4/4/4.

Status as found: "Under review as a conference paper at ICLR 2026", anonymous. The third party's table shows five
reviews (16 to 31 October 2025). The May 2026 profile listing says "Submitted to ICLR 2026"; we found no record
that it was accepted and none that it was rejected or withdrawn. It has been reviewed for a conference and is
not, as far as we can tell, an accepted or published paper.

**What follows (first outcome of the rule):** entered in `data/simulations.csv` as S11b; `scorecard.py` gives HBPm,
loose reading, "late", 4.72 years after the end of 2020; the loose tally is 4/5/3. Main verdicts require
reconstructed, multi-compartment neurons; the manuscript's neurons are points, so no main verdict changes and
kill criterion (c) does not apply. Synapses, hardware, speed and the comparison with recordings are recorded in
the row and change no verdict.

*Note added 24 December 2026.* Two references in the opening part of this file have changed since the outcome sections were added on 8 December 2026. On 12 December the names of the files of an independent check, which are no longer published, were replaced with a statement that we keep them in our working repository. On 17 December the project's previous web address in one link was replaced with the current one. Nothing else above the second outcome section has changed. The second outcome section itself was edited later: on 9 December we qualified what the submission date and the date inside the file show about when the manuscript became public (the corrections log of that day quotes both versions), and on 16 December "The founder" became "One of the founders". The rule, the dates, the delays and the verdict have not changed.

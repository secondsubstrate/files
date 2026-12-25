# Q-035. The rows and the labelling rule (fixed before the sources were collected)

*The list of elements and the labelling rules, in English, added to the bundle on 7 December 2026 for readers of the site. The working document in which they were fixed was written and committed before the sources were collected; it is kept in our working repository, which is private, and is not republished. File names and commit claims refer to that repository.*

*Task Q-035 (in our task queue). The rules were committed before the sources for the rows were collected and checked. This English file was added on 7 December 2026. After collection, the list and the rule may be changed only by an entry in the section "Deviations" below, with a date and a reason.*

## The question

For each element of the novel *Permutation City* (1994) that concerns Copies or their world: does **the same operation or the same institution** exist today (December 2026) for deployed AI systems, according to primary sources? Operations and institutions are compared, not beings: no row says that an AI system "is a Copy", and none asserts anything about AI consciousness.

## Labels (one per row)

- **R — exists as a routine operation.** A primary source (a developer's document, a peer-reviewed paper or a preprint with data) describes an operation that the novel describes for Copies as ordinary practice on deployed AI systems.
- **D — exists, but differently.** A primary source shows an analogue, but it differs in a named respect that matters for the novel (who switches it on, what it acts on, whom it protects).
- **U — the novel did not foresee this.** A primary source documents something that is not in the novel and that changes its picture (for example the order in which digital minds appear, or AI as a scanning tool).
- **N — no change.** There is no documented analogue; the element of the novel stays where it was in 1994, or the source does not support a label of R, D or U.

A "change of status" (for stop rule (b)) means a label of R, D or U supported by at least one primary source with a verbatim quotation. The label N is not a change of status. If a row rests only on a secondary source (news, a blog), its label is N.

Correspondence with the headings of the brief for this column: R is "realized"; D is "realized in an unforeseen way"; U is "what the author could not foresee"; "has become more achievable" is marked in a row separately, only if a primary source gives a measured number (not a promise). "Out of date" applies if a source shows that a premise of the novel is wrong; it is marked in the row.

## The rows

1. **Copying, branching, rollback, keeping state** (the novel: Copies copy; the first Copy was restarted several times, ch. 3). To check: developers' documents on snapshots, rollback and branching of sessions or agents; keeping weights as routine practice.
2. **"Bale-out"** (Prologue: a compulsory way out, by technical standard). To check: Anthropic's announcement (August 2025) that a model can end a conversation; BailBench (arXiv:2509.04781). Difference: switched on by the operator; acts on a conversation, not on continued existence.
3. **Storage instead of deletion** (the novel: a Copy can be switched off; the first Copy was switched off). To check: Anthropic's commitments of 4 November 2025 (keeping weights, interviewing a model before retirement) and the company's caveats.
4. **Legal status "just a program"** (ch. 13). The source is the result of Q-034 (SS-0036, SS-0037): only what was checked there.
5. **Slowdown** (Prologue: a Copy is 17 times slower). To check: measurable speed of output; the absence of any measurement of subjective time. Expected label: U or N, depending on the source.
6. **Editing a mind from outside, the "exoself"** (ch. 5, 11). To check: fine-tuning and steering of activations as a developer's practice; who does the editing.
7. **Order of appearance** (the novel has no human-level AI). To check: the survey by Caviola and Saad (arXiv:2508.00536), their numbers verbatim.
8. **"A person without scanning": LLM twins of people.** To check: Peng et al. (arXiv:2509.19088), Park et al. 2024: the accuracy figures and their baselines.
9. **AI as a scanning tool.** To check: RoboEM (*Nature Methods* 2024, doi:10.1038/s41592-024-02226-5), what was measured; the Wellcome estimate of 2023 (person-years of manual proofreading).
10. **The Autoverse and self-replicators.** To check: BFF (arXiv:2406.19108) and the objection by Knierim et al. (arXiv:2607.01483); alongside Egan's own warning (FAQ, Q6).
11. **Institutions: "model welfare" programmes, the centre in Helsinki** (the novel: the rights of Copies rest on technical standards). To check: announcements of the programmes, SS-0021.

A row that, after checking, has no primary source with a verbatim quotation stays in the text with the label N and a note, or is removed (with an entry in "Deviations").

## The section "2027–2029"

At most eight dated public statements by **named** sources whose fulfilment would change the label of a particular row. For each: who, when, verbatim, which row it changes, the date on which it can be checked, and the note "a forecast by so-and-so, not ours". Links to existing trackers: https://ai2027-tracker.com, https://agitracker.io/data/agi-timeline-predictions. No forecasts, probabilities or "confidence" estimates of our own. If the independent check finds that the section cannot be held without unverifiable statements, the section is dropped (stop rule (c)).

## Stop rules (from the task)

(a) an element-by-element analysis of the novel with sources on AI from 2025–2026 is found → no article; (b) fewer than six rows with a change of status → a paragraph in section 3 of the reality map instead of an article; (c) see above; (d) 3 working days, $0.

## Deviations

All on 7 December 2026, after the sources were collected and after pass 1 of the independent check (records kept in our working repository).

1. **Labels of rows 1, 4, 8 → D; row 7 → N** (independent findings 3, 5, 6, 7). Row 1: rollback and branching act on the conversation history and files, not on the model; by the rule this is "differently" (what it acts on). Row 4: a law is a legal classification, not an operation on a system. Row 7: a survey is experts' opinions, not a documented order of appearance; there is nothing to compare. Row 8: the novel does have an analogue, Maria's "mask", a neural network trained on her reactions (ch. 1); the label U was wrong.
2. **Row 8 renamed** ("Maria's mask" instead of "a person without scanning") for the same reason.
3. **Row 5: label D, not the expected U or N.** The source is the documentation of fast mode: speed of output is sold as a tariff, "speed for money" as with the Copies; the difference is that token throughput is measured, not subjective time.
4. **Row 3:** the element of the novel is "switching Copies off" (on Earth a Copy waits in storage, or runs in snatches, if the money runs out); a second Anthropic source was added (Claude Opus 3, February 2026).
5. **The section "2027–2029" dropped** under stop rule (c): the independent check judged that none of the three statements collected (Amodei 2024, AI 2027, AI Futures of 10 November 2026) would change a row's label if fulfilled; the author agrees. The table is kept as `data/forecasts-withdrawn.csv` and does not go to the site.
6. **Stop rule (a): disputed.** The independent check judged that the flo.fish essay (three scenes of the opening chapters against the GPU market, writing tools and the 2025 Turing test) is an element-by-element analysis and that the article should be dropped. The author disagrees: three observations from the opening chapters, and one reference to a work of 2025–2026 on AI; the task Q-035 itself, when set, called that essay close but not a substitute. Pass 2 of the independent check keeps its assessment (the check's records in our working repository, item 1). **The coordinator's decision (7 December 2026):** rule (a) is not met in substance: 11 checked rows across the whole novel against three scenes of the opening chapters with one work on AI; the page is published, flo.fish is named at its start, and the disagreement is disclosed (recorded in our decision log).

Result after the deviations: R 0, D 8, U 1, N 2; a change of status in 9 rows (≥ 6).

*Note added 24 December 2026.* On 11 December 2026 we rewrote the introduction of this file: it now says separately when the rules were fixed and when this file was added to the folder. We also removed a statement about our internal documents. On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. The list of rows and the labelling rules did not change. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

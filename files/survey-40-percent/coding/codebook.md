## 5. Codes (several per text allowed)

| Code | Meaning |
|---|---|
| `exact` | The number is given as a median (or "typical", or "around"), of probability estimates, for the right question, with no other code applying. "Around 40%" for the decoding question (published 41%) counts as exact: it is the authors' own rounding in the abstract. |
| `share_not_median` | Presented as the share of scientists (e.g. "40% of neuroscientists believe…") rather than a median probability. |
| `human_not_animal` | The emulation/decoding question is presented as about humans or a person. Q14 says "a brain" and Q19 "an individual animal's brain"; only the timeline questions ask about humans. |
| `revival_not_emulation` | Presented as revival, restoration, reanimation, upload or "bringing back" a person, rather than emulation reproducing long-term memory behaviour (Q19) or decoding at least some memories (Q14). The survey preamble says explicitly it is not asking about revival. |
| `principle_or_conditions_lost` | "In theory / in principle" or the scenario's conditions (fully successful perfusion, sufficiently advanced future readout, a dataset from other animals of the species) are dropped, so the number reads as a practical or present-day feasibility estimate. Applied only when the text implies practicality ("will be possible", "could one day", a timeline) — omission alone in a one-line mention also counts. |
| `mean_not_median` | Called an average or mean (the mean of Q19 is close to 40 too; this code records wording, not a numerical error). |
| `wrong_question` | The number is attached to a different question (e.g. 40% given for decoding memories when the text describes emulation, or 62% without its "with recordings" condition). Q14 and Q19 have medians 41 and 40: attaching "40%" to Q14 is not `wrong_question` (the abstract does it), but saying the 40% question was about something neither question asked is. |

`exact` excludes every other code. A text can carry several of the other codes.


## The survey questions (verbatim, from the OSF question file)

Preamble before Q14 (brain preservation section), excerpt: "For these questions, we are interested in your estimate of whether the structural information encoding long-term memories is likely to be preserved in a brain preserved using aldehyde-stabilized cryopreservation, assuming both: 1) that the original procedure was fully successful in ensuring a high-quality, whole brain perfusion; and 2) that sufficiently advanced imaging and analysis techniques could eventually be developed to read out this information. It is important to note that we are not asking about the feasibility of "reviving" a non-human animal or human from a preserved brain."

Q14 (median 41.0%, n = 226): "Given the scenario outlined above, and assuming that the preserved brain can be maintained indefinitely, what is your subjective probability estimate that a brain successfully preserved with the aldehyde-stabilized cryopreservation method would retain sufficient information to theoretically decode at least some long-term memories?"

Preamble before Q18–Q19 (whole brain emulation section), excerpt: "Please set aside practical concerns about data collection and computing power, as well as philosophical questions about consciousness. ... Instead, please focus on the narrow question of whether you think that a sufficiently detailed and accurate whole brain emulation could, in principle, functionally reproduce the long-term memory behavior of an original brain."

Q18 (median 62%, n = 223): "Assume we had access to detailed electrophysiological recordings of a particular animal's brain cells, as well as a complete static structural map of that same animal's brain (captured at or below the critical scale). What is your subjective probability estimate that a whole brain emulation could in theory be created that accurately reproduces the long-term memory behavior of the original brain?"

Q19 (median 40.0%, n = 223): "Imagine we had access to a detailed static structural map of an individual animal's brain (captured at or below the critical scale), such as one obtained through an advanced aldehyde-stabilized cryopreservation procedure. However, instead of having dynamic recordings from that specific individual, we only have access to a large dataset of dynamic brain activity recordings from other members of the same species (including detailed electrophysiological characterisation of all brain cell subtypes). Given this scenario, what is your subjective probability estimate that a whole brain emulation could in theory be created that accurately reproduces the long-term memory behavior of the original brain?"

Q5 (agreement, not a probability; 45.6% agree or strongly agree): "Given the scientific knowledge assumed in Point A existed, it would be theoretically possible to read out the information corresponding to at least one specific non-trivial memory from a static snapshot of the structure (including biomolecules) of an organism's entire brain."

The article's abstract: "the median probability estimate that any long-term memories could potentially be extracted from a static snapshot of brain structure was around 40%, which was also the estimate for whether a successful whole brain emulation could theoretically be created from the structure of a preserved brain."

## Task

For each row of `coding_input.csv` (columns id, outlet, date, passage, context), code the **passage** (use the context only to resolve what the passage refers to, e.g. which question a "40%" belongs to). Output a CSV with header
`id,exact,share_not_median,human_not_animal,revival_not_emulation,principle_or_conditions_lost,mean_not_median,wrong_question,note`
with 0/1 in each code column (`exact` = 1 only if every other code is 0) and a one-sentence note. One line per id, all 22 ids.

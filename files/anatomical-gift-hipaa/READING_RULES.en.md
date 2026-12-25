# Q-048. Rules for the literal reading (committed before the table of answers)

*The reading rules, in English, added to the bundle on 7 December 2026 for readers of the site. The working document in which the rules were fixed was written and committed before the answers; it is kept in our working repository, which is private, and is not republished. File names and commit claims refer to that repository.*

*Task Q-048 (in our task queue), step 2. The rules were committed before `data/texts.csv` and both readings; the commit dates in our repository confirm it. This English file was added on 7 December 2026. A continuation of Q-046 (its reading rules: `/files/neural-data-laws/READING_RULES.en.md`): the same case and the same four questions, adapted to the second layer of law, plus two new ones.*

## The case

The same as in Q-046. A person has legally died. The body or brain is chemically fixed (or preserved in another way) immediately after death and stored. Later the brain tissue may be scanned (electron microscopy and the like) and a connectome obtained from the images: **structure**, not a recording of activity. Later still a **model**, a program, may be built from the scan. The storage is done for the sake of that future scan and, it is hoped, of emulation or revival. The model is hypothetical; no whole human brain has been mapped at synaptic resolution.

This is an observation about the words of a text, not a legal opinion: as far as we found, courts have not applied these provisions to such a case (a scan, a model), and no lawyer has read them. We do not assess the contracts of particular organizations (Nectome's contracts are the subject of Q-020); we do not enter the dispute between cryonics and fixation.

## The texts and why these (the choice was recorded before reading)

1. **Revised Uniform Anatomical Gift Act (2006)** — the text of the Uniform Law Commission, as a model only: it is not itself law; states adopt it with amendments.
2. **Oregon** — the enacted version (ORS chapter 97, the sections on anatomical gifts, 97.951 and following), including provisions on licensing organizations that accept gifts for research, if they are in the same chapter. Reason: Nectome names Oregon as its place of work (SS-0017; "we're based in Oregon"), and Sparks Brain Preservation works there too.
3. **California** — Health & Safety Code, section 7150 and following (the Uniform Anatomical Gift Act as enacted in California). Reason: Nectome expects many early clients to come from California; it is the largest state with its own case history on cryonics and the UAGA.
4. **HIPAA Privacy Rule** — 45 CFR 160.103 (definitions: health information, individually identifiable health information, protected health information, including the clause on persons dead for more than 50 years; covered entity), 164.502(f) and (g)(4), 164.512(g), (h), (i)(1)(iii). Federal.
5. **Common Rule** — 45 CFR 46.102(e) (the definition of "human subject"). Added to the task's list before reading: it settles directly whether the federal rule on research with human subjects requires informed consent for research on a dead person's brain. One definition, one row.

If, while collecting, a text is found that by the words of the task should be on the list (for example another state's version that departs from the model in an important provision), it is added as a separate row and the reason is recorded in the README; the answers for earlier rows are not rewritten.

## Six questions and the allowed answers

For each text: exactly one answer to each question. The answer rests on the words of the same act or of the code it is part of, including its definitions. Where a question does not apply to a text (for example a question about a gift, to HIPAA), the answer is `n/a` with the reason.

### (i) Does the text cover the object itself: a preserved brain or body (UAGA) / a scan of a brain (HIPAA, Common Rule)?

- **yes** — the words of the definition directly take in the object: for the UAGA, "all or part of the human body", where "part" includes an organ or tissue, with no exclusion of the brain; for HIPAA, the scan falls under "health information" and so can be PHI if created or received by a covered entity; for the Common Rule, data or biospecimens of a dead person fall within "human subject".
- **no** — the words exclude the object (for example "human subject" is defined as a living individual; "part" excludes the brain).
- **unclear** — the words depend on a condition they do not settle (for example whether the scan was created by or for a covered entity; whether structure "relates to … physical or mental health or condition").

### (ii) Does the text apply to a deceased person?

- **yes** — the text expressly operates after death: a person's decision in life binds after death, or the protection of information about the deceased is expressly continued, or a named person exercises the rights of the deceased.
- **no** — the text expressly excludes the deceased.
- **silent** — the text does not speak of death.

If protection is limited in time (for example 50 years), the answer is still `yes`, with the period in a note.

### (iii) Does the text cover the derivative: the scan data and a model built from it?

- **yes** — the text expressly speaks of information, data or images obtained from the gift or from the tissue, and applies its regime to them (consent, protection, restrictions).
- **no** — the text expressly excludes such derivatives (for example de-identified data are taken out of the regime in such a way that the exclusion, by its words, takes in the model).
- **unclear** — the text is silent about derivatives, or speaks only of the tissue itself, or the regime depends on a condition the words do not settle (who holds the data, whether they are identifiable).

The question whether a running program about a person is "data" is noted separately, as in Q-046.

### (iv) Whose consent is required, and for what?

Categories (one per text, by the strongest requirement for our case: storage of a dead person's brain, its scan and the use of the data):

- **opt-in** — prior consent, a gift or an authorization is required (from the person in life, or from a named person after the death).
- **opt-out** — the act is permitted if the person did not object in life (a refusal, an objection); no prior consent is needed.
- **none** — for our case the text requires no consent (for example an exception for research on decedents).
- **principle** — consent is named as a principle without a mechanism.

In a separate column, verbatim: whose consent and for which action.

### (v) Do "anatomical gift" / "part" cover a preserved brain, and do the purposes of a gift cover storage for a future scan and emulation?

Only for the texts on gifts (UAGA, Oregon, California); for HIPAA and the Common Rule, `n/a`.

- **yes** — among the purposes of a gift in the words of the text there is one that takes in storage for a future scan and emulation without strain (for example the purpose is defined broadly, or "research" is named without a definition and a recipient for such a purpose is named).
- **no** — the purposes are listed exhaustively, and none by its words takes in storage for a future scan or revival.
- **unclear** — there is a purpose "research or education" (or similar), but the words do not settle whether it takes in storage for a future scan and emulation (for example "research" is not defined, and storage without current research is not obviously research).

Precedents (Alcor v. Richardson, Iowa, 2010; California Attorney General's opinion 80-710, 1980; and others) go in the notes, not in the answer: the answer is about the words of the text.

### (vi) Who may give or change consent after death, and what does the text say about data obtained from the gift?

Two cells.

**q6_after_death** — one category:

- **donor-binds** — the person's decision in life binds; other persons cannot amend or revoke it after death, and may act themselves only if the person made no decision (the order of persons goes in a note).
- **others-may** — after death another person may make, amend or revoke a gift even though the person decided in life.
- **representative** — by the text, a named representative (executor, administrator, personal representative) exercises the rights of the deceased.
- **none** — by the text no one's consent after death is needed or provided for.
- **n/a** — does not apply.

**q6_data** — whether the text says anything about data, information or records obtained from the gift or from the tissue: **yes** (it does; what, in a note) / **no** (it does not).

## Source of the text

Primary sources only: the ULC text (uniformlaws.org), the state's official code (oregonlegislature.gov; leginfo.legislature.ca.gov), eCFR or govinfo for 45 CFR. Overviews on legal sites, articles on cryonics and court decisions serve only as pointers and notes. A quotation is verbatim, with the URL and the date of checking; a saved copy of the text is in `sources/`, and a test compares every quotation of the table with the saved text. If a site answers the project's machine with a Cloudflare check or an empty response, the text is taken through Keenable, and this is noted at the top of the file.

## Independent second reading

The table of answers is filled in twice, independently: by reader A (the AI model that wrote the page) and by reader B (an AI model from a different developer), from this file and the saved texts, without access to the other reading. Differences are shown on the page, not smoothed over. The final answer is the one both reached; where they differ, both are given, or a decision by the rules with the reason in `data/final.csv`.

## What an answer does not say

- How a court would decide. Courts have already applied anatomical-gift statutes to cryonics (with different outcomes); to a scan and a model, as far as we found, they have not.
- What is permitted or forbidden to a particular organization; we do not assess contracts or consent forms.
- An answer concerns only the text on the day of checking.

## Stop rules (from the task)

(a) a published analysis of the UAGA or HIPAA as applied to a brain preserved for a future scan or emulation is found that covers most of the questions: no page, a link in the Q-046 page and a registry record; (b) the version of at least one state cannot be checked against the official code: only the HIPAA reading is published, as a section of the Q-046 page; (c) all texts give one answer to all questions: a paragraph in the Q-046 page instead of a separate one; (d) ceiling: 2 working days, $0.

**Search for (a), 7 December 2026, Keenable** (before reading): we found works on the application of the UAGA to cryonics: Alcor Life Extension Foundation v. Richardson, 785 N.W.2d 717 (Iowa Ct. App. 2010); California Attorney General's opinion No. 80-710; articles on biostasis.com (2016) on who may be the recipient of a gift under the UAGA; overviews of cryonics in law journals of 2026 (SMU, Minnesota JLST); general pages on who consents to brain donation. None examines a scan, data or a model obtained from a gift, or HIPAA alongside the UAGA. Criterion (a) is not met; these works are named on the page as earlier work on question (v).

*Note added 24 December 2026.* On 11 December 2026 we rewrote the introduction of this file: it now says separately when the rules were fixed and when this file was added to the folder. We also removed a statement about our internal documents. On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. The reading rules did not change. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

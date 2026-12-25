# Q-052. Rules: the legal map and the literal reading of ORS 692 / OAR 830 (committed before the table)

*The reading rules, in English, added to the bundle on 7 December 2026 for readers of the site. The working document in which the rules were fixed was written and committed before the answers; it is kept in our working repository, which is private, and is not republished. File names and commit claims refer to that repository. One correction to the rules is marked in square brackets in Part A.*

*Task Q-052 (in our task queue). The rules were committed before `data/texts.csv`, both readings and the summary table; the commit dates in our repository confirm it. This English file was added on 7 December 2026. The order of work is the same as in Q-046, Q-048 and Q-050: rules → table of verbatim quotations → two independent readings (reader A and reader B) → differences shown.*

The task has two parts.

- **Part A: a summary map with no new reading.** One table by stage: "living person → death → preserved brain or body → scan → model". The cells are taken only from the published results of Q-034, Q-046, Q-048, Q-050 and Q-051 (their `table.csv`; for Q-034, `texts.csv`) and from Part B of this task. We draw no new conclusions about texts read earlier; the wording of a cell is no stronger than in the task's page; where two readings differed, the cell shows both answers, as the page does.
- **Part B: a new reading: ORS chapter 692 and OAR chapter 830 (Oregon).** Who may embalm and otherwise "preserve" a body, whether there are exceptions for anatomical gifts and research, and what is said about time limits and conditions of storage.

## Part B. The case

The same as in Q-050. An adult in Oregon dies (including after taking medication under the assisted-dying act). As soon as death is pronounced, a team begins perfusing the body with a fixative, to preserve the brain or the whole body indefinitely for a future scan and, it is hoped, emulation. In life the person left a written direction about their remains and possibly an anatomical gift for research.

The question is what **the words of the texts** say: (i) whether the text covers fixation or perfusion of a body or brain; (ii) who may do it and whether a licence is needed; (iii) whether there are exceptions for anatomical gifts and research; (iv) what time limits and conditions apply to storage.

This is an observation about words, not a legal opinion and not a set of instructions: as far as we found, courts have not applied these provisions to such a case, and no lawyer has read them. We assess no organization, its licences, procedures or documents (Nectome, Sparks Brain Preservation and others are outside the task). We give no advice on how to obtain a licence or go through a procedure. We do not discuss the ethics of assisted dying.

## Part B. The texts and why these (the choice was recorded before reading)

Oregon only, official sources only: the 2025 ORS (`oregonlegislature.gov/bills_laws/ors/ors692.html`, `ors097.html`) and the rules on the Secretary of State's site (`secure.sos.state.or.us/oard/`, the version in force on the date of checking).

1. **ORS 692.010** — the chapter's definitions: "final disposition", "holding room", "reduction". Reason: whether long-term storage is a "final disposition" depends on them.
2. **ORS 692.025** — who must hold a licence: funeral service practitioner ("supervising or otherwise controlling the transportation, care, preparation, processing and handling of dead human bodies before the bodies undergo final disposition"), embalmer ("disinfecting or preserving from decay dead human bodies"), funeral establishment, alternative disposition facility. Reason: answers (i) and (ii) directly.
3. **ORS 692.040** — to whom the chapter does not apply (including an "institution approved ... to accept bodies for education or research purposes under ORS 97.170"). Reason: answers (iii) directly.
4. **ORS 692.275 and 692.320(1)** — the certificate for a "facility for final disposition of human remains other than a cemetery or a crematorium"; the Board's power to make rules, including on "any location at which human remains are stored, temporarily held or processed prior to final disposition". Reason: (ii) and (iv) for the place of storage.
5. **ORS 97.170–97.200** — the transfer of unclaimed bodies to institutions on the Board's list for education and research; 97.180 lets such an institution "properly preserve the body upon receipt". Added before reading because 692.040(1) refers to 97.170, and without these provisions it cannot be seen what the exception relates to. The anatomical gift (ORS 97.951–97.982) and organizations that recover tissue for research (ORS 438.705–438.720) were read in Q-048 and are not reread here; the map carries their results from Q-048.
6. **OAR 830-011-0000** — the definitions of the Board's rules: "Alternative Disposition", "Alternative Disposition Facility", "Embalming", "Final Disposition", "Holding Room", "Refrigeration Unit" and so on. Reason: (i) and (iv).
7. **OAR 830-030-0004 and 830-030-0008** — scope of practice and scope of licence (who may do the "handling and preparation of human remains", and where there may be "facilities for the care and preparation, processing and handling of human remains before the remains undergo disposition"). Reason: (ii).
8. **OAR 830-030-0010** — care of remains: embalming or refrigeration after 24 hours, permission to embalm, final disposition within 20 days. Already saved and read in Q-050 for other questions; read here for the questions of Q-052. Reason: (iv).
9. **OAR 830-030-0000(1), (2) and 830-030-0040(2)–(4)** — the choice of licensee stays with whoever has the right to direct the disposition of the remains; alternative disposition facilities treat remains as crematories do; holding before disposition. Reason: (ii) and (iv) for alternative disposition facilities.

**For transparency.** The texts of ORS 692, ORS 97.170–97.200 and OAR 830 were downloaded and looked through while the list of rows was chosen, before these rules were committed; no answers were recorded before the commit.

Not included (and why): the sections of ORS 692 on prepaid contracts, cemeteries, cremation and disciplinary grounds (except the definition of "offensive treatment", if needed); OAR 830 divisions 20 (examinations), 40 (premises, records), 50 and 60: procedure and requirements for licensees, which do not change the answers to the four questions; if reading shows that they do, the text is added as a row with the reason in the README, and the answers for earlier rows are not rewritten.

## Part B. Questions and the allowed answers

For each text: exactly one answer to each question. The answer rests on the words of that text (including its definitions and direct cross-references). Where a question does not apply to a text: `silent`.

### (i) Does the text cover fixation or perfusion of a body or brain — **q1_covers**

- **names** — the text expressly names fixation, perfusion with a fixative, or preserving a brain or body for research or a scan;
- **general** — the text uses general words (for example "preserving from decay dead human bodies", "chemically treating human remains to ... delay organic decomposition") which in their literal sense take in chemical preservation of a body, without naming fixation;
- **unclear** — the words of the text may or may not take it in, depending on a condition the words do not settle (for example a definition with several purposes, of which our case has only some);
- **silent** — the text does not speak of acts that preserve a body.

### (ii) Who may do it, and is a licence needed — **q2_who**

- **licensed** — the text reserves the act (or the place where it is done) to a licensed person or facility;
- **permission** — the text is not about a licence but requires the permission of the person who directs the disposition of the remains, or another permission;
- **silent** — the text does not say who may.

### (iii) Exceptions for anatomical gifts and research — **q3_exempt**

- **research** — the text takes out of its requirements institutions that accept bodies for research or education, or anatomical gifts (to any extent);
- **other** — the text has exceptions, but not for gifts and research;
- **none** — the text sets a requirement and names no exceptions;
- **silent** — the text sets no requirements to which an exception could relate.

### (iv) Time limits and conditions of storage — **q4_storage**

If several fit, the first that fits, in this order, is taken:

- **deadline** — the text sets a time by which the body must undergo final disposition (or a time before which it may not be used);
- **conditions** — the text sets conditions of storage (refrigeration, embalming, premises, records) without a time limit;
- **defines** — the text only defines terms (for example "final disposition", "holding room") on which it depends what the time limits and conditions relate to;
- **silent** — the text does not speak of storage.

In a separate column (`note`) each reader writes briefly what the words say about whether a preserved body or brain can count as a "final disposition", or whether it must undergo final disposition. This is an observation, not an answer; it does not enter the comparison.

## Part B. Source of the text and the check of quotations

Primary sources only. A quotation is verbatim, with the URL and the date of checking; a saved copy of the text is in `sources/` (HTML converted to text: ORS from windows-1252, OAR from UTF-8; the wording of the provisions is not changed). A test compares every quotation in `data/texts.csv` with the saved text. For the OAR, the official compilation of chapter 830 for 2026 is saved as well ("Rules effective as of January 05, 2026", a PDF, SHA-256 in `sources/SHA256SUMS`); the test checks that the quotations from the OAR are in it too.

## Part B. Independent second reading

The table is filled in twice, independently: by reader A (the AI model that wrote the page) and by reader B (an AI model from a different developer), from this file and the saved texts, without access to the other reading. Differences are shown on the page, not smoothed over. The result is the answer both reached; where they differ, both, or a decision by the literal sense of the rules with the reason in `data/final.csv`.

## Part A. The summary map: how it is built and checked

- Stages (columns): **1. living** (in life: consent, direction, gift, request for assisted dying); **2. death** (certification of death, medical examiner, autopsy, moving the body); **3. preserved** (the preserved brain or body: who may preserve, storage, control over the body and the gift); **4. scan** (the scan and data about it); **5. model** (the model or emulation and its status).
- Rows: layers of law (groups of texts of one task), plus the row of Q-051 (brain-bank consent forms, not law) and the row of Q-052 (ORS 692 / OAR 830).
- Each cell is a short statement taken from the task's page, plus the answer(s) from `table.csv` with the text and the question named, plus a link to the page and the registry record. A cell with no texts read says "not read".
- All cells are set out in `data/map_cells.csv` (stage, row, task, text id, answer column, expected answer, wording). [In the published files the wording of the cells is in `data/map_cells.csv` and the expected answers are in `data/map_answers.csv`.] The script `build_map.py` reads the tasks' `table.csv` (and the `texts.csv` of Q-034), **checks** that the expected answer equals the answer in the task's CSV (including the notation of a difference, "a / b"), and prints the table for the page. A test checks that the table on the page equals what the script prints.
- The wording of the cells is no stronger than the pages; the second model checks this when it checks the page.

## What an answer does not say

- What the Mortuary and Cemetery Board, medical examiners, registrars and courts do in practice.
- What is permitted or forbidden to a particular organization; we assess no organization.
- How to obtain a licence or go through a procedure: this is not a set of instructions.
- The law of states other than those read in the tasks; federal law other than what was read in Q-048.
- An answer concerns only the text on the day of checking.

## Stop rules (from the task)

(a) a published overview is found that covers most stages of the table for brain preservation and emulation in Oregon or the United States: a link from the pages and a registry record instead of a page of our own, and the section on ORS 692 is published as a section of the Q-050 page; (b) ORS 692 and OAR 830 cannot be checked against the official texts: the page appears without that section, and the gap is named; (c) ceiling: 2 working days, $0.

**Search for (a), 7 December 2026, Keenable** (before reading; queries: an overview by stage of US law on brain preservation, scanning and emulation; ORS 692 and brain preservation; legal articles on the status of brain preservation, connectome data and emulation):

- McKenzie, Keberle, Minerva, Zeleznikow-Johnston, Harrow, "The Right to Immediate Preservation: Addressing Legal Barriers Due to Death Investigation", *Forensic Sciences* 5(2):16 (2025): the stage "death" (medical examiner, autopsy, anatomical gift) across all states; it does not examine the other stages. Already named on the Q-050 page.
- "Open problems in the welfare of brain emulations" (McNair Center, October 2026): a table of open problems with a row on law, "No current law covers emulations"; a paragraph on neural-data laws and on consent to brain donation. It does not examine the stages of death and preservation or ORS 692, and is not an overview by stage.
- A survey of physicians on preservation for future revival (PLOS ONE, 2026, 10.1371/journal.pone.0348216): mentions "significant legal uncertainty" but does not read the law.
- General works on cryonics and law (Taylor, "Dead on Arrival", 24 SMU Sci. & Tech. L. Rev. 383 (2021); BMC Medical Ethics 2026, the path "assisted dying → brain preservation" under German law), and legal articles on neurorights and on the legal personhood of emulations (ASSA Journal 2026; Frontiers in Political Science 2026): one stage each, or not tied to US law by stage.
- On ORS 692: only the texts of the statute and rules and trade notes on natural organic reduction; no analysis as applied to brain preservation was found.

No work brings together the stages "in life → death → preservation → scan → model" for the law of the United States or Oregon. Criterion (a) is not met; the works are named on the page as earlier work.

*Note added 24 December 2026.* On 11 December 2026 we rewrote the introduction of this file: it now says separately when the rules were fixed and when this file was added to the folder. We also removed a statement about our internal documents. On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. The reading rules did not change. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

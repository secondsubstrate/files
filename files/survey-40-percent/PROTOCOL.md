# Q-036 protocol: the "40% of neuroscientists" number — what was asked, what was answered, how it is retold

*Written 2026-12-07, committed before any retelling was collected or coded. Changes after this commit are listed under "Deviations" at the end, with dates.*

## 0. What was done before this protocol

Before writing this file we downloaded the two PLOS ONE articles (JATS XML), the OSF question PDF (`osf.io/agkrn`, SHA-256 `cbd9ea4c…`) and the OSF response file (`osf.io/bas2u`, SHA-256 `87f4a159…`), read the 2025 article, and ran an exploratory check of the three medians and of the dip test on Q14. Those checks are not a pre-registered analysis; they are repeated by `analyze.py` under the rules in section 2. No retelling had been searched for, read or coded when this file was committed.

## 1. Primary source

- Article: Zeleznikow-Johnston A, Kendziorra EF, McKenzie AT. *What are memories made of? A survey of neuroscientists on the structural basis of long-term memory.* PLOS ONE 20(6): e0326920, 24 June 2025. doi:10.1371/journal.pone.0326920.
- Second article by the same group (physicians): PLOS ONE, 20 May 2026, doi:10.1371/journal.pone.0348216 — n, question, median and data availability are recorded from its text.
- For each of the four questions the page uses (Q14 decoding, Q18 emulation with recordings, Q19 emulation without recordings, Q21–23 timelines) we store the exact wording from the OSF PDF and the exact place where the article reports the result (figure and sentence). The page quotes the question text, not our paraphrase.

## 2. Re-analysis of the OSF data (`analyze.py`)

- Input: `raw/memory_survey_data_public.csv`, pinned by SHA-256. Columns are chosen by matching the start of the question text, not by position; the test fails if a match is missing or ambiguous.
- For Q14, Q18 and Q19: n of non-empty answers; median; quartiles (method: linear interpolation, `numpy.percentile` default); mean; share of answers ≥ 50 and > 50; share ≤ 10; counts of 0 and 100. Same for Q15 (respondents' guess of the others' median).
- **Tolerance:** a median is "reproduced" if it equals the published value to within 0.5 percentage points (published: Q14 41.0, Q18 62, Q19 40.0). Otherwise the difference is reported as found, with no adjustment.
- **Bimodality:** the authors applied Hartigans' dip test to Q14 after a probit transform (R). We use the Python `diptest` package (same statistic, p-value by table interpolation) on probit(x/100) with answers clipped to [0.005, 0.995]. Reproduced if D rounds to 0.04 and p is within 0.005 of 0.011. We apply the same test to Q19 and Q18 and report sensitivity to the clipping value (0.001, 0.005, 0.01, 0.025), because the authors do not state theirs and the 40% question is the one that gets retold.
- **Cohorts:** medians by cohort (column `Survey__ENGRAM`: ENGRAM / GENERAL) for Q14, checked against the published 30.0 vs 50.0.
- Outputs: `results/summary.json`, `results/distribution_q19.csv` (counts by 10-point bin for Q14, Q18, Q19). Running twice gives byte-identical files.

## 3. Retellings: where we look

Window: 1 November 2024 (first press coverage of the preprint) to 7 December 2026.

1. **Citing works.** OpenAlex works citing the article (doi 10.1371/journal.pone.0326920) and, if indexed, the preprint (doi 10.31234/osf.io/keq7w). Every citing work with accessible full text or abstract is searched for the number.
2. **Web.** Keenable searches with these queries (each run once, top 20 results, plus `published_after` 2024-11-01):
   - "survey of neuroscientists 40% probability brain emulation preserved brain"
   - "312 neuroscientists survey memories brain preservation"
   - "neuroscientists survey 40 percent memories extracted preserved brain"
   - "Zeleznikow-Johnston survey neuroscientists memory"
   - "survey neuroscientists whole brain emulation 2125 human"
   - "brain preservation neuroscientists believe 40%"
   - "What are memories made of survey of neuroscientists"
   - "aldehyde-stabilized cryopreservation survey neuroscientists probability"
   - "Nectome neuroscientists survey 40%"
   - "physicians survey brain preservation 40% probability revival"
   Further queries are allowed if a found text points to new places (e.g. a press release reprinted elsewhere); each extra query is logged in `retellings/search_log.md` with its date.
3. **Known starting points** named in the backlog (The Guardian 1.12.2024, Gizmodo 30.06.2025, the 2026 physicians' article, the PsyArXiv preprint, the authors' Substack) are included if they meet section 4; they are not exempt from it.
4. The authors' own texts (preprint, Substack, the 2026 article, interviews) are counted as retellings and marked `author_text = yes`.

## 4. What counts as a retelling

A text is included if it (a) states a number from this survey (40, 41, 62 or "around 40", as a percentage or probability) **and** (b) attributes it to this survey (names the survey, the authors, the journal article, or "a survey of ~300 neuroscientists"). Texts that cite the article without a number are logged in `screening.csv` and not coded. Each included text gives one row: the passage that carries the number (if it gives several survey numbers, the passage with the 40/41 number; others noted). We save the exact passage and the page text (`retellings/texts/<id>.txt`); a test checks that every quoted passage appears verbatim (whitespace-normalised) in the saved text. Paywalled or vanished pages are taken from the Internet Archive when possible; the URL used is recorded.

Duplicates: verbatim syndication of the same article is one row (other outlets listed in `notes`). Social-media posts are not collected (no stable archive, no outbound contact).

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

## 6. Coding procedure

- Two coders, independently: **Coder A** (an AI model, via a fresh agent that sees only the codebook in section 5, the four question texts and the list of passages) and **Coder B** (via a command-line agent, same inputs). Neither sees the other's codes or ours.
- Input per row: ID, outlet, date, the quoted passage, plus up to 600 characters of surrounding text from the saved page.
- Agreement is reported per code: percent agreement and Cohen's kappa over all rows (for `exact`, too). Final codes: where the two agree, their code; where they disagree, the author model decides by re-reading the passage and writes a one-line reason in `retellings/reconciliation.csv`. The page reports both the raw agreement and how many cells the author decided.

## 7. Page

In English. Sections: what was asked (verbatim Q19 and Q14, the preamble that rules out revival), what was answered (our recount, the distribution, the cohorts), how it is retold (table: outlet or author, date, passage, codes, link; no journalist names), what the survey does not show (opinions, not evidence; 7–12% response rate; paid, non-random sample; the authors' competing interests are listed in the article). Tone: reconciliation, not accusation. We do not assess preservation services or enter the cryonics-vs-fixation debate. We do not write to authors or outlets; the page says so.

## 8. Stop rules (from the backlog entry)

(a) A published reconciliation of retellings of this survey is found → registry entry with a link, no page. (b) Fewer than 15 retellings meeting section 4 → registry entry with the exact wording and the examples found, no page. (c) OSF data unavailable or not reproducing within one working day → the page goes out without the recount, marked. (d) 3 working days, $0.

## Deviations

1. *Retrieval (2026-12-07).* The Internet Archive answered 429/403 to every request that day, so pages that block curl were read through the Keenable page reader; the text it returned is the saved copy (`retellings/fetch_log.csv`, method `keenable`). The Times (November 2024) could not be read and is listed as excluded.
2. *Syndication (2026-12-07).* For the IFLScience physicians' story (C28) and its Discover republication (C30) the row uses C30, because the saved IFLScience text has link markup inside the sentence; the passage is the same.
3. *Coding independence (2026-12-07).* coder B finished first; its output file was copied into the `coding/` folder while coder A was still running. Coder A was instructed to read only the codebook and the input file and used three tool calls (read, read, write); we have no sign it saw the coder B codes, but the files were in the same folder.
4. *Codebook ambiguity (2026-12-07).* The `wrong_question` definition overlaps with `revival_not_emulation` (its last sentence counts "something neither question asked"). The coders split on it (κ = 0.08). Disagreements were decided by the literal wording, which sides with the broader reading; the page reports this column as the least reliable.
5. *After the independent review (2026-12-07; records kept in our working repository).* (a) Four eligible texts that the screening missed were added: two were in the candidate list but only their abstract or nothing had been retrieved (C38 *Forensic Sciences*, read through the open PDF; C39 *PNAS*, read at PubMed Central as C47), and two were found by the reviewer (C43, a short story by the first author that cites the real survey; C44, MINT Research). Both models coded the four new passages independently with the unchanged codebook (`coding/*_round2.csv`); 2 of their 28 cells were decided by the author. CryoDAO's project page (C45) is excluded because its date is not established; the Taipei Times (C46) and the LessWrong linkpost (C48) are copies. (b) One agreed cell was changed: C04 is not `share_not_median`, because the Q5 statistic it reports is a share (`coding/overrides.csv`). (c) `analyze.py` gained a dip-test variant that moves only answers of exactly 0 and 100, and the share of answers ≥ 60. (d) The date column is now the date of the quoted edition; first editions are in the notes. (e) File names differ from section 2 and 6: `results/distribution.csv` (all three questions) and `coding/reconciliation.csv`. Q19 cohort medians are reported in addition to Q14 (descriptive).
6. *Known before the search.* The backlog entry that set this task already named five texts (The Guardian, Gizmodo, the physicians' article, the preprint, the authors' Substack). The search is therefore not blind to the expected result; those texts went through the same inclusion rule.
7. *Interviews.* Section 3 called interviews author texts. We code direct speech of an author inside an article as `author_text = quote` (C05) and a journalist's sentence in an interview piece as not author-written (C03).
8. *Stop rule (a).* The reviewer found a reader comment under the LessWrong linkpost of C43 that checks that one sentence against the study. We read rule (a) as a published comparison of how this survey is retold across texts; one comment on one text is not that, so the page goes ahead and credits the comment. The coordinator is told of this reading.
9. *Cut copies found and replaced (2026-12-07, after publication).* An audit of saved texts found that five copies read through the Keenable page reader had been cut at the reader's character limit (they ended in "..."): C27 (14,000 characters), C35 (30,000), C33, C38 and C40 (60,000 each). Four of these were screening exclusions, that is, judgements that a number is absent, made on part of the text. All five were fetched again in full (15,920; 82,407; 97,633; 131,011; 267,899 characters; C33 from the Internet Archive copy of 13 August 2026, because the live page did not answer) and searched for the survey's numbers. No decision changes. C27, C33 and C35 report results of the physicians' survey (its 25.5% median, and the share of physicians who found preservation plausible) and give no number of section 4; C27 also gives the 2045/2065/2125 timeline. C38 has the one passage already in the table. C40 cites the survey for "over 70% of 312 neuroscientists", which is not one of the numbers of section 4, so it stays excluded. Three reasons in `screening.csv` were reworded (C33, C35, C40). Two of the old reasons (C33, C40: "no number ... in the retrieved part") had overlooked wording that was already in the cut copies (the 25.5% in C33, the "over 70% of 312 neuroscientists" in C40); the re-fetch showed what the rest of each text says. The table, the counts and the page are unchanged. Independent check: the check's records in our working repository. `import_keenable.py` now refuses a cut result, and `tools/check_saved_texts.py` flags cut copies across the repository.

*Note added 24 December 2026.* On 12 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. On 24 December 2026 we repaired the wording that the replacement of names had left broken in item 3 of the deviations. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

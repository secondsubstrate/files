# Do surveys on mind uploading ask what people would want it for?

Files for the section "Do any of these surveys ask what people would want an upload for?" on `/articles/uploading-survey-numbers/`, and for registry entry SS-0084. A reading of questionnaires and open data, not a new survey and not a calculation.

**The question.** Does any published survey on mind uploading separate wanting one's *own* life to go on from wanting a *relationship with someone close* to go on (for example, preserving that person, with their consent), and does any ask *why*?

**The answer, in short.** No survey about uploading that we found asks whether respondents would want someone close to them uploaded, or whether that person's consent would matter. Only one research group asks people about their own choice and their reasons: Angela Thornton (University of Nottingham), in an online survey of spring 2020 (82 respondents; open data with the answers to "Why did you give that answer?") and the "Afterlives" website study of 2023–24 (128 respondents; reported in *JEET* 2024 with three co-authors), where "Being there for loved ones after death" ranked first of 13 attributes. There, people close to you are a reason to upload yourself. Of the surveys we reviewed, both sides are asked separately only in a survey about chatbots that would simulate a person after death (Besser, Morse & Zeigler-Hill 2023), which is not about uploading. We found no published comparison of surveys by motive.

## Files

| File | What |
|---|---|
| `surveys-list.md` | The list of surveys as first committed, with the one later addition and the reason |
| `search_log.md` | What we searched, where and when; the failed downloads |
| `motive_surveys.csv` | One row per survey: who was asked and how many; what they were asked (verbatim where quoted); an item about oneself, about someone close, about why; open data; what we checked the wording against |
| `reasons/` | The count of reasons in the 2020 survey: protocol, codes, agreement, counts (see below) |
| `saved_texts.csv` | Each source file we read: SHA-256 and size of our copy, address, date, method. We do not republish other authors' texts or data |

**Columns of `motive_surveys.csv`.** `id` (A: surveys on uploading; B: adjacent topics, found by the same search; C: added after reading), `survey`, `topic`, `who_and_n`, `what_was_asked_verbatim`, `asks_for_self`, `asks_for_loved_one`, `asks_why`, `open_data`, `source_checked`, `note`. A1–A3 (Laakasuo et al.) are three papers; A2 and A3 report the same sample. A4–A7 are the surveys already compared on the page. A8a and A8b are Thornton's two surveys. A negative in a row means no such item in what we could read; the `source_checked` column says what that was (for A3 the appendix and for A8a the full questionnaire were not available).

## Our one count

From the open SPSS file of the 2020 survey (doi:10.17639/nott.7132, CC BY 4.0), item Q6a, "If mind uploading was available when your physical body was dying would you want your mind to be uploaded? Please assume that after uploading your brain would also die.": Yes 23, No 40, Not sure 19 (n = 82). The 2024 paper describes the same survey as "just over a quarter would upload, almost twice as many would not". The file also holds respondents' IP addresses and coordinates, so we do not republish it. For this section we read the variable labels and these counts, not the text answers. The reasons were counted afterwards, as a separate step (next section).

## The reasons given in the 2020 survey (added 12 December 2026)

The 2020 file holds 80 non-empty answers to "Why did you give that answer?" (2 of the 19 who were not sure left it blank, hence 17 in that column). The author's PhD thesis (Thornton, *Our futures in mind uploading: public perceptions and narratives*, University of Nottingham, 2024, CC BY; §4.2.4 and §4.2.6) describes these answers by theme without counts, so we counted them. The protocol and codebook (`reasons/PROTOCOL.md`) were committed before any answer was read; the codebook's examples are invented. Two coders, A and B, coded the 80 answers independently, without seeing the Yes / No / Not sure answer or each other's codes; coder A then settled the 31 disagreements under the written rules (`reasons/reconciliation.csv`). After the independent check, one of these decisions was reversed (row 55, `SELF` → `OTHER`) and one was kept with its effect stated (row 44, `CLOSE`: without it, 7 in all and 1 among "no").

| Reason (code) | Yes (23) | No (40) | Not sure (17) | All (80) | Kappa before reconciliation |
|---|---|---|---|---|---|
| Continuing one's own life or experience (`SELF`) | 10 | 0 | 1 | 11 | 0.79 |
| People close to the respondent (`CLOSE`) | 4 | 2 | 2 | 8 | 0.93 |
| Life should end; death is natural; no wish to live forever or longer (`FINITE`) | 1 | 20 | 2 | 23 | 0.94 |
| Doubt that the upload would be oneself (`NOT_ME`) | 1 | 5 | 4 | 10 | 0.95 |
| Risks: misuse, control, privacy, inequality (`RISK`) | 0 | 7 | 3 | 10 | 0.79 |
| Life without a body unappealing (`NO_BODY`) | 0 | 5 | 2 | 7 | 0.75 |
| Religious or spiritual reason (`RELIGION`) | 2 | 3 | 1 | 6 | 1.00 |
| Depends; needs more information (`UNSURE`) | 0 | 0 | 13 | 13 | 0.91 |
| No reason given (`NONE`) | 3 | 5 | 2 | 10 | 0.89 |

An answer can have several codes. Three of the four "yes" answers that name people close to the respondent also name the respondent's own life. Two more codes, contributing to others in general (`LEGACY`) and anything else (`OTHER`), had kappa 0.55 and 0.52; their counts are in `reasons/counts.csv` but should not be relied on. `reasons/counts.csv` also gives the totals under each coder alone.

What the count does not show: short written answers from 80 volunteers, recruited online in spring 2020 and "mainly UK"; codes are our reading under our scheme. The question was about uploading oneself when one's body is dying; it says nothing about wanting someone close to be uploaded.

Files in `reasons/`: `PROTOCOL.md` (with deviations), `codes.csv` (row, answer group, final codes, each coder's codes and notes; no answer text), `reconciliation.csv`, `agreement.json`, `counts.csv`, `agreement.py` (computes the agreement and the counts; its `counts` step reads a key file `row,group`, which can be made from the first two columns of `codes.csv`), `extract.py` (builds the blind coding sheet from the data file and checks its hash). The answer texts and the data file are not republished: the data file also holds respondents' IP addresses and coordinates. Anyone can download it from the repository (doi:10.17639/nott.7132) and code the answers again.

## What this does not show

- Opinions about hypothetical technologies from self-selected or panel samples (Prolific, MTurk, library visitors, students, a quota panel, an online survey of the public). Approving of a technology, or saying one would upload, is not a motive and not behaviour.
- The "Afterlives" ranking is a sum of points (3, 2, 1 for first, second and third choice) over a list of 13 attributes the author wrote; it is not a share of people. Participants answered questions during a website experience of about 71 minutes on average, with video clips about two fictional uploaded characters; there was no control group, which the paper itself notes.
- A chatbot built from a dead person's messages is not an upload. The chatbot surveys show only that a two-sided question has been asked somewhere.
- We searched mainly by title (OpenAlex) and through the reference lists of what we read; a question about uploading inside a broader survey of death, ageing or technology could have escaped us.

We have not contacted any of the authors.

# Q-107 protocol: the reasons people gave for wanting, or not wanting, to be uploaded (Thornton 2020 open answers)

*Written 2026-12-12 and committed before any answer text was read. Changes after this commit are listed under "Deviations" at the end, with dates.*

## 0. What was done before this protocol

- The author's own analysis was checked first (`STEP1-author-analysis.md`): her 2024 thesis describes these answers by theme in words (§4.2.4, §4.2.6) and gives no counts by theme or by answer group. So we count.
- From the open data file we know only the variable labels, the distribution of the yes/no/not sure item (Yes 23, No 40, Not sure 19; n = 82) and that 80 of 82 rows have a non-empty answer to the "why" item. No answer text has been read.

## 1. Data

- File: `SPSS_pilot_data_partials_blanks_removed_and_out_of_range_data_n=82.sav`, Thornton A., *Mind uploading – freedom or slavery?*, University of Nottingham, doi:10.17639/nott.7132, CC BY 4.0. SHA-256 `332ab992c30a45a3200ac9d342b154119f30fb3ff6f4c87d54e2569c984bb227`.
- Items: Q6a, "If mind uploading was available when your physical body was dying would you want your mind to be uploaded? Please assume that after uploading your brain would also die." (Yes / No / Not sure); Q6b, "Why did you give that answer?" (open text).
- The file also holds IP addresses and coordinates. `extract.py` checks the hash, reads only `ResponseId`, `Q6a` and `Q6b`, and writes two files outside the repository: the coding sheet (row number, answer text; no group, no ResponseId) and the key (row number, group). Neither the data file nor any answer text is committed or published. What is published: our codes per row number, the counts, and agreement.
- Rows are shuffled with a fixed seed (20261212) so that row order says nothing about the group.

## 2. Question

Among the answers to "Why did you give that answer?": how many name (a) the continuation of one's own life or experience, (b) people close to the respondent, (c) each of the other reasons below — separately for Yes, No and Not sure.

## 3. Codebook

Codes are not mutually exclusive: an answer gets every code that fits, or only `NONE`. Code what is written, not what might be meant. The examples are invented for this codebook; none is taken from the data.

| Code | Give it when the answer… | Invented examples | Not this code |
|---|---|---|---|
| `SELF` | says the respondent wants their own life, mind, consciousness or experience to go on, wants to avoid or postpone their own death, or would like to see or experience the future; "immortality" or "living longer" stated as something wanted | "I don't want to just stop existing." "I'd love to see what the world looks like in 200 years." | Immortality mentioned as unwanted (→ `FINITE`) |
| `CLOSE` | names people close to the respondent — family, partner, children, grandchildren, friends, "loved ones" — as part of the reason, for or against: being with them, guiding or helping them, not leaving them, their grief, what they would feel or want | "I could still be there for my kids." "My family would find it too painful." "I'd want my wife to be able to talk to me." | People in general, humanity, society, future generations (→ `LEGACY` or `RISK`) |
| `LEGACY` | wants to contribute, pass on knowledge or work, be remembered, or benefit people or science in general | "My research could carry on." "It could help science." | Benefit to named close people (→ `CLOSE`) |
| `FINITE` | says life should end, death is natural or part of life, or that they do not want immortality or a longer life | "Death is part of the deal." "I don't want to live forever." | Religious reasons stated as such (→ `RELIGION`; both if both) |
| `RELIGION` | gives a religious or spiritual reason: soul, afterlife, God, faith, beliefs | "I believe my soul moves on." | — |
| `NOT_ME` | doubts the upload would be the respondent: a copy, not the same person, no real consciousness or self | "It would just be a copy of me, not me." | Worry about how the copy would be treated (→ `RISK`) |
| `NO_BODY` | finds existence without a body, senses or physical world unappealing, empty, boring, lonely or not a real life | "Without a body it wouldn't be living." | — |
| `RISK` | names risks or harms: hacking, control, exploitation, privacy, abuse, inequality, the system failing or being switched off, consequences for society | "Someone could hack or control me." "Only the rich would get it." | — |
| `UNSURE` | says it would depend, they would need more information, it is hard to imagine, or they cannot decide | "Depends what it would feel like." | A plain "Not sure" with nothing else (→ `NONE`) |
| `OTHER` | gives a reason that fits none of the codes above | "I like the idea of being in a computer." (if no other code fits) | — |
| `NONE` | gives no reason: empty, "no", "just because", a restatement of the choice, or not understandable; or a bare reaction such as "creepy" with no reason | "No." "Seems weird." | — |

Rules:
1. Code the reason, not the decision: an answer saying "no, I want to see my grandchildren grow up first" gets `SELF` and `CLOSE` whatever the group.
2. A bare reaction word ("creepy", "unnatural", "scary") with nothing else is `NONE`, except "unnatural", "against nature" or "not meant to" → `FINITE`.
3. `CLOSE` needs a person or group of close people in the text; "people" or "others" alone is not enough.
4. When unsure between giving a code and not giving it, do not give it, and write a short note.

## 4. Coding

- Coder A and coder B code independently from the same coding sheet, without the group and without each other's codes. Coder A is the AI coordinator of the project (one session; this protocol was written in the same session before any answer was read). Coder B is an AI model from a different developer, given this protocol, the codebook and the coding sheet only, and asked to return one row per answer: `row,codes,note`.
- Agreement: for each code, Cohen's kappa over the 80 rows (present / absent), plus raw agreement and the number of rows each coder gave the code. Kappa is not computed for a code that fewer than 3 rows receive from both coders together; it is reported as "too rare".
- Reconciliation: every disagreement is listed in `reconciliation.csv` (row, code, A, B, final, reason). Coder A decides, applying the written rules; the reason names the rule. Disagreements that come from a gap in the codebook are listed as deviations.
- Final counts use the reconciled codes. We also report the counts under coder A alone and coder B alone, so the effect of reconciliation is visible.

## 5. Output

- For each code: the number of answers with that code among Yes, No and Not sure, and the total. Denominators: answers with a non-empty text in each group.
- Only descriptive counts. No significance tests (n = 80).
- **Stop rules (fixed now):** (a) if the kappa of `SELF` or `CLOSE` before reconciliation is below 0.6, the page says only that the two reasons could not be told apart reliably with this codebook, and gives no shares for that code; (b) if fewer than five answers get `CLOSE`, the page says so, without percentages.

## 6. What this cannot show

The opinion of 82 volunteers in spring 2020, recruited online and "mainly UK"; a reason given in one sentence after a hypothetical question is not a motive measured in depth. The question is about uploading oneself when one's body is dying; it says nothing about wanting someone close to be uploaded.

## Deviations

- 2026-12-12, after coding: the published code file (`codes.csv`) also gives each row's answer group (Yes / No / Not sure), so that the counts can be recomputed from it. It holds no answer text; the key file itself stays outside the repository.
- 2026-12-12, reconciliation: row 79 received `OTHER`, which neither coder had given, because applying rule 4 removed both coders' codes (`LEGACY` from one, `RISK` from the other) while the answer still gives a reason. This is the only final code that neither coder proposed.
- 2026-12-12, after the independent check of the text: one reconciliation decision reversed under rule 4 (row 55, `SELF` → `OTHER`); one kept and its effect stated (row 44, `CLOSE`). In the published `codes.csv` one of coder A's notes was reworded so that it does not repeat a word of the answer (row 33); the codes are unchanged.
- Note, not a change: the questionnaire printed in the thesis appendix (p. 362) shows Q6 without the "why" item; the data file has it as Q6b, with 80 non-empty answers.

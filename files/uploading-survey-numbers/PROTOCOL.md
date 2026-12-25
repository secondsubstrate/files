# Q-047 protocol: four numbers about "uploading" and the four questions behind them

*Written 2026-12-07, committed before `database.xls` was downloaded or opened. Changes after this commit are listed under "Deviations" at the end, with dates.*

## 0. What was done before this protocol

- Read the PNAS article (Navarro-Peña F, Arrondo G, Barrett NF, Güell F, Madirolas G, Murillo JI, Sánchez-Cañizares J, Bernacer J. *Divergent philosophical commitments in neuroscience: Evidence from a global survey.* PNAS 123(29), 2026, doi:10.1073/pnas.2610776123) at PubMed Central (PMC13389498; saved text C47 from Q-036, kept in our working repository; the fetch is recorded in `/files/survey-40-percent/retellings/fetch_log.csv`).
- Listed the authors' GitHub repository through the GitHub API without downloading any data file: `database.xls` (1,343,488 bytes, git blob `538b963a5f2f1f6216995fc37e958f4f532d3ff0`, commit `f0bc623e455e7d3fce43c6a93fa581cfb6120f85`, 6 July 2026), `Pca-Clustering.html`, `README.md`. The README allows use "exclusively for scientific research, verification, and reproducibility", forbids commercial use, and asks that reuse cite the repository and the article.
- Read the PhilPapers 2020 result pages for "Mind uploading" (results/5094) and "Teletransporter" (results/4914), the Caviola–Saad report (arXiv:2508.00536v1) and our own Q-036 recount of the Zeleznikow-Johnston survey (`/files/survey-40-percent/results/summary.json`).
- Searched (Keenable, 2026-12-07) for a published comparison of the PNAS number with the other surveys: found only the article's own sentence and retellings of 21.85% (stop rule (b) not triggered; queries in `search_log.md`).

## 1. Recount of the PNAS item (`analyze.py`)

- **Input.** `database.xls` from commit `f0bc623…`, downloaded by `fetch_data.py` into `raw/` (not committed, not republished). The script checks the git blob SHA-1 above and records the file's SHA-256 on first download; later runs fail if either changes.
- **Item.** Columns are found by matching the start of the item text, not by position: Q16 "Advances in neuroscience will achieve" ("mental uploading") and, as a calibration item, Q15 "Advances in neuroscience will allow us to read human minds". If the file uses codes instead of text, the mapping is taken from the file's own labels and written down in Deviations. The test fails on a missing or ambiguous match.
- **Rows.** The article analyses at most 2,657 respondents (3,097 accepted the terms; 440 left more than 50% of questions unanswered or "Prefer not to answer"). If the file has more rows, we apply that rule as stated and report the count we get; if it has 2,657 rows, we use them as given.
- **Denominator.** Primary: answers coded 0–4 (blank and "Prefer not to answer" excluded). Also reported: the same share with "Prefer not to answer" in the denominator, and with all 2,657 rows in the denominator.
- **What we report.** Counts and shares for each scale point 0–4; share agreeing (3 "Partially agree" + 4 "Totally agree"); share disagreeing (0–1); neutral (2); n. Same for Q15.
- **Tolerance.** Reproduced if the share agreeing, under at least one of the three denominators, equals 21.85% to within 0.05 percentage points (and 38.34% for Q15). We say which denominator reproduces it. If none does, the difference is reported as found, with no adjustment.
- **Descriptive cuts, at most three, all named in the article (Table 1).** (1) D5 primary research area; (2) D2 age band (the article has no seniority variable; age is the nearest); (3) D8 world region lived longest. For each level: n and share agreeing with Q16. Levels with n < 30 are shown but marked "small"; no tests, no p-values, no claim that a difference is real. These are descriptive only; the article's own regressions are on latent components, not on this item.
- Running twice gives byte-identical outputs (`results/pnas_summary.json`, `results/pnas_distribution.csv`, `results/pnas_cuts.csv`).

## 2. The common measure

The four numbers answer different questions on different scales. To put the two neuroscientist surveys side by side we use one simple measure, fixed here:

- **PNAS:** share answering 3 or 4 on Q16 (agree that neuroscience *will achieve* uploading of *a human's* mental activity).
- **Zeleznikow-Johnston (PLOS ONE 2025):** share of respondents giving a probability of 50% or more, for each of Q14 (decoding some memories from a preserved brain), Q18 (emulation reproducing an animal's memory behaviour, with recordings from that animal) and Q19 (the same, with recordings only from other members of the species). Values from the Q-036 recount: 49.12% (n 226), 69.96% (n 223), 42.60% (n 223). Share above 50% is reported beside it (45.13, 61.88, 34.53).

**Caveat written before the recount.** Even on this measure the numbers are not equal in meaning. Q16 asks whether something *will be achieved*, for *a human*, with no conditions and no time limit, on an agreement scale; Q18 and Q19 ask whether something *could in theory* be created, for *an animal*, under stated conditions (a successfully preserved brain, a structural map, recordings), as a probability. A respondent who gives 50% to "could in theory" has not agreed that it "will" happen; a respondent who "partially agrees" has not given a probability. The two samples differ too (2,657 authors of neuroscience papers, 1.39% response; 312 COSYNE abstract authors and engram researchers, 7.6% response, paid completion). So the side-by-side shows the size of the gap in wording, not a change of opinion between groups.

## 3. Table of questions, verbatim

One row per question: survey, question text verbatim from the primary source, who answered and how they were recruited, scale, n, published number, what the number is (share / median / probability), and which of the four questions it answers (will it be achieved; is it possible in principle; would the result be conscious; would it be me). Questions: PNAS Q16 and Q15; Zeleznikow-Johnston Q14, Q18, Q19; PhilPapers 2020 "Mind uploading" and "Teletransporter (new matter)"; Caviola–Saad "digital minds possible in principle", "types: brain simulations" and "first digital mind". The source texts are saved in `raw/` (PNAS: the Q-036 copy; PLOS: the Q-036 OSF question file; PhilPapers: the result page text as read through Keenable, because the site returns a Cloudflare challenge to curl; Caviola–Saad: the arXiv PDF converted with pdftotext). `test_q047.py` checks that every quoted question appears verbatim (whitespace-normalised) in its saved source.

## 4. Page

In English, as a new section of the Q-036 page or a short page linked from it. Contents: the four numbers and four questions; the recount; the side-by-side on the common measure with the caveat above; "what this does not show" (opinions, not evidence; non-random samples; agreement and probability are different scales). Tone: reconciliation, not reproach; the PNAS authors' own comparison is quoted and its two halves (share vs median, human vs animal, will vs could) laid out. We do not write to the authors; the page says so. The authors' data file is not republished; derived tables are, with citation of the article and the repository.

## 5. Stop rules (from the backlog entry)

(a) No answers for the item in `database.xls`, or 21.85% not reproduced within one working day → only the table of questions, as a section of the Q-036 page, marked. (b) A published comparison of these surveys is found → link in SS-0044 and on the Q-036 page, no separate page. (c) Terms do not allow derived tables → code and the article's own aggregates only. (d) 2 working days, $0.

## Deviations

1. *Item labels (2026-12-07).* The file has no item texts: columns are named by the number in the article's Table 2 (`p15`, `p16`). We matched by that number and check the match by reproducing the two published shares (section 1); both reproduce.
2. *"Prefer not to answer" (2026-12-07).* The file codes it as a blank, so it cannot be told apart from a skipped item. Two denominators are reported instead of three: valid answers 0–4 (2,617 for Q16) and all 2,657 rows.
3. *Rounding (2026-12-07).* 572 of 2,617 is 21.857%, which rounds to 21.86%; the article gives 21.85%. Within the 0.05-point tolerance. With all 2,657 rows the share is 21.53%, so the article's denominator is the valid answers.
4. *Seniority (2026-12-07).* The file has a years-of-experience column (`yr_exp`) that the article's Table 1 does not list. The protocol fixed age band as the second cut; we keep it and do not add `yr_exp`, to stay within three declared cuts.
5. *Blank region (2026-12-07).* 210 rows have no "lived longest" region (204 among valid Q16 answers); they are shown as a "(blank)" level, not dropped.
6. *Sources (2026-12-07).* The teletransporter result page was read from the Keenable search index (copy acquired 2026-11-22), not fetched live; the uploading page was fetched live through Keenable. The population for both is the target population (confirmed by the LessWrong summary, "Philosophers (Target) 1016"). Recruitment figures are from Bourget and Chalmers, *Philosophers' Imprint* 2023 (https://philpapers.org/archive/BOUPOP-3.pdf), read through Keenable.
7. *Stop rule (b) reading (2026-12-07).* Section 0 already records the PNAS article's own one-sentence comparison; rule (b) was meant for a further, published comparison of these surveys by someone else. None was found.
8. *Commit date of the data (2026-12-07).* The GitHub API gives 6 July 2026 for commit `f0bc623`; the article's reference 54 prints "Deposited 6 July 2016", which we take as a typo. We cite the commit hash.
9. *After the independent review (2026-12-07; records kept in our working repository).* The common-measure column is relabelled "share agreeing (PNAS) or giving ≥ 50% (PLOS)": the PNAS midpoint is the neutral answer 2, so 3–4 is above, not at or above, the midpoint (at or above would be 48.26%). The last sentence of the caveat in section 2 was revised on the page: wording, subject, assumptions, scale and sample all change at once, so the gap is not attributed to wording alone. `analyze.py` also finds the Q-036 summary in the published layout. The Caviola–Saad rows in `questions.csv` quote the report's description of the questions, marked as such.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

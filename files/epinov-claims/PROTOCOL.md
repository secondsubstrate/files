# Q-079 protocol: the EPINOV trial (NCT03643016) — what has been published about its primary outcome, and how the trial is retold

*Written 2026-12-08 and committed before the collection: before the registry history was downloaded, before any search of this task was run and before any retelling was saved. Changes after this commit are listed under "Deviations" at the end, with dates.*

## 0. What was known before this protocol

From the ideas run of 2026-12-08 (backlog Q-079), which read the ClinicalTrials.gov record once and ran a few Keenable searches:

- the record of NCT03643016 showed status "Completed", 356 participants, primary completion 12 June 2023, "No Results Posted", last update posted 20 November 2026; primary outcome: freedom from seizures without disabling side effects at 12 months;
- the run found no article reporting the primary outcome;
- four retellings were noted, with these words: "proven at RCT level by EPINOV" and "validated the Virtual Epileptic Patient (VEP) methodology in 356 epilepsy patients" (openneuroscience.org, 4 July 2026); "Preliminary clinical results show…" and an assessment "by late 2026" (an EBRAINS news item); "ongoing" (HAL preprint hal-05088658, 1 December 2026); "remain largely investigational" (*Frontiers in Neuroscience*, 3 September 2026, doi:10.3389/fnins.2026.1855648);
- a *Lancet Neurology* comment of 28 March 2023 (S1474-4422(23)00082-0) raised questions about the trial before it ended.

None of these quotations has been checked against a saved copy yet. Everything in this list is rechecked by the collection below.

## 1. The questions

1. Has a result for the **primary outcome of the randomised comparison** of EPINOV been published by 8 December 2026?
2. Did the registry record change its primary outcome, its enrolment or its dates over its history?
3. How do texts published after the primary completion date describe the state of the trial, and how many of them state a result?

This task does not assess the Virtual Epileptic Patient method, does not compare it with other methods of planning epilepsy surgery, and makes no forecast of the trial's result.

## 2. What counts as a published result

A **published result** is a document, readable by us without payment or with an abstract that carries the number, that gives for the randomised comparison of EPINOV a **number for the primary outcome**: the proportion (or count) of patients free of seizures at the registered time point in at least one arm, or an effect estimate between arms (difference, ratio, odds ratio, confidence interval or P value for the primary outcome). Four kinds of document can carry it:

1. a journal article;
2. a preprint (medRxiv, bioRxiv, HAL, arXiv, Research Square, SSRN or a similar server);
3. the results section of a trial registry record (ClinicalTrials.gov; any other registry the trial is listed in);
4. a conference abstract, poster or slide set with such a number.

**Not** a published result: a statement that results exist, are "preliminary", "positive" or "encouraging" without a number for the primary outcome; a press release, news item or interview without such a number; retrospective studies of the method (for example on patients operated before or outside the randomised comparison), even when the trial's name appears in the funding or the patient source; the trial's design and protocol descriptions; secondary analyses of trial patients that do not report the primary outcome by arm.

If a document of kinds 1–4 with a number is found, kill criterion (a) applies (section 7): the task reads the retellings against that number.

A negative finding is stated only as "we did not find one in the places listed in section 3 on the dates given", never as "there is none".

## 3. Where we look for a result

Each place is checked once, on the date logged in `search/search_log.md`; the query, the number of hits and what each relevant hit is are logged.

1. **Registry.** ClinicalTrials.gov API (`/api/v2/studies/NCT03643016`) — the current record, saved as JSON; its results section and its list of references. The version history (`/api/int/studies/NCT03643016/history` and each version, or the history pages if that address does not answer) — saved. Other registries: a search by "EPINOV" and by the NCT number in the WHO ICTRP search portal and the EU Clinical Trials Register / CTIS, if they answer without an account.
2. **Literature databases.** PubMed (E-utilities) and Europe PMC (which includes preprints from medRxiv, bioRxiv and Research Square), queries:
   - `NCT03643016`
   - `EPINOV`
   - `"virtual epileptic patient" AND (randomized OR randomised OR trial)`, 2023-01-01 to 2026-12-08
   - `"virtual epileptic patient"`, 2024-01-01 to 2026-12-08 (titles and abstracts screened for a trial outcome)
3. **Preprint and repository search not covered by Europe PMC:** HAL (`api.archives-ouvertes.fr`, query `EPINOV`), OpenAlex (`search=EPINOV`, and works citing the trial's design if one is identified).
4. **Conference abstracts 2024–2026**, by Keenable search (one query each, top 10) and, where the meeting has a searchable abstract archive, that archive:
   - American Epilepsy Society annual meetings 2024, 2025, 2026 (aesnet.org abstract search: `EPINOV`, `virtual epileptic patient`);
   - European Epilepsy Congress 2024 and 2026, International Epilepsy Congress 2025 (abstract supplements of *Epilepsia*, through the PubMed/Europe PMC queries above and a Keenable query `EPINOV abstract Epilepsia supplement`);
   - Keenable queries: `EPINOV trial results`, `EPINOV randomized trial virtual epileptic patient results seizure freedom`, `EPINOV NCT03643016`, `"EPINOV" essai résultats épilepsie`, `EPINOV trial abstract 2025`, `EPINOV trial abstract 2026`, `virtual epileptic patient randomized controlled trial primary outcome`.
5. **The trial's own institutions**, one Keenable query each with the `site` filter and the word `EPINOV`: `ap-hm.fr`, `univ-amu.fr`, `ins-amu.fr`, `ebrains.eu`, `vb-tech.fr` (and the address of VB-Tech if it differs), `thevirtualbrain.org`, `humanbrainproject.eu`, `anr.fr`, `inserm.fr`.

Extra queries are allowed when a found text points to a specific document (for example, "results were presented at …"); each is logged with the date and the reason.

## 4. Registry history: what is compared

From the saved versions: for every version, the date, the overall status, the enrolment number and its type (anticipated or actual), the primary completion date and study completion date and their types, and the text of the primary outcome measure (title, description, time frame). The table `results/registry_history.csv` has one row per version in which any of these fields differs from the previous version, plus the first and the last version. We report changes as changes; whether a change is a problem is not judged here (changes of dates and enrolment are routine; a change of the primary outcome after the start of enrolment is reported with both wordings and both dates, without a verdict on its cause).

We do not say that any duty to post results was missed. Whether the trial is subject to a results-posting rule (United States law for "applicable clinical trials", European or French rules) is outside this task; the page says so.

## 5. Retellings

**What a retelling is.** A text by anyone — including the trial's sponsor, investigators and funders — that (a) names EPINOV, NCT03643016 or "the clinical trial of the Virtual Epileptic Patient" unambiguously, (b) makes a statement about the trial's state or result, and (c) is dated from **12 June 2023** (the registered primary completion date, as read before this protocol; if the history shows a different final date, that date is used and the change is listed under Deviations) to 8 December 2026. A text with no date that can be established is excluded and listed.

**Where they come from.** The four texts of section 0, then the hits of the Keenable queries of section 3 (items 4 and 5), then these queries, each run once, top 10:

- `EPINOV "virtual epileptic patient" clinical trial 356 patients`
- `"EPINOV" virtual brain twin epilepsy trial proven`
- `"EPINOV" trial validated virtual epileptic patient`
- `"EPINOV" clinical trial digital twin epilepsy surgery`
- `virtual epileptic patient clinical trial 356 patients results`
- `"EPINOV" ongoing clinical trial virtual epileptic patient 2026`
- the first and third of these with `published_after` 2025-12-08.

Journal articles found by the database queries of section 3 that satisfy (a)–(c) are candidates too.

**Ceiling: 12 retellings**, at most one per organisation or author group (the earliest-ranked text of that organisation that states the most about the result; a second text of the same organisation is listed in `search/candidates.csv` as `dropped: same source`). Priority when more than 12 qualify: (1) the four texts of section 0; (2) texts by the trial's sponsor, investigators or funders; (3) peer-reviewed articles; (4) preprints; (5) other pages — within a class, in the order found. What the ceiling drops is listed.

**What is recorded for each** (`results/retellings.csv`): id, who published it, kind (sponsor or investigator / funder or infrastructure / journal article / preprint / other), relation to the trial (investigators among the authors: yes, no, unknown), date and how the date was established, address, the **verbatim quotation** (at most about 60 words; cuts only with "[…]" inside one passage), the saved copy and its SHA-256, and the code.

**Codes** (one per retelling; assigned by the worker, an AI model; checked — not blind — by a second AI model from a different developer in the review pass; a second blind coder is not run, to stay within the budget of the checking model of this week, and because the quotation itself is published beside the code):

| Code | When |
|---|---|
| `result` | The text says, in the past or present tense and without a qualifier such as "preliminary", "expected" or "aims to", that the trial proved, validated, demonstrated or showed something about the method's clinical value, or gives a number as the trial's outcome. |
| `preliminary` | The text says that preliminary, interim or first results of the trial exist or point in some direction, and marks them as such. |
| `ongoing` | The text says the trial is under way, recruiting, in follow-up, or that its results are awaited or expected, without stating any result. |
| `completed-no-result` | The text says the trial has ended (or that the method remains investigational, unproven or awaiting evidence) and states no result. |
| `other` | A statement about the trial that fits none of the above (the reason is written out). |

If a text makes two statements that take different codes, the code of the stronger claim is assigned in the order `result` > `preliminary` > `ongoing` > `completed-no-result`, and the other statement is quoted in the notes.

A `result` code is a description of the sentence, not an accusation: the text may rest on unpublished information we cannot see. The page says so, and compares each sentence only with what the registry and the literature show on the date of collection.

**Quotation check.** `quotes.py` checks that every quotation in `results/retellings.csv`, in `results/registry_history.csv` and in `page_quotes.csv` (the quotations used on the site and in the registry entry) is found, after normalising whitespace and typographic quotes and dashes, in the saved copy named in its row; the test suite fails otherwise. Saved copies of other people's texts are kept in `texts/` and are not republished; `search/saved_texts.csv` lists each with its SHA-256, address, date and method. `python3 tools/check_saved_texts.py` must pass (no copy cut short by a reader's character limit).

## 6. What is published

- A registry entry (in our registry of checked claims, `/registry/`) with the state of the published record on the date of collection and the count of retellings by code.
- A paragraph (with a short table if kill criterion (b) does not apply) on `/articles/brain-simulation-forecasts-scorecard/`, with a "what this does not show" part that says at least: a neural-mass model of 162 regions fitted to one patient is not an emulation of a brain; we do not assess the method as a treatment aid and do not compare it with others; the absence of a published result is not a negative result; a sentence coded `result` may rest on information that is not public.
- The files of this folder except the saved copies, at `/files/epinov-claims/`.
- An event trigger appended to the list at backlog Q-063: publication of the primary outcome starts a check of the paragraph and the registry entry within 72 hours.

The trial is not a forecast and gets no row in the scorecard's tables and no verdict.

## 7. Kill criteria (from the backlog, fixed here)

- (a) A published result (section 2) exists: the task reads it against the retellings; the outputs are the same, with the number.
- (b) Fewer than three retellings are coded `result`: only the registry entry and one sentence on the page, no table of retellings on the page (the table stays in the files).
- (c) Ceiling: half a working day, $0.

## 8. Independent check

One pass of a second AI model from a different developer over the paragraph, the registry entry, the two tables and the saved copies: every quotation against its saved copy, every date, every code against the rule of section 5, the negative finding against the search log; at most one re-check. Findings and what was done with them go to the check's records in our working repository and to our fact-check log. Nothing is deployed before the check passes.

## Deviations

All dated 2026-12-08. Items 1–9 were written after the collection and before the independent check; items 10–11 after it (records kept in our working repository).

1. **One of the four texts of section 0 is outside the window.** hal-05088658, dated "1 December 2026" by the search engine the ideas run used, is an archive copy (deposited on HAL on 28 May 2025) of an article by the trial's investigators published in *Epilepsy & Behavior* in 2023 (HAL record, `search/hal_05088658_record.json`). Its sentence ("French ongoing multicenter clinical trial EPINOV") was written before 12 June 2023, so the text is excluded under 5(c). HAL refused our fetches with a bot check, so no copy is saved; the date rests on the HAL API record.
2. **The first working session did not log the Keenable queries that led it to the 17 pages it saved** (it logged the database queries and every fetch). All 17 were found again by the queries of the second session, which are logged in `search/search_log.md`.
3. **"Organisation or author group", as applied.** A web page belongs to its publisher (the site); a text republished word for word by another site (the Virtual Brain Twin project's copy of the EBRAINS news item; the AP-HM press release beside the AP-HM news page) counts as the same source; the Human Brain Project's site, now maintained by EBRAINS, counts with EBRAINS. Journal articles and conference abstracts with an author from the trial's coordinating team (INS and AP-HM, Marseille) form one author group. A job posting on ins-amu.fr written by VB-Tech ("VB-Tech | INS") is counted as VB-Tech's; VB-Tech's own pages are undated and excluded. Within a source, the text that says the most about the trial's result is kept, and the earliest-ranked one among equals: this keeps the investigators' 2024 congress abstract (enrolment finished, analysis described) over their 2023 review.
4. **"Order found", for the ceiling.** The database queries ran first (Europe PMC hits in order of first publication), then the pages the first session saved (in the order of its fetch log), then the Keenable queries of the second session. Classes 1 and 2 gave 9 retellings; the first three class-3 texts in that order fill the ceiling of 12; the rest are listed as `dropped: ceiling of 12`.
5. **Dates.** Undated pages are excluded, as section 5 says. An attempt to date three of them (VB-Tech's science page, the ANR project page, a thesis page) from the Wayback Machine was refused (HTTP 429); they remain excluded. Two of them make statements a reader might want to see (VB-Tech: "clinically validated", "now in the data analysis stage"; ANR: the trial "a été conduit"); they are quoted in `search/candidates.csv`.
6. **Quotation check.** Besides typographic quotes, dashes and whitespace, `quotes.py` drops spaces next to brackets and before , ; : . (Europe PMC full texts keep such spaces where citation markers were removed), and it accepts a change of case in the first letter of each part of a quotation (a part may start mid-sentence). Nothing else is forgiven. (The last clause was added after the independent check, which pointed out that the code already did this.)
7. **Downloads not kept in git.** The downloaded pages, PDFs and XML (`raw/`, about 56 MB, mostly three congress abstract books) are not committed. The text of each, as our tests read it, is in `texts/` with its SHA-256 in `search/saved_texts.csv`, and for PDFs the SHA-256 of the downloaded file as well. Saved copies of other people's texts stay out of the published files, as section 5 says.
8. **Kill criterion (b) applies.** One retelling is coded `result` (fewer than three), so the page gets no table of retellings (the table stays in the files). The page carries one sentence of finding and one sentence with the "what this does not show" points of section 6; the registry entry carries them in full.
9. **Other registries.** The EU Clinical Trials Register rejected our request; CTIS was not tried (its full search needs an account). WHO ICTRP mirrors the ClinicalTrials.gov record, with empty results fields.
10. **Search coverage, as run (found by the independent check).** (i) The American Epilepsy Society abstract archive needs a browser session; instead of searching it directly for `EPINOV` and `virtual epileptic patient`, we ran one Keenable query restricted to `aesnet.org`. (ii) OpenAlex was searched for `EPINOV` only; the works citing the trial's design abstract were not searched (the design abstract we identified is in the 2024 congress abstract book; we did not check whether OpenAlex lists it as a work). (iii) In WHO ICTRP we opened the trial's own record by its NCT number instead of running the two searches (`EPINOV`, the NCT number) in the search portal. (iv) For the Keenable queries the log names the relevant hits, not the number of hits of each query, and the eight retelling queries of section 5 are logged together. (v) Seven of the 71 Europe PMC hits from June 2023 could not be read in full (search log, section 2). The negative finding is stated for the places as searched.
11. **One code changed after the independent check.** R08 (Padova talk abstract) was coded `completed-no-result` on the clause "has just finished clinical evaluation"; the same sentence begins "Both examples are undergoing prospective randomized clinical trialing", so by the precedence rule of section 5 the code is `ongoing`. The counts became `result` 1, `preliminary` 1, `ongoing` 9, `completed-no-result` 0, `other` 1. Kill criterion (b) is unaffected.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

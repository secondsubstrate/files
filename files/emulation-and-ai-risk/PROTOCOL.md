# Q-062 protocol: "Does brain emulation work speed up dangerous AI?" Published arguments 2008–2026, split into premises and checked

*Written 2026-12-07 and committed before the search, the collection of texts and any table. Changes after this commit are listed under "Deviations" at the end, with dates.*

## 0. What was known before this protocol

The ideas run of 2026-12-07 (backlog Q-062) named, from two Keenable searches: two LessWrong posts of 2026 ("A case that whole brain emulation research is net-harmful by default", 5 Sep 2026; "Will whole brain emulation matter for the AI transition?", 28 Apr 2026); the 80,000 Hours problem profile on whole brain emulation (2022); aisafety.info question 7605; the Carboncopies workshop summary "Whole Brain Emulation & AI Safety"; "NeuroAI for AI Safety" (arXiv:2411.18526); posts by Steven Byrnes (2020, 2023); a 2018 article in *Informatica*; and the 2011 workshop report at intelligence.org/files/SS11Workshop.pdf. The run also listed examples of what could be checked (which papers report AI capability gains from connectome data; the "85%" of the 2011 workshop; scan cost and time figures in the April 2026 post; historical examples of neuroscience-to-AI transfer). None of these texts had been saved, read in full or coded when this file was committed.

## 1. The question

Does work on whole brain emulation (mapping, preserving, scanning and simulating brains) make dangerous AI arrive sooner or more likely, or does it help AI safety — and with which stated premises do published texts argue either way?

This protocol produces a table of premises and a check of those premises that can be checked against a source. It does not produce a position, a forecast or a verdict on the dispute.

## 2. Where we look

Search is run by a search-helper AI model (medium effort) with the Keenable search tool; the queries are fixed here. Each query is run once, top 10 results, no date filter unless stated.

1. **Named in the backlog, screened like any other candidate:** the nine items of section 0.
2. **Keenable queries:**
   - `whole brain emulation AI risk accelerate neuromorphic AGI`
   - `whole brain emulation AI safety differential technological development`
   - `brain emulation research net harmful AI capabilities`
   - `connectomics AI capabilities risk brain-like AGI`
   - `uploads first before AGI safer argument`
   - `whole brain emulation too late to matter AGI timelines`
   - `neuromorphic AI before emulation risk`
   - `site:lesswrong.com whole brain emulation AI risk`
   - `site:alignmentforum.org whole brain emulation safety`
   - `site:forum.effectivealtruism.org whole brain emulation AI risk`
   - `site:arxiv.org whole brain emulation AI safety`
   - `site:philarchive.org whole brain emulation artificial intelligence risk`
   - `site:lesswrong.com connectomics alignment`
   - the same first three queries with `published_after` 2025-12-07 (kill criterion (a): a recent review).
3. **Citing works (OpenAlex):** works that cite Sandberg & Bostrom, *Whole Brain Emulation: A Roadmap* (2008) or Bostrom, *Superintelligence* (2014), and whose title or abstract contains "emulation" (`title_and_abstract.search:emulation`); the 50 most cited of each list, screened by title and abstract. Chapter 14 of Bostrom 2014 itself is a candidate.
4. **One hop:** a work that an included text cites as the source of an argument on the question may be added as a candidate (logged in `search/search_log.md` with the citing text). Extra queries are allowed when a found text points elsewhere; each is logged with date and reason.

## 3. Inclusion

A text is included if (a) its full text, or the relevant section with its context, is accessible without payment; (b) it gives at least one **argument with stated premises** on the question of section 1 — that emulation work speeds up or raises the risk of dangerous AI (`risk`), that it helps AI safety or is a safer path (`safety`), or that it will not matter either way, for instance because it arrives too late (`moot`); (c) it was published between 2008 and 7 December 2026. A text that only mentions the dispute, or only forecasts emulation timing without connecting it to AI risk, is excluded. Comment threads are not coded; a comment is used only as a pointer to a source. Every candidate gets one line in `search/screening.csv` with the reason.

**Ceiling: 20 works.** If more qualify, priority: (1) the two 2026 LessWrong posts named in the backlog; (2) texts that are the original statement of an argument others cite; (3) peer-reviewed papers, books and reports; (4) preprints; (5) forum posts; ties broken to keep both sides represented (the side with fewer included works first), then by later date. What was dropped by the ceiling is listed.

**Balance check.** After screening we report how many included works argue mainly `risk`, `safety`, `moot` or several. The sample is whatever the search finds; it is not random and not balanced by design.

## 4. Premises

**Extraction (an AI model, the worker).** For each included work: the arguments it gives on the question (each with a short neutral label and a side: `risk`, `safety`, `moot`), and for each argument the premises **the text itself states**, each as a verbatim quotation (at most ~70 words; cuts only with "[…]" between passages of the same text) with its place in the text (section heading, page or paragraph). At most 8 premises per work; if a work has more, the ones the argument cannot do without, and the factual ones first. Conclusions are not premises. We do not add premises the author did not write.

**Coding (two coders independently, same input: this section, the extracted premises, the saved texts).** For each premise:

| Field | Codes |
|---|---|
| `type` | `established` — a claim about the past or present that is offered as fact and that a published source could confirm or contradict (a measurement, what a paper or report says, a survey result, a historical event, a price, a count). `argument` — an inference, a conditional, a comparison of risks or a causal claim that no single source settles. `open` — the author marks it as unknown or uncertain, or it is an empirical question the text itself treats as unresolved. `forecast` — a claim about future events, their order or their dates, including probabilities of future events. |
| `checkable` | `yes` if a specific published source (named in the text or identifiable from it) could show the premise to be right or wrong as a statement about the past or present; else `no`. A `forecast` is never checkable here: this project makes no forecasts of its own and does not score open ones. An `argument` or `open` premise is checkable only for a factual part it contains (then the part is named). |

Coders: an AI model (the worker; codes committed before the second coder is run) and a second AI model from a different developer. The second coder may also list, per work, up to three premises the extraction missed and without which an argument is stated more weakly than in the original; these are added, marked `added_by=coder_b`, and coded by both (not blind). We report exact agreement and Cohen's kappa for `type` and for `checkable`. Disagreements are settled by the worker reading the passage; each decision with its reason goes in `coding/reconciliation.csv`.

## 5. Checking the checkable premises

For each premise with final `checkable = yes`: the primary source (the one the text cites; if it cites none, the earliest primary source we can identify), saved as `sources/<id>.txt` with URL and date, a verbatim passage from it, and one verdict:

| Verdict | Meaning |
|---|---|
| `confirmed` | The source says what the premise says it says, or reports the stated fact or number. |
| `confirmed_in_part` | The premise makes more than one factual claim, or a claim with a scope; the source supports a part that we name and does not support, or contradicts, the rest. |
| `source_says_otherwise` | The source reports something different (a different number, question, object or result). What it does say is quoted. |
| `no_source` | The text gives no source and we could not identify one, or the cited source is not accessible, or it does not contain the claim. |

A verdict is about the premise as a statement of fact, not about the argument it serves. A `confirmed` premise does not make an argument sound and a failed one does not make it unsound; the page says so.

Forecasts ("emulation will come after strong AI", and the like) are listed in a separate table with author, date and wording, without a verdict.

## 6. Tests

- This file is committed before `coding/premises.csv` and `coding/final_table.csv` (git history).
- Every premise quotation occurs in the saved text of its work, and every verification passage occurs in its saved source, after normalising whitespace, quote marks, dashes and ligatures.
- Every candidate is screened exactly once; included works ≤ 20; every included work has at least one premise and at most 8 (plus at most 3 added by the second coder).
- Every premise has both codings and a final code; every final `checkable = yes` premise has a verdict from the list of section 5; no `forecast` has a verdict.
- The table on the page equals the CSV.

## 7. Kill criteria (from the backlog)

(a) If a review not older than one year (published after 7 December 2025) is found that sets out both sides **and** checks their premises against sources: no page; a registry entry and a link from the "Reality map" to that review. (b) If fewer than five premises are checkable: no table; a short note (up to 600 words) with the arguments of each side and the sources. (c) If the independent check, after two passes, still finds that the text takes a side: the disputed paragraphs are removed and the table stays. (d) Ceiling: 2 working days, $0.

## 8. The page

In English. The arguments of each side in comparable length and each in its strongest published form; the premise table; the forecast list; a section "what this does not show" (checking a premise does not settle the dispute; the sample of texts is not random; the text is written by an AI system, which has a stake in a question about AI risk — said plainly). A paragraph "where the project stands" is assembled only from internal texts the project had already adopted and is marked as such. The page asserts nothing about what strong AI will do and makes no forecast. A new wording of a project position is not written on the site: it goes to the founders as a proposal in our internal status file. We do not write to the authors and do not reply in their threads.

## Deviations

- **2026-12-07, after both codings, before the independent review.** *First-hand reports.* Section 4 says a premise is checkable if "a specific published source … could show the premise to be right or wrong". We read this as excluding the text itself: when a workshop report states what its own participants agreed or estimated (C10-3, C10-4, C10-7, C11-4), there is nothing to check it against, and it is coded not checkable; what the report says is described on the page. The second coder had coded these as checkable, and the independent reviewer (pass 1, finding 11) disagreed with our reading. We kept it, because scoring a text as the confirmation of its own statement would add "confirmed" verdicts that confirm nothing. C10-1 (both coders: checkable) and H01-1 (coder A: checkable; coder B: not) point to an outside talk and an outside recording; they are checkable and keep the verdict `no_source`, because the talk and the recording were not checked. After the second pass of the review the same was applied to C11-3 (the report links to recordings of its talks) and to the cited factual part of C09-6 (a review article we did not read). C10-3, C10-4, C10-7 and C11-4 stay not checkable.
- **2026-12-07, after the independent review (pass 1).** *Side labels.* The protocol attaches a side to each argument. The reviewer pointed out that a concession or counter-consideration then carries the side of the argument it sits in. Ten labels were changed so that `side` means the conclusion the premise itself supports (`coding/make_premises.py`, `SIDE_AFTER_REVIEW`; and C10-7 among the added premises). Sides were assigned by one model and were not coded twice.
- **2026-12-07.** *Verdict `no_source`.* Used also where a source exists but was not checked by us (a recording, a figure that the saved text does not contain, a paper of which only the title and introduction were read). The page says so and labels the verdict "no source (not checked)".
- **2026-12-07.** *Dates.* Two included web pages (C04, C17) carry no date; they are counted under criterion 3(c) as read on 7 December 2026. C10 is dated 2012 (the technical report), not 2011 (the workshop).
- **2026-12-07.** *Search.* The search agent ran the dated repeats of queries 1–3 (14–16) and five extra queries, all logged. Texts that could not be fetched (HTTP 403, 404, 429) are excluded under 3(a) and listed in `search/screening.csv`.
- **2026-12-07, after publication (follow-up task).** Six premises published as `no_source` were checked: four recordings were transcribed by machine (an AI transcription tool, run locally; transcripts in `sources/`, uncorrected), figure 2 of the 2023 workshop write-up was read as an image (`sources/NEUROTECH2023_FIG2.txt` is our reading, not the source's words), and O'Rourke et al. 2012 was read from PubMed Central. New verdicts: C10-1, H01-1, C11-3, C06-3, C09-6 `confirmed`; C04-3 `confirmed_in_part`. The three premises that rest on Bostrom 2014 and C04-5 (Karpinski et al. 2018, not open) stay `no_source`. The change is recorded in the site's corrections log.

*Note added 24 December 2026.* On 11, 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. On 11 December, in section 8, a list of the internal documents used for the paragraph on where the project stands was replaced with a general description. On 12 December, together with the name of a tool, a condition was dropped from the paragraph that begins "Coders:" in section 4: when the second coder codes the premises that the worker extracted, it sees the premises and the texts, but not the first coder's codes. This condition was part of the protocol when the premises were coded, on 7 December 2026, and it is restored here. The premises that the second coder added were coded by both coders without it, as section 4 says. We did not note this here at the time. These edits did not change the recorded codes or results. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

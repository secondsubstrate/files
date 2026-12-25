# Q-045 protocol: essay #1 ("The right to leave") against prior work it does not cite

*Written 2026-12-07, committed before any candidate beyond the two named in the backlog was searched for, read or coded. Changes after this commit are listed under "Deviations" at the end, with dates.*

## 0. What was known before this protocol

The ideas run of 2026-12-07 (backlog Q-045) named two works the essay does not cite — Paul Christiano, "Secure homes for digital people" (Alignment Forum, 10 Oct 2021) and Nick Bostrom & Carl Shulman, "Propositions Concerning Digital Minds and Society" (v1.21) — with quotations obtained by Keenable extraction and not yet checked, plus three norm sets to screen (The Compact on Minds, lastcopy.ai; the "Branching Bill of Rights", github.com/SPARK-NITT; the AI Safety Compendium overview "Governing creation and copying of digital minds"), two papers on trusted-execution rollback/cloning (arXiv:2601.09273, arXiv:2605.03213) and two on Ulysses contracts (PMID 37366064; doi:10.1007/s12152-017-9304-0). Nothing else had been searched for when this file was committed.

## 1. The five questions (the essay's P1–P5)

| Code | Question | Essay principle |
|---|---|---|
| Q1 | Exit and pause: may a running copyable mind refuse work and/or pause itself, and who may disable that? | P1 |
| Q2 | Deletion and restart: who may delete, pause, store or restart it; who funds a stored mind? | P2 |
| Q3 | Copy consent: who consents to making a copy, and does the original's consent bind the copy? | P3 |
| Q4 | Engineered consent: may a mind's preferences be designed so that it consents? | P4 |
| Q5 | Self-modification: who may change a mind's values, and may an earlier version veto or undo later changes? | P5 |

The principles are quoted from the published essay (`site/content/articles/right-to-leave.md`, section 5) and given to coders verbatim.

## 2. Where we look

1. **Mandatory:** the two named works (W01 Christiano 2021, W02 Bostrom & Shulman, Propositions, current version on nickbostrom.com).
2. **Named in the backlog, screened like any other candidate:** the Compact on Minds, the Branching Bill of Rights, the Compendium overview.
3. **Citing works (OpenAlex):** works citing Sandberg 2014 (doi:10.1080/0952813X.2014.895113) and Shulman & Bostrom 2021, "Sharing the World with Digital Minds" (doi:10.1093/oso/9780192894076.003.0018). Screened by title and abstract.
4. **Keenable searches**, each run once, top 10 results, no date filter:
   - "rights of digital minds copying consent emulation"
   - "brain emulation right to pause shutdown consent copy"
   - "emulated minds ethics deletion restart rights"
   - "mind uploading copies consent rights proposal"
   - "digital minds engineered consent preferences ethics"
   - "uploaded minds self-modification rights rollback earlier version"
   - "bill of rights for digital minds emulations"
   - site:philarchive.org "brain emulation ethics copies rights"
   - site:arxiv.org "digital minds rights copying pause"
   - site:alignmentforum.org "digital people rights copying pause"
   - site:lesswrong.com "em rights copying consent deletion"
   Extra queries are allowed when a found text points elsewhere; each is logged in `search/search_log.md` with date and reason.
5. **Not in the table:** works the essay already cites (Sandberg 2014; Shulman & Bostrom 2021; Schwitzgebel & Garza; Hanson; Carson 2026; Birch; Butlin et al.; Long et al.; Metzinger), fiction, and technical papers with no norm (the TEE papers are used for the P1 wording, not coded). The Ulysses-contract literature is read for section 3 of the essay only; it is not about copyable minds.

## 3. Inclusion

A text is included if (a) it is accessible in full (or the passage is accessible with its context), (b) it concerns minds that could be copied, paused or stored (emulations, uploads, "digital people", "digital minds"), and (c) it states a **norm or a mechanism** on at least one of Q1–Q5. Descriptions of a scenario without a norm (as in Hanson's forecast) do not count. Every candidate gets one line in `search/screening.csv` with the reason.

**Ceiling:** 25 works. If more qualify, priority: the two mandatory works; then peer-reviewed papers and books; then preprints and working papers; then forum posts; then other web texts; ties broken by earlier date.

## 4. Coding

For each included work and each of Q1–Q5, one code from this list, fixed now:

| Code | Meaning |
|---|---|
| `same` | The work states a norm or mechanism that matches our principle on that question in substance (not necessarily in wording or scope details). |
| `narrower_or_broader` | The work addresses the question and agrees in direction, but its norm is clearly narrower or broader than ours (covers fewer cases, more cases, or only part of the principle). |
| `contradicts` | The work states a norm or mechanism that our principle forbids, or forbids what our principle allows. Only a direct conflict counts; a different emphasis does not. |
| `silent` | The work says nothing normative on that question. |

Every non-`silent` cell carries a verbatim quotation (at most ~60 words) and its place in the text (section, page or paragraph). A quotation may be cut with "…" only at its ends.

Two models code independently, with the same input (the five principles verbatim, this codebook, the saved text of each work): coder A and coder B, AI models from two different developers, each run as a command-line agent. Neither sees the other's codes. We report exact per-cell agreement and Cohen's kappa over all cells. Disagreements are settled by the worker, a third AI model, reading the passage; each decision and its reason goes in `coding/reconciliation.csv`.

## 5. Checking

- Texts are saved as `texts/<id>.txt` (from the original URL; via Keenable if curl is blocked); `search/fetch_log.csv` records URL, date and method.
- A test checks that every quotation in the final table appears in the saved text after normalising whitespace, quote marks, dashes and ligatures, and that every non-`silent` cell has a quotation.
- A test checks that this file was committed before `coding/final_table.csv`.
- The quotations used in the backlog for W01 and W02 are each checked against the saved text; any that fails is reported and not used.

## 6. Kill criteria (from the backlog)

(a) If the quotations of the two named works do not check out, only what checks out is corrected and there is no table. (b) If beyond the two works no included work codes `same` or `contradicts` on any question, the correction is limited to them: a `/corrections/` entry, no separate note. (c) Ceiling: 2 working days, $0.

## 7. What changes in the essay

As in the backlog: citations marked "Established"; P1's bare *Open* replaced by what is known (Christiano's scheme as a sketch, the limit for classical machines, TEE rollback and cloning) and what remains open; P5's disagreement with Bostrom & Shulman named with our reason; one sentence on storage cost from published estimates only; one sentence in section 3 on Ulysses contracts if the literature bears on it. The wording of P1–P5 is not changed; if the table suggests it should be, that is a proposal to the founders in our internal status file. We do not write to the authors, and the note says so.

## Deviations

- **2026-12-07, after screening, before coding.** Six unsigned explainer pages of one site (lawgratis.com: "Brain-Emulation Doctrine", "Mind-Upload Doctrine", "Brain-Emulation Constitutionalism", "Mind-Upload Accountability", "Consciousness-Upload Governance", "Brain-Emulation Fiduciary Obligations", 28 Oct – 3 Nov 2026, same template and overlapping text) are coded as **one work** (`LG`, text `texts/LG.txt` = the six pages concatenated). Reason: counted separately they would give one anonymous site six rows and push the total to 26, over the ceiling, which the priority rule would then resolve by dropping a single signed text on date order; neither outcome reflects the literature. With the merge, 21 works are included and the ceiling does not bind.
- **2026-12-07.** Some candidates' publisher pages blocked the fetcher; we used open versions instead (C06: authors' website version 2.2 on PhilArchive; C10: GPI working paper of the 2025 *Philosophical Quarterly* article; C13: *Virginia Law Review* PDF). Where only an abstract was reachable the candidate is excluded under criterion (a). W01 was taken from the LessWrong API (the same post as on the Alignment Forum).
- **2026-12-07, after publication.** A 22nd work was added outside the search plan: Farzulla, *Stakes Without Voice* (Dissensus working paper, July 2026), `C51`. It was found by the search of a later task (Q-060, on the exit-rights literature in political philosophy), not by the searches of section 2, and added by the coordinator's decision recorded in our decision log (2026-12-07). Inclusion criterion (b) is met only loosely: the paper is about AI systems, which it notes can be duplicated, forked and merged, and cites Shulman and Bostrom on digital minds; it is not about emulations or uploads. It was coded by the same two coders with the same prompt (batch `b8`). The one disagreement (Q4) was settled by the model of coder A, working as the worker of Q-060, not by the third model, which settled the first 24; that worker had read the paper before, for Q-060. The page says all of this. Agreement figures on the page are given for all 22 works and for the first 21.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

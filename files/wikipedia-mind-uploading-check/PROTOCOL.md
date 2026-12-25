# Q-061 protocol: the English Wikipedia article "Mind uploading" against its own sources and later primary sources

*Written 2026-12-07 and committed before the article text was downloaded, extracted or coded. Changes after this commit are listed under "Deviations" at the end, with dates.*

## 0. What was known before this protocol

- The task entry (Q-061 in our task queue) reports a probe of revision 1389689900 by the ideas run: six observations (a sentence given as Henry Markram's words; no mention of connectome projects; the 2008 roadmap table without outcomes; two synapse counts; the Nectome section ending in 2018; an "85%" figure from a 2011 workshop). These are leads, not results: each is coded here by the same rules as every other row.
- Revision metadata were read through the Wikipedia API (revision id, timestamp, size, SHA-1). The article text itself was not read by the coder who wrote this protocol.

## 1. Version

- Article: "Mind uploading", English Wikipedia, revision **1389689900** (2026-12-05T03:01:34Z, 77,209 bytes, SHA-1 `53dd7babc8806afd01b4d99048a74282d168f769`).
- Permanent link: https://en.wikipedia.org/w/index.php?title=Mind_uploading&oldid=1389689900
- `fetch.py` downloads the wikitext of exactly this revision through the API and fails if the SHA-1 differs. Everything on our page is about this revision only.
- Licence: Wikipedia text is CC BY-SA 4.0. We quote single sentences, each with the article title, the revision and the section; the saved wikitext is kept in the repository with the same attribution and is not republished on the site.

## 2. Scope

**In scope** — statements of fact about the state of the science and about projects, in these parts of the article: the lead; "Speed" (wherever the article puts the discussion of computing speed and requirements); "Relevant technologies and techniques"; "Brain simulation" (wherever the article lists simulation projects); "Commercial brain preservation proposals"; "Emulation timelines and AI risk". If a heading named in the task entry is absent in this revision, the nearest section that carries the same content is used and the mapping is written under Deviations.

**Out of scope** — philosophy (personal identity, consciousness), ethics, law, political and economic consequences, fiction and popular culture, "See also", notes and reference lists.

**What counts as a statement.** One sentence (or one clause of a long sentence, or one table row) that asserts something checkable: a number, a date, a named achievement or project status, a forecast attributed to someone, a quotation or an attributed opinion, a statement of what is or is not currently possible. Definitions, statements of possibility with no checkable content ("might", "could in principle") and pure argument are not statements for this table.

**Ceiling: 60 statements.** The extractor lists every candidate in article order. If there are more than 60, a script keeps them section by section in proportion to each section's share of candidates (largest remainder), taking the first candidates of each section in article order; nothing is picked by hand. The six leads in §0 are included if they are in scope, and count towards the 60.

## 3. Extraction

- `wikitext.py` turns the saved wikitext into plain text per section, replacing each `<ref>` with a marker `[r12]` and writing a table of references (marker, reference text, URLs). It is deterministic and tested.
- The extractor (a search-helper AI model) reads the plain text and returns, for each candidate: section, the sentence **verbatim**, and the reference markers attached to it. It does not judge the statement.
- **Reference attached to a statement:** the reference marker(s) placed inside or at the end of the sentence; if there are none, the next marker in the same paragraph with no other statement's own marker in between (Wikipedia practice of one reference covering several preceding sentences). If neither exists the statement has no reference.
- `test_q061.py` fails unless every quoted sentence occurs verbatim (after whitespace normalisation) in the plain text of the named section, and unless the plain text is reproduced from the saved wikitext.

## 4. Codes

Two things are coded for each statement.

**A. `source_check` — the statement against the reference the article attaches to it.**

| Value | Meaning |
|---|---|
| `supported` | The attached source says what the sentence says: same number, date, attribution and scope. Ordinary paraphrase and rounding the source itself would accept count as supported. |
| `differs` | The attached source was read and says something else. Sub-kind (`differs_kind`): `contradicts` (different number, date, name or direction); `not_in_source` (the source is on the topic but does not contain the statement); `attribution` (the words or view belong to someone other than the person the article names, or a paraphrase is presented as a quotation); `overstated` (the source is weaker, narrower or more conditional than the sentence). |
| `unsourced` | No reference is attached under the rule in §3, or the article itself marks the sentence "citation needed". |
| `uncheckable` | A reference is attached but we could not read it: paywalled, a book we do not have, a dead link with no readable copy. Tried in this order: the URL in the reference; the DOI; an open copy at the publisher, PubMed Central, arXiv or the author's page; an archived copy. What was tried is recorded. |

When several references are attached, the statement is `supported` if any one of them supports it; `differs` only if all readable ones differ; `uncheckable` only if none could be read.

**B. `outdated` — `yes` / `no` / `na`.**

Coded only where the sentence speaks about the present state: present tense about what exists or is possible, "as of <year>", "currently", "to date", "not yet", "the largest/first/only", or a project described as ongoing or planned. Otherwise `na`. `yes` requires a later **primary** source (peer-reviewed article, preprint, report by the project itself, official announcement) showing that the state described has changed in a way that makes the sentence untrue or materially incomplete as a description of the present. A record in our registry (`/registry/`) with such a source is enough. A later source that merely adds detail is `no`.

**Final code (one per statement), in this order:** `differs` if `source_check` is `differs`; otherwise `outdated` if B is `yes`; otherwise the value of `source_check`. The table shows both columns as well, so a sentence that is supported by its own source and outdated is visible as such.

**`outdated` is not an error of the article.** A sentence that correctly reports its source and has since been overtaken is reported as overtaken, not as wrong. The page says this in the text and in the table legend.

**Internal inconsistency** (the article gives two different values for one quantity) is recorded in `notes` of both rows and reported separately; it changes no code by itself.

## 5. Two coders

- Coder 1: an AI model (also wrote this protocol and will write the page). Coder 2: coder B (a command-line agent), with this protocol, the statements, the reference table and the saved source texts, but without coder 1's codes or notes.
- Both read the same saved source texts (`sources/`), fetched once by `fetch_sources.py`/Keenable and saved with URL and date. Coder 2 may mark a source text insufficient; then coder 1 looks for a better copy and both re-code that row.
- For B, each coder names the later source from its own knowledge or from the registry. A later source is used only after it has been fetched and the supporting passage saved; a source that cannot be fetched does not make a row `outdated`.
- **Agreement** is reported before reconciliation, for the final code and for A and B separately: raw agreement and Cohen's kappa (`agreement.py`).
- **Reconciliation.** Each disagreement is re-read against the source. The final code and the reason go to `reconciliation.csv`. Where the source text does not settle it, the more cautious code wins: `supported` over `differs`, `no` over `yes`, `uncheckable` over either.
- **Independent check** (a separate independent check run, after the page is drafted): every quotation from the article against the saved revision; every quotation from a source against the saved source text; nothing attributed to the article that this revision does not say; no `outdated` row described as an error. Logged in our fact-check log.

## 6. Correction lines

For every row whose final code is `differs` or `outdated` the table gives a ready sentence a Wikipedia editor could use, with its source. We do not edit Wikipedia and do not post on its talk page; the page says so.

## 7. Registry

A new registry record is made only for a statement the page itself makes and no existing record covers. Existing records are linked.

## 8. Stop rules (from the task entry)

(a) With at least 30 statements coded, fewer than five final codes `differs` + `outdated` together: no page; findings go to `notes` of the related registry records and one line in our internal status file. (b) A published check of this article against its sources is found (search repeated at the start, logged in `search_log.md`): no page; link in `notes` of SS-0049. (c) The article is rewritten during the work so that more than a third of the rows change: re-code once on the new revision; if it happens again, stop with what is done. (d) Ceiling 1.5 working days, $0.

## 9. What will be reported whatever the result

Counts per code; agreement; the list of `uncheckable` rows with what was tried; the six leads of §0 each with its code, including any that turn out `supported`.

## Deviations

All dated 2026-12-07. Deviations 1–4 were made while coder 1 was reading, before coder 2 ran; coder 2 received the protocol with them.

1. **Table rows.** The eight rows of the table in "Computational complexity" carry no marker of their own, and no marker follows them. They take the reference of the line that introduces the table ("Required computational capacity strongly depends on the chosen level of simulation model scale: [r7]"), which the table caption also names ("Estimates from Sandberg, Bostrom, 2008"). Implemented in `select_statements.py` (`refs_rule = table`).
2. **A marker inside a parenthesis** belongs to the parenthesis. In "(around 100 trillion [r22]), the frequency of activation of biological neurons is limited to around 200 Hz ...", r22 is attached to the count; the 200 Hz clause takes the next marker of the paragraph (r23). One row (candidate 10).
3. **Inherited references and `not_in_source`.** When a reference reaches a sentence only through the "next marker" rule of §3 and that source does not contain the statement, the code is `unsourced`, not `differs`: the article did not itself put that reference on that sentence, so we do not say the source "says otherwise". An inherited reference can still give `differs` of the kinds `contradicts`, `attribution` or `overstated`, where the source does speak to the statement and says something else.
4. **Absence is checked in the source, not in our copy.** The first saved text of one source (r22) lacked the page's opening paragraph, which held the number in question. A `not_in_source` or `unsourced`-by-rule-3 code therefore requires that the saved text is the whole document (a PDF, a full article page), not an excerpt; where only an abstract or a preview could be read, the code is `uncheckable`.
5. **Section names.** All headings named in the task entry exist in this revision. "Speed" is "Theoretical benefits and applications > Speed"; "Brain simulation" and "Commercial brain preservation proposals" sit under "Relevant technologies and techniques", all of whose subsections are in scope; "Emulation timelines and AI risk" sits under "Issues". The "Overview" section is not in the task's list and is out of scope.
6. **The extractor returned 86 candidates**, more generously than §2 defines a statement (it listed several unattributed arguments). The ceiling rule was applied to the list as returned (60 kept); nothing was removed by hand. Reference markers are computed from the text by `select_statements.py`, not taken from the extractor; where one sentence was listed once per fact, the extractor's narrower marker is kept.
7. **Books.** Two cited books (three references: Bostrom, *Superintelligence*, cited twice; Hanson, *The Age of Em*) were not available to us in full text; rows that rest only on them are `uncheckable`.
8. **Main assertion and details (made at reconciliation, after both codings were in).** Eight of the ten disagreements on A were sentences whose main assertion the source supports but which add a detail or a wording the source does not have (for example a cryo-ultramicrotome, "run slower", "whole" simulations). The protocol did not say how to code these. Rule adopted: a row is coded on its main assertion; a detail that is not in the source is recorded in the column `detail_not_in_source` and counted separately, and the row stays `supported`. This is the cautious choice of §5 ("`supported` over `differs`"), and it lowers the count of `differs`; the second coder's stricter codes are published beside ours (`coding/codes_b.csv`, `coding/reconciliation.csv`).
9. **Codes changed after the independent review (2026-12-07, after the page was drafted).** The reviewer (a separate independent check run; records kept in our working repository) found that Deviation 8 was hiding differences: in five rows the part of the sentence that the source does not support is what the row is about, not a side detail (W09, W14, W31, W48, W55). Deviation 8 is therefore narrowed: a row stays `supported` with a flagged detail only when the unsupported part is subordinate to what the row checks; when it is the row's own subject, or changes the claim or its mechanism, the row is `differs`. Under the narrowed rule W24 is also `differs` (`not_in_source`; the row's subject is the cryo-ultramicrotome; Merkle's 1989 report was re-fetched in full for this, since our first copy was cut at 60,000 characters). The reviewer also pointed to W40: both coders recorded the researchers' credit but coded the prize clause as supported; the report does not identify the formal recipient and asked for W44's kind to be `overstated`, not `contradicts`. Seven codes changed from `supported` to `differs`; the counts moved from 39 / 3 / 3 / 7 / 8 to 32 / 10 / 3 / 7 / 8. Stop rule (a) was met before the review (6) and after it (13). All changes with reasons: `coding/review_changes.csv`; our reply to each finding: the check's records in our working repository.
   *Second review (same day; records kept in our working repository).* The narrowed rule had not been applied to three rows whose subject is the unsupported part: W03 (who treats uploading as an important immortality technology), W35 (the project's goal) and W39 (the whole sentence is the inferred plan). They are now `differs` (`overstated`), and W40's kind is `overstated` (the report credits two researchers' work and does not say the company won the prize; it does not settle the formal recipient). Ten codes changed in the two reviews, all from `supported` to `differs`; the counts are 29 / 13 / 3 / 7 / 8. Two cells of coder 1's evidence that described a source wrongly are corrected in `coding/evidence_corrections.csv`; the coders' files are kept as they were.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

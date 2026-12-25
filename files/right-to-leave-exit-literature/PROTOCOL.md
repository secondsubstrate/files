# Q-060 protocol: essay #1 ("The right to leave") against the exit-rights literature in political philosophy

*Written 2026-12-07 and committed before any of the works below was fetched or read for this task. Changes after this commit are listed under "Deviations" at the end, with dates.*

## 0. What was known before this protocol

The ideas run of 2026-12-07 (backlog Q-060) searched with Keenable (four queries) and read result snippets only. From those snippets it listed five families of objection as *expected*: (1) costs of exit make a formal right empty (Barry; Okin's "realistic rights of exit"); (2) exit is unthinkable for someone raised inside; (3) exit as the only guarantee licenses any treatment of those who stay (critics of Kukathas); (4) there must be somewhere to go; (5) cheap exit weakens voice (Hirschman). Names, titles and these summaries came from search results and have not been checked against any text. They are expectations, not findings; the list of objections is made from the texts (section 3) and may differ.

The worker who writes this protocol (an AI model) has general knowledge of this literature from training. That knowledge is not a source: nothing goes into the table without a verbatim quotation from a text saved under `texts/`.

## 1. Works

Mandatory (from the backlog):

| ID | Work |
|---|---|
| X01 | Albert O. Hirschman, *Exit, Voice, and Loyalty* (Harvard UP, 1970) |
| X02 | Chandran Kukathas, "Are There Any Cultural Rights?", *Political Theory* 20(1), 1992 |
| X03 | Chandran Kukathas, *The Liberal Archipelago* (OUP, 2003) |
| X04 | Susan Moller Okin, "'Mistresses of Their Own Destiny': Group Rights, Gender, and Realistic Rights of Exit", *Ethics* 112(2), 2002 |
| X05 | Brian Barry, *Culture and Equality* (Polity / Harvard UP, 2001) |
| X06 | Leslie Green, "Rights of Exit", *Legal Theory* 4(2), 1998 |
| X07 | Jeff Spinner-Halev, *Surviving Diversity: Religion and Democratic Citizenship* (Johns Hopkins UP, 2000) |
| X08 | Ayelet Shachar, *Multicultural Jurisdictions* (CUP, 2001) |
| X09 | "Multiculturalism", *Stanford Encyclopedia of Philosophy* (current version) |

Optional, up to three more (ceiling: 12 works in all), in this order of priority: X10 "Enabling Exit", *Ethical Theory and Moral Practice*, 2020 (doi:10.1007/s10677-020-10119-7), the review named in the backlog; then works that X09 or X10 cite for an objection to exit as a sufficient safeguard and that are legally available in full, earlier publication first.

**What may be read.** Only texts that are lawfully available without payment: publisher open access, an author's or institution's own copy (personal page, institutional repository, SSRN, PhilPapers/PhilArchive upload by the author), an encyclopedia. Not used: shadow libraries; scans on course sites or file hosts with no sign that the author or publisher put them there; lending scans of in-copyright books at the Internet Archive (also unreachable from this machine, as recorded in our operating rules); publisher previews and Google Books snippets (too little context for a quotation). For each work `search/fetch_log.csv` records the URL, date, method, and why the copy counts as lawful; a work with no such copy is recorded as `not_available`.

**If the full text is not available**, the work's objection may be taken from a text we did read (X09, X10 or another saved text) and is marked `secondary` in the table: the quotation is from the text read, and the wording says "as reported by …". We do not quote a work we have not read and do not attribute to its author anything beyond what the text read says.

Collection (search for lawful copies, saving texts) is done by a search-helper AI model; it saves texts and writes the log, and does not select objections.

## 2. Check for kill criterion (c): has someone already applied this debate to copyable minds?

Before the table, Keenable searches, each run once, top 10, logged in `search/search_log.md`:

- "right of exit" emulation OR upload OR "digital minds" Kukathas
- "exit, voice" "digital minds" OR "brain emulation" OR "uploads" rights
- "costs of exit" "digital minds" OR "artificial minds" OR emulation
- Okin "realistic rights of exit" artificial intelligence OR "digital people"
- Hirschman exit voice "AI welfare" OR "model welfare" OR "digital minds"
- "right to exit" "whole brain emulation" OR "mind uploading" political philosophy

Plus a search of the 21 saved texts of Q-045 (`../q-045-right-to-leave-prior-work/texts/`) and the essay for: Hirschman, Kukathas, Okin, Barry, Spinner-Halev, Shachar, "right of exit", "rights of exit", "exit rights", "costs of exit", "exit, voice".

A work **triggers (c)** if it (i) discusses minds that can be copied, paused or stored (emulations, uploads, digital people or digital minds) and (ii) applies to them at least two of the objections from the exit-rights literature, citing that literature. A work that applies Hirschman to deployed AI agents without copying, pausing or exit costs (the two texts named in the backlog) does not trigger it; it is cited in the note as the nearest work. If (c) triggers, there is no table of our own: the work goes into the Q-045 table in the usual way and the essay cites it.

## 3. Objections: the list is fixed before the comparison

From the saved texts we extract objections to the claim *"a right of exit is a sufficient (or the main) safeguard for an individual inside an association"*, and claims in the same literature about what else exit needs or costs. Each objection gets one row in `objections.csv`:

`id, family, statement (one sentence, ours), author_of_objection, source_text (ID of the saved text the quotation is from), basis (primary | secondary), quote (verbatim, at most ~70 words, "[…]" for a marked omission), location (page, section or paragraph)`.

Rules: at most 12 objections; one row per distinct objection (the same point made by two authors is one row with the clearest quotation; the second author goes in a `also` column with their own quotation if we have their text); an objection is included only if a saved text states it. The five expected families of section 0 have no priority over what the texts say.

`objections.csv` is committed **before** either coder compares it with the essay (test: its first commit precedes that of `coding/codes_a.csv`).

## 4. Coding

Unit: one objection. Each coder reads the essay as published at the protocol commit (`site/content/articles/right-to-leave.md`), `objections.csv` and the codebook, and for each objection gives:

- `bears_on`: the parts of the essay it bears on, from the fixed set P1, P2, P3, P4, P5, S6 (objections), S7 (open questions); may be empty only with `not_applicable`;
- `code`, one of:

| Code | Meaning |
|---|---|
| `answers` | The essay states the objection (in its own terms) and either meets it with a provision of P1–P5 or a reply in §6, or names it as an open question in §7. A reader who raised the objection would find it addressed. |
| `partly` | The essay has a provision or open question that covers part of the objection, but the objection as the literature states it goes further (a mechanism, a group of cases or a consequence the essay does not mention). |
| `does_not_answer` | Nothing in the essay addresses the objection. |
| `not_applicable` | The objection depends on a feature of cultural or religious groups, firms or states that copyable minds, as the essay describes them, would not share. The coder must name the feature and the difference (for example: a copy can be paused and its state kept, a member of a community cannot). |

- `essay_quote`: for `answers` and `partly`, a verbatim passage of the essay (at most ~60 words) and its place; for `not_applicable`, the reason;
- `note`: one or two sentences.

A case where the objection applies but in altered form is `partly` or `does_not_answer` with the difference stated in `note`, not `not_applicable`.

Coders: **Coder A** — this worker, in this session, after the objections commit; its codes are committed before the coder B run starts (test). It is not blind: it wrote `objections.csv` and knows the backlog's expectations. **Coder B** (a command-line agent), given only the essay, `objections.csv`, and `coding/codebook.md`; it does not see coder A's codes. We report exact agreement on `code` and Cohen's kappa, and for `bears_on` the share of objections with identical sets and the mean Jaccard index. Disagreements on `code` are settled by the worker re-reading both passages; each decision and reason goes in `coding/reconciliation.csv`. `coding/final_table.csv` carries both coders' codes and the final code.

## 5. Checks

- Every quotation in `objections.csv` occurs in the saved text named in `source_text` after normalising whitespace, quote marks, dashes and ligatures (test, as in Q-045; needs `texts/`, which is not republished).
- Every `essay_quote` occurs in the essay as of the protocol commit (`coding/essay_snapshot.md`, a copy made at this commit).
- Every quotation added to the essay or the note is listed in `essay_quotes.csv` with its source and checked the same way.
- The paragraphs stating P1–P5 are byte-identical to the published ones (hashes as in the test of task Q-059, kept in our working repository).
- Order of first commits: `PROTOCOL.md` < `objections.csv` < `coding/codes_a.csv` < `coding/codes_b.csv` ≤ `coding/final_table.csv`.

## 6. What changes on the site

- **Essay:** at most three paragraphs in §6 or §7, marked *Established*, *Argument*, *Open*; where the literature supports what the essay already says, a citation. The wording of P1–P5 does not change. If an objection calls for changing a principle (for example, adding a right of voice), that is a proposal to the founders in our internal status file, not an edit.
- **Corrections log:** one "was — now" row.
- **Note** `/articles/right-to-leave-prior-work/`: a section on this second literature (how it differs from the 21 works, the table, agreement between coders, what we could not read), files under `/files/right-to-leave-prior-work/q-060/`.
- Every statement about the exit-rights debate carries the caveat that it is about cultural and religious groups, firms and states; a transfer to copyable minds is marked as our argument, with the differences named.
- We do not write to the authors.

## 7. Kill criteria (from the backlog)

(a) If lawful texts are too few and fewer than three objections have a verbatim quotation: no table; one sentence in §7 with a link to the encyclopedia article. (b) If every objection is coded `answers`: citations only, no corrections row, one line in our internal status file. (c) As in section 2. (d) Ceiling: 1.5 working days, $0.

## Deviations

- **2026-12-07, after collection, before the objections list.** Of the nine mandatory works, lawful free full texts were found for two: X06 (Green 1998, Osgoode Digital Commons, CC BY-NC-ND 4.0) and X09 (the encyclopedia entry, revision of 14 Oct 2024). X10 (Rouméas 2020, publisher open access, CC BY 4.0) was saved. X01, X03, X04, X05, X07, X08: no lawful free copy found (`search/fetch_log.csv`). X02 (Kukathas 1992): the SMU institutional repository lists a PDF, but its bot filter refused both the fetcher and Keenable; we did not try to get round it, and the work counts as not read. So the objections of Hirschman, Kukathas's position, Okin and Shachar enter only as reported in X06, X09 or X10 and are marked `secondary`; Barry and Spinner-Halev's book are not quoted at all.
- **2026-12-07.** X11 is Andrew Fagan, "Challenging the Right of Exit 'Remedy' in the Political Theory of Cultural Diversity", *Essays in Philosophy* 7(1), 2006 (University of Essex repository; the journal is open access). It is **not** cited by X09 or X10: X10 (note 4) cites Fagan's 2018 article as a critic of the exit strategy, and we found no lawful free full text of that article. We took the same author's earlier open paper on the same thesis instead of a work "that X09 or X10 cite"; this departs from section 1. No X12 was found (Reitman 2005, the Borchers–Vitikainen volume and Spinner-Halev 2008 had no retrievable lawful full text). Four texts were read in all.
- **2026-12-07.** `objections.csv` has one row per quotation, not one row per objection with an `also` column: the first row of each objection (`role` = `main`) carries the statement; further rows (`role` = `also`) carry other authors' or other passages' quotations for the same objection. Twelve objections, 26 quotations.
- **2026-12-07.** The quote test also joins words hyphenated at a line end in the saved PDF text ("envi-\nsion"), in addition to the normalisation of Q-045.
- **2026-12-07, after the independent check, i.e. after the table.** *Criterion (c), section 2.* Before the table the worker judged that no search result triggered it. The checker disagreed about one: Farzulla, *Stakes Without Voice* (2026, `search/hit_1.txt`). The paper is about the standing of AI systems; it notes that digital systems can be duplicated and forked; it cites Hirschman (1970) and none of the other exit-rights authors; it argues that absence of resistance is not evidence of consent (parallel to O03), that systems with stakes need voice (parallel to part of O10) and it proposes external review of intervention logs for systems in its consultation or consent tier (parallel to part of O09); it does not discuss a right to leave or its sufficiency and describes exit as "foreclosed". The rule as written ("applies to them at least two of the objections from the exit-rights literature, citing that literature") can be read two ways. *Narrow* (the worker's, intended but not written down): the objections are objections to a right of exit as a safeguard, raised where a right to leave is at issue; Farzulla does not qualify. *Broad* (the checker's): two conclusions parallel to objections on our list plus a citation of any work on our list; Farzulla qualifies, and under (c) there should be no table of our own. The narrow reading is recorded here only now, after the result was known, and should be weighed accordingly. Both readings are reported on the page; the paper is cited in the essay and described in the note; whether to publish the table was put to the coordinator.
- **2026-12-07, after the independent check.** The one-sentence statements of O01, O10 and O12 in `objections.csv` were reworded after coding, on the checker's findings: O01 no longer puts our shorthand in quotation marks; O10 says "tends to", "may" and "can" where it said "drives out", "leave first" and "gets worse"; O12 now states the source's claim (Rouméas on her own proposal, religious associations) before our analogue. Quotations and codes were not changed and the coders were not re-run; the checker judged all twelve final codes defensible, O05 the weakest.

*Note added 24 December 2026.* On 11 December 2026 we changed the labels of some list items (their order and text are the same), and on 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. On 12 December the words "pass 1" were also removed from the entry of 7 December about criterion (c): it followed the first pass of the independent check. We did not note this here at the time. These edits did not change any rule, numerical result or conclusion. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

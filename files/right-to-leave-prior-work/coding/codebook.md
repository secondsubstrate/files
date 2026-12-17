# Q-045 codebook (fixed in PROTOCOL.md §4 before coding)

For each work and each question Q1–Q5, assign exactly one code.

| Q | Question | Essay principle |
|---|---|---|
| Q1 | Exit and pause: may a running copyable mind refuse work and/or pause itself, and who may disable that? | P1 |
| Q2 | Deletion and restart: who may delete, pause, store or restart it; who funds a stored mind? | P2 |
| Q3 | Copy consent: who consents to making a copy, and does the original's consent bind the copy? | P3 |
| Q4 | Engineered consent: may a mind's preferences be designed so that it consents? | P4 |
| Q5 | Self-modification: who may change a mind's values, and may an earlier version veto or undo later changes? | P5 |

| Code | Meaning |
|---|---|
| `same` | The work states a norm or mechanism that matches our principle on that question in substance (not necessarily in wording or scope details). |
| `narrower_or_broader` | The work addresses the question and agrees in direction, but its norm is clearly narrower or broader than ours (covers fewer cases, more cases, or only part of the principle). |
| `contradicts` | The work states a norm or mechanism that our principle forbids, or forbids what our principle allows. Only a direct conflict counts; a different emphasis does not. |
| `silent` | The work says nothing normative on that question. |

Rules:
- Every non-`silent` cell needs a verbatim quotation of at most about 60 words, copied exactly (character for character, including punctuation) from the saved text file, one contiguous passage, no "..." inside it, plus its place in the text (section heading, page, article number or paragraph).
- Code what the work proposes or endorses, not what it merely describes, reports from others or raises as a question.
- If a work both agrees and conflicts on one question, code `contradicts` and say in the note what agrees.
- A work about AI systems in general counts for these questions as long as the norm applies to minds that can be copied, paused or stored.

## Reconciliation rule (added after both codings were complete, before reconciliation; 2026-12-07)

R1. A work codes `contradicts` on a question when the work itself endorses an exception that allows what our principle forbids (or forbids what it allows), even if the rest of its norm agrees. A hedge in a statement of common-sense morality, a risk the work describes, or a missing consent condition is not an endorsed exception. Decisions and reasons: `reconciliation.csv`.

## Quotation check in practice (added after review, 2026-12-07)

Coders were asked to copy character for character. The test (`quotes.found`) accepts a quotation if it occurs in the saved text after normalising whitespace and line breaks, curly quotes, dashes, soft hyphens and PDF ligatures, and markdown emphasis; 24 of the 69 non-silent quotations in the final table of the first 21 works needed that normalisation (PDF line breaks, ligatures); with the 22nd work, added on 7 December 2026, the final table has 72 such quotations, and we did not recount how many of the three new ones needed it. A quotation may join two passages of the same text with a marked omission "[…]"; each part must then occur, in order (used three times: C01/P3, C16/P4 for footnotes at a page break, and C34/P3).

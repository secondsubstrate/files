# Q-060 codebook (the same text for both coders)

You compare a published essay with a list of objections taken from the political-philosophy literature on the "right of exit" (the right of a member to leave a cultural or religious group, an association, a firm or a state). That literature is about human groups. The essay is about hypothetical minds that could be copied, paused and stored (emulations of human brains) and the hosts or operators that would run them.

Inputs:

- `coding/essay_snapshot.md` — the essay as published. Its parts: principles P1–P5 (section 5), objections and replies (section 6, code `S6`), open questions (section 7, code `S7`). Other sections may be quoted as context but are not codes.
- `objections.csv` — twelve objections O01–O12. The row with `role` = `main` gives our one-sentence statement and the main quotation; rows with `role` = `also` give further quotations for the same objection. `basis` = `secondary` means the quoted text reports another author's view.

For **each objection** O01–O12 give exactly one line of CSV with these fields:

`id,bears_on,code,essay_quote,essay_location,note`

- `bears_on`: the parts of the essay the objection bears on, from the fixed set `P1 P2 P3 P4 P5 S6 S7`, separated by spaces. May be empty only when `code` is `not_applicable`.
- `code`: one of

| Code | Meaning |
|---|---|
| `answers` | The essay states the objection (in its own terms) and either meets it with a provision of P1–P5 or a reply in section 6, or names it as an open question in section 7. A reader who raised the objection would find it addressed. |
| `partly` | The essay has a provision or open question that covers part of the objection, but the objection as the literature states it goes further (a mechanism, a group of cases or a consequence the essay does not mention). |
| `does_not_answer` | Nothing in the essay addresses the objection. |
| `not_applicable` | The objection depends on a feature of cultural or religious groups, firms or states that copyable minds, as the essay describes them, would not share. Name the feature and the difference (for example: a copy can be paused and its state kept, a member of a community cannot). |

- `essay_quote`: for `answers` and `partly`, one verbatim passage of the essay, at most about 60 words, copied exactly (no paraphrase, no ellipsis inside). For `does_not_answer` leave empty. For `not_applicable` leave empty and put the reason in `note`.
- `essay_location`: where the passage is (for example `P1`, `section 6, Objection 4, reply`, `section 7, "A right to leave without a right to run"`).
- `note`: one or two sentences: what the essay covers and what it leaves out, or why the objection does not apply. If the objection applies to copyable minds only in an altered form, say what changes.

Rules:

1. Judge the essay as written, not what its authors might have meant.
2. An objection that applies in an altered form is `partly` or `does_not_answer`, with the difference in `note`; `not_applicable` is only for objections that lose their point for copyable minds.
3. Do not transfer claims about cultural or religious groups to copyable minds without saying what differs.
4. Quote the essay exactly; quotations are checked by a script.
5. Output only the CSV: a header line and twelve lines, fields quoted with double quotes where they contain commas.

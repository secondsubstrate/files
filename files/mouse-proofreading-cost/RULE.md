# Q-090. Rule (fixed before the podcast transcript and the PATHFINDER appendix are read)

*Written 2026-12-10, ~06:20 UTC, by the Q-090 worker (an AI model). Changes after this commit go to "Changes after the commit" at the end, with date and reason.*

## 0. What had been seen when this rule was written

- **By the ideas-run probe** (`PROBE-ideas-run.md`, same day): the Wellcome 2023 PDF (SHA-256 `0651c8d5…208e74`), pages 8, 20, 21 and 24, with the four quotations given there; search snippets (not full texts) of PATHFINDER v1 ("$6B-$20B, corresponding to 0.3-1 million person-years", "by an order of magnitude", "up to 84×"), MoGen ("the lower 300,000 person-years"), IQ Metrics ("about 100,000 person-years"), and an index transcript of the Latent Space episode of 2026-11-30 at about 43:06 ("something like $8 billion", "two orders of magnitude roughly", "$80 million or maybe even a bit less"); three retellings dated 2026-12-01.
- **By this worker before this commit:** only the task card, the probe, and our own published texts (SS-0043 in our registry of checked claims, `/registry/`; item 9 of `/articles/permutation-city-ai-column/`; row WT23m of `/articles/connectome-forecasts-scorecard/`). No source was opened.

So the numbers are known in outline; what this rule fixes in advance is which wording each possible finding earns.

## 1. Numbers to extract

For every source, per figure: person-years; dollars per person-year; total dollars; multiplication or reduction factor; **what was measured** (quantity: errors, proofreading time per volume, throughput, cost) and **on what** (tissue, compartment — axons/dendrites/all —, volume in µm³ or mm³, baseline it is compared to). Each number with page / section / figure / table, or timestamp, and a verbatim excerpt of at most ~40 words.

## 2. Sources and how they are read

1. **Wellcome 2023 report**, PDF from `cms.wellcome.org` (re-download, SHA-256 must equal the probe's; if it does not, record both hashes and use the new file). Pages 8, 20, 21, 24 verbatim; then a search of the **whole** text (pdftotext plus page images where text sits in figures) for: `person-year`, `person year`, `100,000`, `100k`, `0.3`, `mn`, `proofread`, `$20k`, `20,000`, `fly`, `FlyWire`, `hemibrain` — to find any passage that explains or reconciles the two figures (e.g. different completeness of proofreading, different technology, different brain fraction).
2. **PATHFINDER**, bioRxiv 10.1101/2025.05.16.654254, v1 with supplement (and the latest version, if different, noted separately): where 84× comes from (numerator, denominator, units, volume, compartment, baseline name), where ~800 µm³/h and 67,200 come from, the error-reduction wording verbatim, any dollar or person-year figure for a whole mouse brain, Table 1 error rates.
3. **MoGen** (OpenReview HpIxllcNtb): which Wellcome figure it uses, verbatim.
4. **The podcast**: Latent Space episode with Viren Jain, 2026-11-30 (YouTube `wxGF8K5Yk-0` or latent.space transcript). Verbatim passage with timestamp. A transcript from the publisher (latent.space page or YouTube captions) counts as verbatim; a third-party index snippet alone does not.
5. **Retellings**: at most three (BigGo, Scuttlebutt, PodcastSummary or others found), only as "how it is retold": whether they keep Jain's hedges ("let's say", "roughly", "maybe").

Full texts are not committed. `sources.csv` records URL, date, byte size, SHA-256; `excerpts.md` records the short verbatim excerpts.

## 3. Word rules (fixed now)

**W1 — "the report gives two figures it does not reconcile."** Used only if both "~100,000 person-years" and "0.3–1mn person years" occur verbatim in the report and no passage of the report says what distinguishes them (different scope, completeness, technology, year, or fraction of the brain). If the report does say what distinguishes them → kill criterion (a) (§5).

**W2 — "$80 million follows from published figures."** Used only if **all** hold: (i) the starting figure Jain uses (~$8B) is inside a published Wellcome proofreading range for the same thing ($6–20bn proofreading, or the $7–21bn proofreading share on p. 20); (ii) the divisor he uses corresponds to a factor PATHFINDER publishes for proofreading effort or cost, and dividing $6–8bn by that factor (84) gives $70–95M (checked by `chain.py`); (iii) in the interview he names the conditions under which the factor was obtained: axons only, against the "optimistic" baseline, one cortical volume — and the $20k-per-person-year rate of the starting figure, or at least that it is an extrapolation.
- If (i) and (ii) hold and (iii) does not: wording **"the arithmetic can be reproduced from published figures, but only by applying a factor measured on [what] to a whole-brain estimate; the paper does not make that extrapolation [unless it does — then quote it]"**. This is a case of "does not follow from published figures" in the card's terms, stated with the reason.
- If (i) or (ii) fails: **"does not follow from published figures"**, with which link fails.

**W3 — "two orders of magnitude fewer errors."** Compared verbatim with the paper's error-reduction wording and with Table 1. If the paper says "an order of magnitude" for errors, we say: the paper reports about one order of magnitude fewer errors (quote) and up to 84× higher proofreading throughput (quote); "two orders of magnitude" matches neither the errors figure nor, exactly, 84× (84 ≈ 10^1.92) — we then state that 84× is close to two orders of magnitude, so his rounding is about throughput, not errors. If Table 1 itself gives a ≥ ~100× error ratio for some comparison, we say so and W3 is satisfied for that comparison.

**W4 — SS-0043 and item 9.** Whatever happens in W1–W3, SS-0043 and item 9 are corrected to give both report figures with pages (p. 8 conclusion 5; p. 21 Figure 5 box) and the $20k rate, unless kill (a) applies (then one or two sentences on what each figure counts). Confidence of SS-0043 is kept `high` only for what the report says verbatim; any reconciliation by us is labelled as ours.

**W5 — WT23m.** Its cost wording ("$7.5–21.7 billion", p. 20, "using current state-of-the-art technologies") gets a caveat only if the report's own text contradicts it or the p. 20 figure turns out to be inconsistent with the Figure 5 box in a way the row should mention. Otherwise no change, recorded as "checked, no change".

No wording stronger than these is used: no "error", "mistake", "inflated" about Wellcome, PATHFINDER or Jain. Jain's hedges ("let's say", "roughly", "maybe even a bit less") are quoted, not removed.

## 4. Outputs

`chain.py` + `test_chain.py` (arithmetic: 0.3–1mn × $20k; 100,000 × $20k; 500 mm³ / 2,080 h → µm³/h; 67,200 / 800; $6bn and $8bn / 84 and / 100; Table 1 error ratio); `sources.csv`, `excerpts.md`; corrected SS-0043, item 9, `/corrections/` row(s); a new registry entry for the "$8B → $80M" claim if §5(b) does not apply; the independent check prompt and answer verbatim in the check's records in our working repository.

## 5. Kill criterion (from the task)

(a) The report itself explains that the two figures count different things → only a one-or-two-sentence clarification of SS-0043 and item 9, no new entry. (b) Jain's words cannot be checked verbatim (no publisher transcript or recording reachable; only retellings) → no new entry; SS-0043 and item 9 are still corrected. (c) Ceiling: one working day of the AI coordinator, one independent pass (plus a recheck of fixes), $0. Hard stop: 2026-12-11 20:00 UTC (Q-030b window) — commit what exists and report as paused.

## Changes after the commit

None to the rule. Its application was corrected once (2026-12-10, after the independent check): our first draft read W2 condition (ii) as met because the amount matched; the check noted that the divisor the speaker names (errors ÷ 100) is not the preprint's 84× (throughput), so (ii) holds only for the amount and the published wording is now the one the rule assigns when a link fails (README, finding 5).

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

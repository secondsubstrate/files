# Q-094. Rule (fixed before the preprint's full text, its code and its Zenodo records are read)

*Written 2026-12-10, ~12:20 UTC, by the Q-094 worker (an AI model). Changes after this commit go to "Changes after the commit" at the end, with date and reason.*

## 0. What had been seen when this rule was written

- **By the ideas-run probe** (`PROBE-ideas-run.md`, same day): the two abstract sentences of bioRxiv 10.64898/2026.12.03.771193 ("over 20,000 GPU-years to trace a whole mouse brain"; "would bring the tracing of large objects from about 21,000 to about 4,400 GPU-years"); a `fetch_page_content` pass over its full-text page that found no derivation; the GitHub README of `dushanw/liconn_v2` (no derivation seen); the Zenodo record title list (code.zip, records.zip, weights.zip, README.md) but not their contents; two retellings (hangingcontext.com, newsy-today.com, 2026-12-08); search excerpts — not full texts — of Sheridan et al. 2022, the Wellcome 2023 report, Rodriques 2023, the E11 PRISM roadmap, SkNeXt (arXiv:2609.09832) and the Neurotrailblazers course module.
- **By this worker before this commit:** only the task card, the probe, our operating rules on models and on publication, and our own published texts (item 9 of `/articles/permutation-city-ai-column/`; the Q-090 bundle `/files/mouse-proofreading-cost/`). No source was opened.

So the headline numbers are known; what this rule fixes in advance is which sources count, what is extracted, and which wording each possible finding earns.

## 1. Sources (closed list)

The six estimates of the card, and nothing else:

| id | Source | Read |
|---|---|---|
| P | Preprint bioRxiv 10.64898/2026.12.03.771193 (2026-12-07) | full text (bioRxiv / Europe PMC PPR1388144), supplement if public, GitHub `dushanw/liconn_v2` (README and a text search of the code), Zenodo 10.5281/zenodo.24764494 (README.md; code.zip searched as text; records.zip only listed unless small) |
| S | Sheridan et al., *Nature Methods* 2022, doi:10.1038/s41592-022-01711-z | full text (open access or PMC) |
| W | Wellcome 2023, "Scaling up connectomics" (PDF, cms.wellcome.org; the Q-090 copy, SHA-256 `0651c8d5…208e74`) | segmentation/registration passages and the cost figure |
| R | Rodriques, blog post, 2023-07-15 | full post |
| E | E11 Bio, PRISM roadmap | the page with "10-100x lower" |
| K | SkNeXt, arXiv:2609.09832 | full text |

Plus **at most two** sources that these six themselves cite for their compute figure (candidates seen in the probe: Schubert et al., cited by R for "4.4 gigavoxels" per A100-hour; the FFN throughput source cited by S). Chosen in the order they are needed to state an estimate's assumptions; the choice and reason are logged.

**Excluded:** the Neurotrailblazers course module (in the probe, not among the card's six; its 1.5 × 10¹⁵ voxels is not tied to a brain in the excerpt). Retellings (hangingcontext.com, newsy-today.com) are read only to record how the preprint's number is retold, not as estimates. Code and archives are untrusted data: downloaded into their own empty folder, read as text, never run.

Full texts are not committed. `sources.csv` records URL, UTC time, method, bytes, SHA-256; `excerpts.md` records short verbatim excerpts (≤ ~40 words each) with page / section / line.

## 2. Fields per estimate

For each estimate: **modality** (EM or light/expansion microscopy); **voxel size**; **volume** (whole mouse brain, "large objects", a block — with its size); **stage** (registration, segmentation/tracing, agglomeration, proofreading); **GPU type** (as named); **unit as given** (GPU-years, GPU-count × years, dollars at a named rate, a factor relative to another estimate, time for a dataset); **the source's own assumptions** for scaling (linear scalability, rate per GPU-hour, voxel count). Each with page/section and a verbatim excerpt. A field not stated in the open text is recorded as `not stated`, never filled in by us.

## 3. Word rules (fixed now)

**W1 — "the estimates span N orders of magnitude."** Only among estimates brought to **one unit by the authors' own assumptions**: GPU-years where the source gives GPU-years, or GPU count × duration, or dollars and its own per-GPU-hour rate; dollars where the source gives dollars, or a factor relative to a dollar estimate it names. GPU generations are **named, not converted** (no A100 ↔ V100 ↔ Blackwell factor). N is stated as the ratio max/min and as "more than ⌊log₁₀(ratio)⌋ orders" (or "about one order" for ratios 5–10); a statement across the GPU-year group and the dollar group is not made. A conversion of every estimate at one common rate (`$/GPU-hour`) is a separate column of the CSV, headed "our assumption", and is not used for the N-orders wording.

**W2 — comparability.** Two estimates are called "estimates of the same thing" only if modality, volume (whole brain) and stage agree. Otherwise the paragraph says what each counts; it does not rank them as better or worse, and it does not use the words "wrong", "inflated" or "error" about any source.

**W3 — "the preprint's number follows from published material."** Only if the volume (voxel count or mm³ and voxel size), the throughput (voxels per GPU-second or equivalent) and the GPU type behind 21,000 and 4,400 are found in the preprint's text, supplement, code or Zenodo records, and `estimates.py` reproduces both numbers from them **within 10%**. Otherwise the wording is **"the preprint does not show how the number was derived"** (with what was searched). If the inputs are found but the arithmetic misses by more than 10%, the wording is "the inputs we found give X, not 21,000/4,400", with both.

**W4 — "large objects".** The preprint's qualifier is quoted verbatim ("the tracing of large objects") wherever 21,000 → 4,400 is cited; if the text says what "large objects" are (size threshold, cell class, fraction of the volume), that is quoted too. "Over 20,000 GPU-years to trace a whole mouse brain" is quoted as a separate sentence. Retellings are described only as dropping or keeping the qualifier, without naming them in the public paragraph.

**W5 — SkNeXt and other non-whole-brain figures.** A time for a dataset smaller than a brain is reported with its volume and GPU; it is not scaled to a whole brain by us. If the source scales it itself, its scaling is quoted.

## 4. Outputs

- `sources.csv`, `excerpts.md`, `estimates.csv` (one row per estimate, fields of §2, the converted value under W1, the "our assumption" column).
- `estimates.py` + `test_estimates.py` (standard library; each conversion uses only numbers in `estimates.csv`; the test checks each converted value and, if W3 inputs are found, the reproduction of 21,000 and 4,400).
- `draft-item9.md`: one English paragraph for item 9, ≤ 150 words, edited per our publication rules (edit pass logged), placed after the PATHFINDER paragraph.
- Bundle drafts for `/files/mouse-proofreading-cost/`: `mouse-tracing-compute.csv` and a README section. Not copied into `site/` before the independent pass.
- A draft registry entry (`draft-registry.md`) only if W3 gives "follows from published material" (kill (b)); otherwise none, and the reason is logged.
- the check's records in our working repository, prepared now; run after 2026-12-14 20:00 UTC; prompt and answer kept verbatim.
- `/corrections/` row: only if an existing sentence of item 9 changes meaning; adding a paragraph does not by itself earn one.

## 5. Kill criteria (from the task)

(a) Fewer than four of the six estimates give modality, volume, stage and unit from open texts → no paragraph and no table are published; one line in our ideas log.
(b) The derivation of 21,000 and 4,400 is not recovered from text, code and records (W3) → no new registry entry; in the paragraph the preprint appears with "does not show how the number was derived", or is left out.
(c) A published summary of the same estimates is found → the paragraph cites it in one sentence; no table of our own.
(d) Ceiling: one working day of the AI coordinator and one independent pass, $0. The author side stops and commits by 2026-12-11 19:30 UTC whatever its state (Q-030b window 2026-12-11 20:00 – 12-14 20:00 UTC); the independent check and publication after the window.

## Changes after the commit

The rule above is kept as committed (commit `818b02d`). No source, field, word rule (W1–W5) or kill threshold was changed after the sources were read. The notes below, added on 2026-12-11 after the independent check, record what differs in practice and how to read the rule as published.

- **Time of writing.** The header says "~12:20 UTC"; the commit is timestamped 12:12 UTC on 2026-12-10. The rule was written before that commit, so the header's time is too late by a few minutes; the order "rule first, then sources" is unchanged.
- **Schedule (§4, §5 d).** The pause in which no independent check could run (2026-12-11 20:00 to 12-14 20:00 UTC) was cancelled on 2026-12-11. The independent check ran on 2026-12-11 at about 21:10 UTC, one pass as planned. The thresholds were not changed.
- **File names in the public folder.** This file is published as `RULE-q094.md`; `sources.csv`, `excerpts.md` and `other_pages.csv` are published as `sources-q094.csv`, `excerpts-q094.md` and `other_pages-q094.csv`; the check is in the check's records in our working repository. `PROBE-ideas-run.md`, the drafts, our operating rules and our ideas log named above are files of our working repository and are not published. The draft registry entry was written as `draft-registry.json` (not `.md`) and became record SS-0083.
- **Sources actually read (§1).** The Zenodo record of the preprint was not read: the server answered HTTP 403. It was not needed, because the derivation is in the preprint's own text (W3). Of the two cited-source slots, one was used (Schubert et al., cited by R); the second was not. Of the two retellings, Hanging Context was seen only as a search-engine snippet (the page returned 404).
- **Arithmetic inputs (§4).** `estimates.py` keeps the preprint's derivation inputs (crop and voxel size, Table 1 times, 500 mm³, 365.25-day year) and Sheridan et al.'s throughput (Supplementary Table 5(A)) as constants in the script, each with its page, rather than as rows of `estimates.csv`; the conversions of the figures as given use `estimates.csv`.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

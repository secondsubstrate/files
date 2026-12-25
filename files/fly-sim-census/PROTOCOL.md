# Protocol: census of fly-connectome simulation preprints, Sept–Dec 2026, and reproduction attempts

*Task Q-026 (in our task queue). Written 2026-12-06, before any reproduction run and before the candidate list was screened. The git commit that adds this file is the timestamp. Changes after that commit are listed at the end with a date and a reason.*

## 1. Sources and window

- **Servers searched:** arXiv (API, title/abstract queries), bioRxiv (web search restricted to biorxiv.org, then the bioRxiv details API for each DOI), Zenodo (REST API, records search), preprints.org (web search).
- **Window:** the first public version is dated 1 September 2026 – 15 December 2026. The census is run on 6 December 2026, so the table is "status as of" its run date; works posted after that date are not in it.
- **Starting list** (from the ideas run of 2026-12-06) is screened by the same rules as everything else; it is not included automatically.

## 2. Inclusion rule

A work is a **row** if all three hold:

1. **Fly connectome.** The model's wiring is taken from a synapse-resolution *Drosophila* connectome (adult or larva: FlyWire, hemibrain, MaleCNS, BANC, MANC, FANC, larval CNS, or a subset of one of them), not hand-built from the literature.
2. **Dynamic simulation.** Neurons have a state that evolves in time (spiking, rate, conductance-based, trained recurrent networks with connectome wiring). Static graph analyses, random walks, spectral analyses and single feed-forward projections are excluded.
3. **Claim about the fly.** The work states a result about what a fly circuit or nervous system does or could do (a function, a behaviour, a response to lesion or perturbation), or about whether the measured wiring matters for such a function.

Works that run fly-connectome dynamics only as an engine for a non-biological purpose — games, demos, computer-vision or optimisation benchmarks, hardware, robots, watermarking, language-model agents — with no claim about the fly are **counted, not listed as rows** ("applications and demos"). Software or data records that accompany a paper are merged into that paper's row. Multiple versions of one work are one row (earliest version date). Non-fly organisms are excluded. A work whose first public version predates the window (for example, a journal paper of an earlier preprint) is excluded and named in the exclusions list with its earlier date.

Borderline cases are decided by the text of the abstract or record description; the reason is written in the `inclusion_note` column.

## 3. Row fields

Every field is read from the primary source (abstract page, full text where open, the code repository). Fields not stated in the abstract or record are coded from the full text when it is openly available; otherwise as `not stated`, which is not the same as `no`.

| Field | Coding |
|---|---|
| `claim_quote` | One verbatim sentence from the abstract or record description carrying the main claim about the fly. |
| `connectome` | Dataset and version, as stated. |
| `model` | Neuron model class (LIF, rate, conductance, trained RNN, …) and whether parameters are taken from a published model or tuned. |
| `code_url`, `code_license`, `code_commit` | Public code link; licence from the repository; commit or release we read (latest at census time). |
| `data` | Whether simulation outputs or derived data are deposited. |
| `shuffled_control` | `none` / the null model named (degree-preserving rewiring, weight shuffle, etc.). |
| `live_fly_comparison` | `none` / what experimental data the model is compared with (published recordings, behaviour, the authors' own experiment). |
| `preregistration` | `yes` (with link) / `no` / `not stated`. |
| `n_authors` | Count from the record. |
| `peer_review` | `preprint` / journal name if published. |

## 4. Reproduction

**Selection rule (fixed before looking at any results):** order included rows by first-version date, oldest first. Walk the list and take the **first five** rows that satisfy all of:

- (a) public code under a licence that permits running it (OSI or Creative Commons);
- (b) the paper or README names a command, notebook or script that regenerates a specific numeric result;
- (c) nothing in the paper or README says the run needs a GPU cluster or more than 8 hours on a single machine; the run uses only public data.

Rows skipped by the walk are logged with the criterion that failed.

**Target number:** for each selected work, the first number in the abstract (or, if that number is not one the code claims to regenerate, the first that is). Fixed in `repro/<id>/TARGET.md` before the run.

**Machine:** Apple M1 Max, 10 CPU cores, 64 GB RAM, macOS, no CUDA. GPU-only code may be run on CPU if the code supports it. No paid compute.

**Budget:** 8 hours of wall-clock compute per work, including environment setup; the clock is logged.

**Outcomes:**

- `reproduced` — the number matches within the uncertainty the authors report (seed range, CI); if none is reported, within 5 % relative.
- `reproduced with differences` — the run completes and the number differs beyond that tolerance, or only part of the result can be regenerated (the part is named).
- `did not run` — the code fails to run to the target within 8 hours; the reason is recorded.

Each attempt keeps: the environment (`pip freeze` or lock file), the exact commands, the log, the commit of the authors' code, and the numbers. We do not patch the authors' code beyond what is needed to run on our machine (paths, device selection, dependency pins); every patch is listed.

**Kill rule (from the backlog):** if none of the first five eligible works runs within 8 hours each, the table is published without reproductions and says so; no second round.

## 5. Page

The page shows the fields and the run outcomes only — no grades of the authors or of the work. A successful reproduction is reported as a success. We do not contact authors; the page says so and invites corrections.

## Changes after the commit

**2026-12-06, amendment A1 (after screening began, before the reproduction walk and before any run).**

1. *Rule 3, clarified.* Screening found a large class of works whose result is about a fly-connectome model itself: how well it predicts recorded fly experiments, or whether its conclusions survive other modelling choices, other reconstructions or other tests. The original wording ("what a fly circuit does or could do, or whether the measured wiring matters") did not say where these belong. They are rows. Each row gets a `claim_type`: `fly` (a result about a fly circuit or behaviour, or a prediction for the fly), `wiring` (does the measured wiring matter for a function, against a null), `model-check` (agreement of a fly-connectome model with fly data, or robustness of its conclusions). Works with no result about the fly or its models — simulators, hardware, mathematical formalisms on a connectome-derived system, uses of the connectome as an engine for non-biological tasks — stay counters (`app` or `excluded: engineering/method`).
2. *Coding source.* About 80 works passed screening, too many to read in full within the task's limit. Fields are coded from the abstract or record description, the arXiv comment, the repository README, and the full text where we opened it for code, data or preregistration statements; the column `coded_from` says which. `not stated` means not found in those sources.
3. *Claim quote.* Where a record has no description, the quote is the title (`claim_source = title`).
4. *Reproduction walk.* "Public code" means code we can download today; a repository promised "upon publication" does not count.

**2026-12-07, amendment A2 (after the five runs, following the independent check).** (1) *First public date* is the earliest version in a record's Zenodo version family, or the earliest record of the same work on any searched server; a row whose earliest version predates the window is excluded (C56). (2) *Row identifiers* are fixed at the first build; C56 is retired and works found later are numbered from C72. (3) *Claim quotes*: where a record's description states no result, the quote may come from the manuscript abstract or README in the work's own repository (`claim_source` says which); the record title is used only when neither has a claim-bearing sentence. (4) *First-public dates* do not count GitHub-only releases or conference abstracts, which we did not search. (5) *Preregistration* now counts predictions or protocols the authors say they fixed in advance, whether or not registered with a third party. (6) Records found by the independent check, including four on Research Square (not one of the servers searched; one of them is a later manuscript of an existing row), are added to the screening table and marked as found by the check. The reproduction walk was not rerun; `repro/WALK.md` records how the corrected dates would have changed it.

*Note added 24 December 2026.* On 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

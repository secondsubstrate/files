# Q-106: inclusion rule and wording rule (fixed before the table was compiled)

The rule was committed to our repository on 12 December 2026, before `table.csv` was compiled. This English edition was written later, with the table.

**Caveat.** Before the rule was committed, the numbers of the five sources named in the task, and Collins et al.'s figures, had been seen in search snippets. The rule closes the list of sources and fixes the columns; it cannot hide numbers already seen.

## Question

What, according to published estimates, would have to be kept to hold a human emulation paused, how large is it, and what does storing it cost, at the price the source itself names.

## Sources (closed list)

Five sources named in the task:

1. AI Impacts, "Cost of human-level information storage".
2. Sandberg and Bostrom 2008, *Whole Brain Emulation: A Roadmap*, Table 8 (memory needed to run the emulation, by level of detail).
3. Binder, "Will whole brain emulation matter for the AI transition?" (defensesindepth.bio, 25 April 2026).
4. Zanichelli et al., *State of Brain Emulation Report 2025* (arXiv:2510.15745 and the report's site materials).
5. Bostrom and Shulman, *Propositions Concerning Digital Minds and Society* (v1.21).

At most three more, named by these sources or by the novelty search (`search_log.md`):

6. Collins et al. 2025, *Cell Reports Methods*.
7. Hanson, *The Age of Em*: only the author's chapter summaries at ageofem.com (we do not have the book); qualitative statements, one row without a volume.

No other sources enter the table. Sandberg 2013 ("Feasibility of whole brain emulation") is not included: we found no open text.

## What we extract from each estimate

- what is stored: memory content (the information the brain stores); model state for running the emulation (by level of detail); structured connectome or synapse state; raw scan (compressed or not); full state of an AI system;
- volume and unit as given; conversion to TB by script;
- price and rate named by the source itself, and the price year (if any);
- running cost named by the source (if any), and the share of storage in it only if the source names that share;
- a verbatim quotation (up to about 50 words) and its place.

An estimate enters the table if the open text of the source gives both the volume and what is stored. Where there is no volume (Hanson; Bostrom and Shulman), the row says so and nothing is converted.

## Our assumption

A separate column, "yearly cost at our assumption": one published cloud archive price (tariff, source, date read) times the volume. Marked as our assumption and kept apart from the sources' prices; retrieval, extra copies and migration to new media are not counted, and we say so.

## Wording rule

- "Estimates differ by N orders of magnitude" only together with the fact that they store different things.
- We do not write "a pause is cheap" or "a pause is expensive"; we write which assumption (what must be kept) it depends on.
- We do not estimate the cost of a restart beyond the running cost a source names.
- Figures a source calls approximate ("roughly", "on the order of") keep that qualifier.
- A difference between versions of one source (SOBE: "1–1.4" and "2–2.8" zettabytes) is recorded as found, without choosing.
- The essay's principles P1–P5 do not change.

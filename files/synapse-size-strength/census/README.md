# Q-087. How many synapses carry both an electron-microscopic size and a physiological strength?

A census of published studies (task Q-087 in our task queue). No measurements, no computation beyond counting.

- `RULE.md` — inclusion rule, committed before any study was coded (commit df509a0); changes made while coding at the end.
- `sources.csv`, `sources/*.xml` — PubMed records (title, authors, abstract) of all 36 candidates, saved by `fetch_sources.py` (SHA-256 in `sources.csv`); `sources/holderith2012_fulltext.xml` and `sources/chen2024_fulltext.pdf` (CC BY) — open full texts saved whole (`fetch_fulltext.py`, `fulltext_log.csv`).
- `census.csv` — included (11) and disputed (8) studies, with the sentence each number rests on (`evidence`); `excluded.csv` — 18 excluded candidates with the rule and reason.
- `count.py` → `results/counts.json`, `results/counts.md`; `test_q087.py` (`python3 -m unittest test_q087`).
- `search_log.md` — searches and texts read; `helper_report.md` — verbatim report of the search helper (a search-helper AI model).
- `other_pages.csv` — our other pages and drafts that name the objects, coded by the Q-057 codebook.
- Reader text (moved from our drafts on 2026-12-09 after publication): `draft.md` (section for the Q-078 page, correction line, registry note, result objects).

Run: `python3 count.py` (standard library only; reads `census.csv`).

Main numbers (`results/counts.md`, after the independent check and re-check): 14 included studies, about 164 synapses in the 10 that give a number; 9 disputed; 17 excluded. A size against the strength of transmission in freshly cut mammalian tissue: 2 studies (Holler et al. 2021, Holderith et al. 2012), 30 synapses; none in a living animal. Open paired values: Holler et al. and Zito et al. 2009 (nine spines). Sensitivity row (RULE §5, `sensitivity.py`, `results/sensitivity.json`): on Zito's nine spines the leave-one-out log error SD is 0.70 (0.82 with the other reading of the table's columns), against 0.71 for Holler; rank correlation of area and current −0.15 (+0.11).

On the site (`/files/synapse-size-strength/census/`): the saved PubMed records, full texts and the Zito table excerpt are not republished; `sensitivity.py` needs `sources/followup2/zito2009_tableS1.txt` from the repository, and its nine pairs are printed in `results/sensitivity.json`.

Models: census, code and text — an AI model; search helper — a search-helper AI model (medium); independent check — the independent check, one pass and one re-check (records kept in our working repository).

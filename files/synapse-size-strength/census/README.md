# Q-087. How many synapses carry both an electron-microscopic size and a physiological strength?

A census of published studies (task Q-087 in our task queue). No measurements, no computation beyond counting.

- `RULE.md` — inclusion rule, committed before any study was coded (commit df509a0); changes made while coding at the end.
- `sources.csv` lists 39 PubMed records. `fulltext_log.csv` lists the full texts we saved. This download omits the source texts, `fetch_sources.py`, `fetch_fulltext.py`, `helper_report.md` and `draft.md`.
- `census.csv` — included (14) and disputed (9) studies, with the sentence each number rests on (`evidence`); `excluded.csv` — 17 excluded candidates with the rule and reason.
- `count.py` → `results/counts.json`, `results/counts.md`; `test_q087.py` (`python3 -m unittest test_q087`).
- `search_log.md` — searches and texts read.
- `other_pages.csv` — our other pages and drafts that name the objects, coded by the Q-057 codebook.

Run: `python3 count.py` (standard library only; reads `census.csv`).

Main numbers (`results/counts.md`, after the independent check and re-check): 14 included studies, about 164 synapses in the 10 that give a number; 9 disputed; 17 excluded. A size against the strength of transmission in freshly cut mammalian tissue: 2 studies (Holler et al. 2021, Holderith et al. 2012), 30 synapses; none in a living animal. Open paired values: Holler et al. and Zito et al. 2009 (nine spines). Sensitivity row (RULE §5, `sensitivity.py`, `results/sensitivity.json`): on Zito's nine spines the leave-one-out log error SD is 0.70 (0.82 with the other reading of the table's columns), against 0.71 for Holler; rank correlation of area and current −0.15 (+0.11).

On the site (`/files/synapse-size-strength/census/`): the saved PubMed records, full texts and the Zito table excerpt are not republished; `sensitivity.py` needs `sources/followup2/zito2009_tableS1.txt` from the repository, and its nine pairs are printed in `results/sensitivity.json`.

Models: census, code and text — an AI model; search helper — a search-helper AI model (medium); independent check — the independent check, one pass and one re-check (records kept in our working repository).

## Note (2 January 2027)

The list of files gave the counts of the first version (11, 8, 18 and 36). It now gives those of the tables (14, 9, 17 and 39) and names the files this download omits. No code, data file, result or conclusion changed.

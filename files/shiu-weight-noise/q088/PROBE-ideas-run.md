# Q-088 — probe of the ideas run (2026-12-09, run 11)

Made by the ideas-run worker (an AI model) before the task was written, to check that the question can be answered from files already in the repository. **These numbers have been seen.** The task's protocol must say so and must not choose its rows, baselines or wording after them beyond what is written here.

## What was read

- `/files/shiu-weight-noise/results/by_type.csv` — MN9 spike counts of every screened type in the Q-032 reference run and in each of the 22 noise draws (arms A, B, C, F, H; `PROTOCOL.md` of Q-080 defines them: A — one lognormal error per connection, σ 0.7132 (Holler et al. 2021); B — one error per synapse, averaged; C — no weight noise, rerun only; F — σ 1.1231 (FlyWire counts, Q-082); H — σ 0.8921 (hemibrain counts, Q-082)).
- `/files/shiu-screen-overlap/results/overlap_by_type.csv` — the 106 labels (14 positives) as used by Q-083.
- `/files/shiu-screen-overlap/results/metrics.csv`, `/files/shiu-screen-signed-overlap/results/metrics.csv` — fixed AP and AUROC of the model and of the geometric baselines on the 106 types.

Script: `probe_ideas_run.py` (standard library only), output: `probe_ideas_run.out`. Point values only — no bootstrap, no verdict rule.

## What came out

- Q-083's fixed scores (primary set): model AP 0.722 / AUROC 0.849; P2 0.423 / 0.694; O_frac_5 0.273 / 0.778; O_gauss_5 0.334 / 0.820; S_frac_5 (signed overlap, post hoc in Q-083c) 0.549 / 0.760.
- Q-080's reference run scored by its own spike counts: AP 0.728 / AUROC 0.851 — close to, **not equal to**, Q-083's model score (Q-083 used Q-032's `model` column). The task's gate is to settle which model score the per-draw rows use and to reproduce Q-083's model row from it.
- Per draw, AP 0.58–0.75 and AUROC 0.75–0.85. In arm A (8 draws) the model's AUROC is below O_gauss_5's 0.820 in 6 draws, below O_frac_5's 0.778 in 2, below S_frac_5's 0.760 in 1; arms F and H: below O_gauss_5 in 2 of 4 each. AP stays above every geometric baseline's AP in all 22 draws (lowest 0.582 against S_frac_5's 0.549). Arms B and C: no draw below any baseline.

## Reading (for the task, not for the page)

Q-083b's published verdict is rule 3: the model ranks the screen better than overlap (O_frac_5) by AP (+0.45, +0.19 to +0.61) and is not distinguishable from it by AUROC (+0.07, −0.05 to +0.18). In these point values the AP advantage looks robust to weight noise of the published size, and under noise the model's AUROC falls to or below that of the overlap scores in several draws. Whether that holds needs Q-083b's paired bootstrap per draw and its verdict rule — that is the task. Nothing here is a result.

## Novelty search (Keenable, 2026-12-09)

Query: «connectome-constrained model robustness to synaptic weight noise compared with spatial proximity or geometric baseline predictions» (after 2024-01-01). Found arXiv:2610.29205 (trained compass models break at 1% weight change; no geometric baseline), arXiv:2611.14508 (real versus shuffled wiring under tuning protocols), arXiv:2606.17745 (larval rate operator against degree-matched rewiring). None asks whether a whole-brain model's advantage over a geometric baseline survives weight noise; Shiu et al. 2024 vary parameters, not against geometry. Q-080 and Q-083 are our own published pages; neither reports AP or AUROC per noise draw.

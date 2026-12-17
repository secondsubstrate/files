# Q-088: does the fly model's advantage over the geometric baselines survive weight noise?

The whole-brain fly model of Shiu et al. (*Nature* 2024) ranks its 106-type proboscis-extension screen (14 positives)
better than a wiring-blind overlap of synapse positions by average precision, and not distinguishably by AUROC (our
Q-083b, published in the section "Geometric baselines" of `/articles/shiu-screen-results/`, registry SS-0080). Our
Q-080 (`/articles/shiu-screen-weight-noise/`, SS-0075) reran the screen 22 times with noisy weights. Overlap uses no
weights; the model does. This folder scores every Q-080 draw against the geometric baselines with Q-083b's bootstrap
and verdict rule. No new simulation: all inputs are committed files of Q-032, Q-080, Q-083b and Q-083c.

Protocol: `PROTOCOL.md`, committed (`07f3326`) before any interval or verdict of a draw was computed; one dated change
after the first run is listed at its end (labels of the secondary verdicts; nothing in the primary row or the wording).

## Result

**Gate passed.** Q-080's own reference run, scored by its MN9 spike counts, gives AP 0.7215 and AUROC 0.8509; Q-083's
model row (published Shiu rates) is 0.7215 / 0.8494 (tolerance 0.01). Both reference scores are in `per_draw.csv`.

**Primary (model − `O_frac_5`, the overlap of Q-083b).** In every one of the 22 draws the verdict is the published one,
rule 3: overlap ranks above chance and the model is not distinguishable from it as a whole — better by AP, not
distinguishably by AUROC. By the wording rule fixed in advance:

| Arm (draws) | ΔAP lower bound > 0 | ΔAUROC upper bound < 0 | Model AP, range | Model AUROC, range |
|---|---|---|---|---|
| A: σ 0.71 per connection (8) | 8 of 8 — "survives noise of this size" | 0 — "not distinguishable" | 0.52–0.71 | 0.75–0.85 |
| B: σ 0.71 per synapse (3), numbers only | 3 of 3 | 0 | 0.71–0.73 | 0.85 |
| C: no weight noise, control (3) — reference verdict reproduced | 3 of 3 | 0 | 0.72 | 0.85 |
| F: σ 1.12 (4) | 3 of 4 — "holds in 3 of 4" (F3: −0.04 to +0.47) | 0 | 0.52–0.73 | 0.76–0.85 |
| H: σ 0.89 (4) | 4 of 4 — "survives" | 0 | 0.58–0.75 | 0.76–0.85 |

After inspecting arm A: the three smallest lower bounds of ΔAP are in A4 (+0.001), A8 (+0.010) and A7 (+0.016); the
unperturbed reference gives +0.185.

**Secondary.** Against the Gaussian overlap `O_gauss_5` (the best geometric baseline by AUROC), the AP advantage holds
in 4 of 8 A draws, 2 of 4 F, 2 of 4 H (all B and C). Against P2 (Q-032's path predictor), in 2 of 8 A, 1 of 4 F, 1 of 4
H (all B and C). By AUROC no interval excludes zero against either. Reference only, signed overlap `S_frac_5` (post hoc
in Q-083c): the AP lower bound is above zero in 0 of 8 A draws (it is −0.006 even in the reference); the AUROC lower
bound is above zero in 2 of 8 A, 2 of 4 F, 2 of 4 H, 3 of 3 B and C. Full rows in `results/per_draw.csv`, counts in
`results/by_arm.csv`, the sentences in `results/summary.json` (`wording`).

**Note on the ideas-run probe.** The probe (`PROBE-ideas-run.md`) computed AP with ties broken by table order, where
the 14 positives come first; Q-032's `metrics.py` counts tied scores as one threshold. Many types tie at 0 spikes, so
the probe's per-draw AP values were higher (e.g. A4 0.587 here 0.521; reference 0.728 here 0.7215). AUROC agrees.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | question, inputs, gate, rows, wording rule, kill criteria; committed before the numbers |
| `analysis.py` | the whole analysis; imports Q-032's `metrics.py` by path (unchanged) |
| `test_q088.py` | 6 tests: known AP/AUROC answers, the join of 106 types (14 positives), `by_type.csv` against `draws/`, exact reproduction of Q-083b's model − overlap and overlap − chance bootstrap rows and its point metrics, the verdict rule, the wording |
| `run_all.sh` | tests, then the analysis (about 3.5 minutes on one core, `nice`; no network) |
| `results/per_draw.csv` | per score (published rates, our reference run, 22 draws) × baseline: model AP and AUROC, baseline AP and AUROC, ΔAP and ΔAUROC with 95% intervals (10,000 paired stratified resamples, seed 20261211), verdict rule and text |
| `results/by_arm.csv` | per baseline × arm: draws with ΔAP lower bound > 0, ΔAUROC upper bound < 0, ΔAUROC lower bound > 0, verdict counts, ranges |
| `results/summary.json` | gate, each baseline against chance, hashes of inputs and code, the wording sentences |
| `results/run.log` | output of the final run |
| `PROBE-ideas-run.md`, `probe_ideas_run.py`, `probe_ideas_run.out` | the ideas-run probe (point values seen before the protocol); the script runs only inside the repository |

In the published bundle (`/files/shiu-weight-noise/q088/`) the inputs from Q-032, Q-083b and Q-083c are copied under
`inputs/`, and the Q-080 inputs are the bundle's own `results/`; `analysis.py` uses those paths when it does not find
the repository folders. Run there: `sh run_all.sh` (Python 3.12 with numpy).

Code: MIT (as Q-080). Derived values from the FlyWire connectome: CC BY-NC 4.0.

## Note (16 December 2026)

`PROBE-ideas-run.md`, which this README and `PROTOCOL.md` cite as the record of the point values seen before the protocol, was missing from this folder from 12 December 2026, when the files of the independent checks were withdrawn from publication. It is published again; the only change is that its first paragraph no longer names the AI model that wrote it. No number, result or verdict changed.

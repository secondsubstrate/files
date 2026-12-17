# Probe of the ideas run 2026-12-10 (twelfth), before Q-089

*Written by the ideas-run worker on 2026-12-10, before the task was put in the queue. These numbers have been seen; the protocol of Q-089 must say so.*

**Source.** Erez Shilo, "How accurate must a connectome be? Dose–response of a whole-brain *Drosophila* model to simulated reconstruction errors", preprint, Zenodo, 10 November 2026, [doi:10.5281/zenodo.24117929](https://doi.org/10.5281/zenodo.24117929) (version 1; PDF md5 `372fc9b5bc75fce301933ae85a141411`, archive `fly-brain-copy-fidelity-v1.zip` md5 `f425e0a9902d8e0ba6d5d619118fe1ac`; code MIT, text and results CC BY 4.0). It is row C44 of our census of fly-simulation works (Q-026, `/articles/fly-connectome-simulations-census-2026/`), but the Q-080 page (`/articles/shiu-screen-weight-noise/`) does not cite it: that page names Ryan's *fly-real-conditions* as "the nearest earlier work".

**What Shilo did that bears on Q-080.** An independent NumPy re-implementation of the Shiu et al. model on FlyWire v630 (validated against the published rates: MN9 67.7 Hz at 100 Hz sugar). Ten error types; one is "count noise": every connection weight multiplied by a mean-preserving lognormal factor, σ = 0.1, 0.25, 0.5, 1.0, 1.5, 2.0, five copies each — the same noise model as our arm A. Seven predictions scored with 6 trials of 1 s and identical stimulus trains across copies; among them two **suppression** predictions that our 106-type screen does not contain: sugar + bitter (P2) and sugar + Ir94e (P3) suppress MN9 (rule: the ratio to the sugar response at most 0.5). Text: "at σ = 0.25 two of five copies lost the suppression by Ir94e, and at σ = 0.5 none kept all seven, although the MN9 response to sugar itself was not reduced (1.23 ± 0.32 of intact)".

**What the probe printed** (`probe_ideas_run.py`, output `probe_ideas_run.out`; their per-copy output, nothing re-simulated):

- intact: sugar 67.7 Hz; bitter/sugar 0.05; **Ir94e/sugar 0.30**.
- σ = 0.1: Ir94e/sugar 0.24–0.46; σ = 0.25: 0.24–0.60; σ = 0.5: 0.49–0.83 (bitter/sugar 0.25–0.72); σ = 1.0: 0.53–0.92.
- Sugar → MN9 stays between 52 and 119 Hz up to σ = 1.0.

**Reading (not a result).** The activation predictions survive noise of this size — consistent with Q-080, where σ = 0.71 changed a median of 3.5 of 106 activation predictions. The suppression predictions, which Q-080 never tested, break at σ = 0.5, below our measured σ = 0.71 and the fly's 0.89–1.12 (Q-082). But the intact Ir94e ratio is 0.30 against a threshold of 0.5, Shilo used 6 trials per experiment, and there is no rerun of the intact brain with new random input in the sweep: part of the loss could be the noise of 6 trials near a threshold, not the weights. That is what Q-089 checks, with the authors' code, 30 trials, our existing weight draws and our no-noise reruns (arm C).

**Novelty (searched 2026-12-10, Keenable).** Shilo 2026 (above); "How sparse can a fly-brain model be?" (bioRxiv 10.64898/2026.09.19.752860): bitter suppression lost progressively under sparsification in the active state; flybench (github.com/brandoncho369/flybench): "bitter cancels sugar" fails at some gains on a v783 build. Nobody has run the suppression experiments under per-connection *and* per-synapse weight noise of a measured size with the authors' code and a no-noise rerun control.

*Correction 2026-12-10 (Q-089 worker, after the independent check): "Sugar → MN9 stays between 52 and 119 Hz up to
σ = 1.0" is wrong; the output above gives 52.0 to 144.5 Hz across σ 0.1 to 1.0 (119.3 Hz is the maximum at σ = 0.5).
All are above half of the intact 67.7 Hz.*

# C01 — target (fixed before the run, 2026-12-06)

**Work:** Liu H., Zong, Chen, Xiong, *A frozen Drosophila connectome routes arbitrary sensory sequences into the mushroom body and converts synaptic depth into delay*, Zenodo 10.5281/zenodo.22784392 (code: github.com/cicisoso/a-frozen-Drosophila-connectome, commit 14a1c4bb9b9a; README: "Code: MIT License").

**Target number.** The record has no abstract; the README summary is the only public statement. Its first result is that the connectome "keeps a token twice as long" as its controls (the counts before it — 164,606 neurons, 6.2 million connections, 15,912 sensory neurons — are inputs). The code's own number behind this is the whole-network token-recall accuracy by lag in `results/readouts_fly_g15.json` and `results/readouts_config_g15.json` (main regime, gain 1.5):

| lag | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| fly_g15 | 0.994 | 0.719 | 0.475 | 0.364 | 0.302 | 0.245 | 0.205 | 0.190 | 0.176 |
| config_g15 | 0.995 | 0.725 | 0.544 | 0.321 | 0.190 | 0.143 | 0.132 | 0.127 | 0.124 |

We regenerate both rows from the included derived inputs with `run_conditions.py fly|config --norm input --k 1500 --g 1.5 --a 0.5 --amp 1.0` and `analyze_fast.py` (README pipeline steps 3–4). Tolerance: no uncertainty is reported for these numbers; 5 % relative per lag (protocol §4). Whether "twice as long" is a fair summary of the curve is not part of the reproduction.

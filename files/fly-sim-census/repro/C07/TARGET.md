# C07 — target (fixed before the run, 2026-12-06)

**Work:** An D., *How sparse can a fly-brain model be? …*, bioRxiv 10.64898/2026.09.19.752860 (code: github.com/aikian/flylite, MIT, commit cba2afaa7b72; teacher model: github.com/philshiu/Drosophila_brain_model).

**Target number.** First result number in the abstract: "Weak-synapse pruning preserves 79% of feeding output with 6% of edges". In the repository this is `results/phaseA_summary.csv`, task `sugar`, noise 0, method `mag`, k = 10: frac_edges 0.0609, readout 53.67 Hz against 68.33 Hz for the full model, ratio 0.785 (3 runs of 1 s; trial SD 1.70 Hz).

**Plan:** `python run_flylite.py --tasks sugar --noise 0 --methods mag --ks 10 --n-run 3 --out <dir>` (one condition of the README's Phase A command; the full grid is ≈ 9 h and is not needed for this number). Tolerance: the ratio is a ratio of Poisson-driven spike counts; we count it reproduced if our readout lies within 2 trial SDs of 53.67 Hz and the ratio within 5 % relative of 0.785, and report both.

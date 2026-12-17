# C09 — target (fixed before the run, 2026-12-06)

**Work:** Park G., *Null-model treatment of the sensory-motor boundary changes an evolutionary connectome comparison*, arXiv:2609.39248 (code: github.com/gyujeongion/flyconnectome-nulls, MIT, commit 2f5683daa7a9).

**Selection:** fifth row in date order that passed the walk (see ../WALK.md).

**Target number:** the first result number in the abstract: "Two standard randomisations, a column shuffle and degree-preserving edge swaps, route 10.6 to 10.7 % of olfactory output directly onto descending motor groups, against 0.012 % in the connectome." (The numbers before it — 512 groups, 1,000 Kenyon cells, ten seeds, four ecologies, 600 generations — describe the design, not results.)

**What the code says it regenerates:** the README states that a re-run "reproduces the null constructions, calibration and generation 0 exactly". The number is computed by `check_shortcuts.py` from generation-0 elite genomes of the ten `eco_P0.0_T0.0_s*` runs; the repository's own output is `results/shortcut_check.txt` (smell: A 0.0001, N1 0.1070, N2 0.1064).

**Plan:** run `evo_paper.py` with the arguments of `run_eco.sh` for ecology P0.0/T0.0, seeds 0–9, but only for as many generations as needed to write `elite_g000000.npz`; then run `check_shortcuts.py` unchanged. Tolerance: authors report seed medians without an interval, so 5 % relative (protocol §4).

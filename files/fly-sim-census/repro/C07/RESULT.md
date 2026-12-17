# C07 — result: reproduced with differences

**Run:** 2026-12-06, 22:31:23–22:33:32 (+03:00; exploratory 10-trial run 22:33:45–22:40:14), Apple M1 Max, Python 3.12.13, Brian2 2.10.1 (numpy code generation, as the runner sets), numpy 2.5.5, pandas (`pip-freeze.txt`). Code: github.com/aikian/flylite, commit cba2afaa7b72 (tarball of `master`). Teacher model and connectivity: github.com/philshiu/Drosophila_brain_model at 91bdd1e7dcf1 (`model.py`, `2023_03_23_connectivity_630_final.parquet` verified by git blob hash). No patches; the files were placed at `repos/Drosophila_brain_model` as the README says.

**Command:** `python run_flylite.py --tasks sugar --noise 0 --methods mag --ks 10 --n-run 3 --out <dir>` (one condition of the README's Phase A command).

**Target:** "Weak-synapse pruning preserves 79% of feeding output with 6% of edges" — repository `results/phaseA_summary.csv`, sugar, noise 0, `mag`, k = 10.

| | edges kept | full model (MN9, Hz) | pruned model (Hz) | ratio |
|---|---|---|---|---|
| authors, Phase A (3 trials) | 6.09 % | 68.33 | 53.67 (trial SD 1.70) | 0.785 |
| ours (3 trials, the pre-set comparison) | 6.09 % | 66.0 | 56.0 (trial SD 5.89) | 0.848 |
| ours, exploratory (10 trials) | 6.09 % | 65.2 | 58.7 (trial SD 4.92) | 0.900 |

The edge fraction is identical (895,137 of 14,687,178 edges). Pre-set tolerance: pruned readout within two of the authors' trial SDs of 53.67 Hz (yes, 56.0; it is more than one SD above) and ratio within 5 % of 0.785 (no, 0.848 is 8 % higher). **Verdict: reproduced with differences.**

**Reading.** Each trial is a 1 s Poisson-driven simulation without a fixed random seed, so 3-trial means are noisy: the authors' own full-model reference is 68.33 Hz in Phase A and 66.33 Hz in Phase C, and our trial SDs are about 5 Hz. In our runs the pruned model kept more of the output (85–90 %) than the paper's 79 %, not less. Both the pruned and the full-model rates moved; the differences are consistent with trial-to-trial variation, but three or ten trials of one condition cannot show how much of the gap it explains. The authors' rows for this condition are saved with their original headers in `authors_phaseA_rows.csv` (k = 10) and `authors_phaseC_rows.csv` (full model). We did not run the other operators or budgets, so the cliff at k* ≈ 9 and the controls are not checked here.

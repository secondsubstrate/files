# C08 — result: reproduced (an analysis of saved simulations)

**Run:** 2026-12-06, 22:14–22:23 (+03:00), Apple M1 Max, Python 3.12.13, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, h5py 3.16.0 (`pip-freeze.txt`). Archive `rhythm-without-recruitment-v1.1.0.zip` from Zenodo 10.5281/zenodo.22970388 (SHA-256 in `archive.sha256`). No patches.

**Commands (archive root, README "Quick start"):**

```sh
python paper/scripts/robustness_128.py
for j in euler1 euler0.5 euler0.25 euler0.1 rk45_26 rk45_30 summary; do
  python paper/scripts/fullmanc_integrator_convergence.py $j
done
python paper/scripts/verify_manuscript_numbers.py
```

**Target (first number):** "Across all 128 author-saved parameter sets …, 51 produced sustained ~11 Hz rhythm in all six E1 premotor neurons." Our `robustness_128_ours.json`: `six_E1 = 51` under the spectral detector, and `reproduces_original_E1_counts_128: true`; the file differs from the authors' copy only at floating-point precision (36 p-values and 55 mean E1 frequencies, e.g. 2.8384745121 vs 2.8384747505 Hz); every count is identical. The 5-versus-51 peak-detector contrast in the abstract also reproduces (`six_E1 = 5` under `E1_peak10ms`). **Verdict: reproduced.** Scope: these 128 runs are Pugliese et al.'s archived simulations; we re-ran Ning's classification of them, not the simulations.

**Second number (re-runs the network):** `fullmanc_integrator_convergence.py` re-integrates the full MANC network (23,532 neurons) for three parameter rows (13, 26, 30). The rhythm classifications and RMS deviations match the authors' `fullmanc_integrator_convergence.json` to floating-point precision (three RMS entries differ in the last digits; elapsed times differ, as expected): adaptive RK45 stays within 0.07 Hz RMS of the archived rates (rows 26 and 30), and 1 ms Euler steps lose the six-E1 rhythm in rows 26 and 30 (E1 count 6 → 0). This shows the integrator effect on 3 rows; the abstract's "6 of 32 full-network sets" is not computed by this script (it is checked against saved results by `verify_manuscript_numbers.py`, which reports 53/53 checks passed). Total compute ≈ 8 minutes.

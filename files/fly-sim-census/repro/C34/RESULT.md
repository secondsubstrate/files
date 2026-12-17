# C34 — result: reproduced (Q-076)

**Target:** fixed in `TARGET.md` before the run (commit c9911f8).

**Run:** 2026-12-08, 11:25 UTC, Apple M1 Max, macOS 27.2.1, Python 3.14.7, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1 (`pip-freeze.txt`; torch and ripser from the README list are not imported by these two scripts and were not installed). Authors' code: github.com/donti507/chessfly, commit `c33db9f6fe3d` (main); the script and the network archive are identical at the census commit `2a2ce091713f`. Each script ran in under 20 s; setup ≈ 10 min.

**Commands (from `new_study/`):**

```sh
unzip -oq networks/hd_networks_all.zip -d .          # SHA-256 in networks_zip.sha256
PYTHONPATH=code python code/distance_decomposition.py   # run_distance_decomposition.log
PYTHONPATH=code python code/alt_metrics.py              # run_alt_metrics.log
```

**Patches:** none. **What was repeated:** the computation from the nine networks the authors published. Building the networks from the four connectomes (neuPrint, FlyWire Codex) was not repeated, so errors in extraction of the circuit, if any, would not be caught by this rerun.

**Numbers** (`python3 compare.py`; `test_compare.py` checks the comparison code and the recorded run):

| Quantity | Paper / SS-0067 | Our run | Relative difference |
|---|---|---|---|
| FlyWire detector distances, main measure | 0.084, 0.090 | 0.0838, 0.0900 | −0.2%, +0.0% |
| Smallest between-fly distance (hemibrain vs FlyWire) | 0.108 | 0.1077 | −0.3% |
| Detector / smallest between-fly, main measure | 78–83% | 77.8–83.6% | inside 5% |
| Male CNS vs hemibrain | 0.117 | 0.1173 | +0.3% |
| Detector / smallest between-fly, three other measures | 56–115% | 56.1–114.6% | inside 5% |

Per measure: weight dissimilarity 56.1% and 66.1%; Jaccard 87.5% and 114.6%; share distance 87.8% and 97.1%. All 12 main distances match the authors' committed CSV (`authors_difference_decomposition.csv`) at three decimals. The three alternative metrics differ from `authors_alt_metrics.csv` by at most 9.71 × 10⁻¹⁷. Only the authors' alternative-metrics CSV includes `map_distance`.

**Verdict:** reproduced. The upper end of the main-measure range is 83.6% from unrounded distances; the paper's rounded distances give 0.090/0.108 ≈ 83%.

**What this does not check:** network construction from the connectomes; whether the distance measures are appropriate; the trained-network results (GPU). Separately, the authors' README on main (v3 work in progress, not final) reports that after matching synapse-count depth the detector effect is ≈ 62% of the smallest between-fly difference, not 78–83%; we did not run the v3 branch.

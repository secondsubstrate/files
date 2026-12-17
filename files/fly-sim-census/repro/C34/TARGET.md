# C34 — target (fixed before the run, 2026-12-08; task Q-076)

**Work:** Yad M.A.A., Nabila N.T., *Reconstruction differences rival individual differences in the fly compass connectome and break trained circuit models*, arXiv:2610.29205 v2. Code: github.com/donti507/chessfly (MIT).

**Commit run:** `c33db9f6fe3d672c89af2d3ddad84c3dc15b976e` (main, 2026-12-07). The census pinned `2a2ce091713f` (2026-12-06); `git diff 2a2ce091713f c33db9f -- new_study/code/distance_decomposition.py new_study/networks` is empty, so the main script and the network archive are the same at both commits.

**Why this is not a census-walk attempt:** C34 was not among the first five rows of the walk (WALK.md). This is a separate task; the census and its criterion (d) are not updated by it.

**Target numbers (SS-0067 and /articles/reality-map/):**

1. Main measure (`code/distance_decomposition.py`, Fig. 2A): the two FlyWire detector comparisons, 0.084 and 0.090; smallest between-fly distance 0.108; ratio 78–83%.
2. Between-fly pair male CNS vs hemibrain: 0.117.
3. Three other measures (`code/alt_metrics.py`): detector differences 56–115% of the nearest between-fly difference.

**Tolerance:** 5% relative on each number, as in Q-026 protocol §4. Ratios are recomputed from our own distances.

**Scope:** only the computation from the networks the authors published (`new_study/networks/hd_networks_all.zip`). Building networks from the four connectomes is not repeated; if it is the only path, the write-up says "the computation from the authors' networks was repeated, not network construction". No GPU training.

**Environment:** Apple M1 Max, macOS, a fresh venv with Python 3; package versions saved to `pip-freeze.txt` after install (requirements as in the README quick start: numpy scipy pandas matplotlib torch ripser, only those the two scripts import).

**Verdicts:** "reproduced" (all three targets inside tolerance), "reproduced with differences" (runs, at least one target outside tolerance; differences listed), "did not run" (with reason; kill criterion (a): 4 hours).

**Known before the run:** the authors' README (branch notice, main) says their v3 work finds the detector effect ≈ 62% of the smallest between-fly difference after synapse-depth matching. This is the authors' own revision, not part of the target; the write-up mentions it separately.

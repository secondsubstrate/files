# C02 — result: reproduced

**Run:** 2026-12-06, 22:28–22:39 (+03:00): building the graph from the feather files (`connectome_full.py`) about 2 minutes, then the LIF runs and analysis 22:30:29–22:39:01 (`run.log`), Apple M1 Max, Python 3.12.13, numpy 2.5.5, scipy 1.18.1, pandas, pyarrow (`pip-freeze.txt`). Code: github.com/r-shibusawa/connectome-fibration-symmetry, commit f502d938642d (tarball of `main`). Data: MaleCNS v1.0 flat files from the public bucket; SHA-256 identical to the repository's `data_checksums.sha256` (`data.sha256`). No patches. Two other simulations were running on the machine at the same time; this does not affect the results.

**Commands (in `experiments/`):**

```sh
python connectome_full.py
python -u run_lamina.py --full --input white_eq --T 5200 --warm 200 --conds orig,mirror_pn --tag full_white_eq
python -u run_lamina.py --full --input white_eq --T 5200 --warm 200 --conds mirror --tag full_white_eq_blk
for l in 0.25 0.5 0.75; do python -u run_lamina.py --full --input white_eq --T 5200 --warm 200 --conds mirror_pn --lam $l --tag lam$l; done
python bridge.py && python bridge_perturb.py
```

**Target:** "Across eleven weight matrices the turn follows the defect of the readout's input tree (r=0.86)". Ours: `corr_all.eps_local_DNp20 = 0.8633510722556254`; authors' file: `0.8633510722556252`. Off-line matrices: 0.9643 (both). Global defects: −0.2233 and −0.2590 (both). All eleven turns and DNp20 rates are identical to the authors' `bridge.json` and `bridge_perturb.json`; the structural defects agree to floating-point precision; run times (`wall_s`) differ, as expected. **Verdict: reproduced.** The LIF simulation is deterministic here, so identical rates are expected.

**The count in the abstract:** loading the same graph with `count_mevp9.py` (output in `count_mevp9_output.txt`), MeVP9 has 7 neurons on the left and 5 on the right, as the manuscript says.

Wall clock ≈ 11 minutes for the runs, plus ≈ 40 minutes to download the 1.1 GB of connectome files.

# Q-091: which short paths to MN9 carry the loss of suppression under weight noise? (fly; no new simulation)

Q-089 (`../q089/` in the published bundle) ran two suppression experiments of the Shiu et al. whole-brain fly model
(*Nature* 2024, doi:10.1038/s41586-024-07763-9) on the 19 noisy weight sets of Q-080: sugar + bitter and sugar + Ir94e
taste input, read at the motor neuron MN9. Ir94e suppression was kept in 2 of 8 runs with one lognormal factor per
connection at σ 0.71, bitter suppression in 4 of 8. Here the same factors are regenerated from Q-080's seeds and
read on the short paths from the taste neurons to MN9, to ask whether the runs that lost a suppression are the ones
where those paths changed. No simulation is run.

Protocol: `PROTOCOL.md`, committed before any factor was regenerated (repository commit `3cf1285`).

**Update of 12 December 2026 (task Q-092).** Q-089 added eight new draws at σ 0.71 per connection (A9–A16, seeds by
`noise.py`). The same analysis was rerun on 27 draws, by an addendum to the protocol committed before those draws
existed (`PROTOCOL.md`, change 2: same sets, measures, tests, seeds and thresholds). The numbers below are those of the
27 draws; the decision is the same as with the first 19.

## Result

**No measure is distinguishable (kill criterion a of the protocol).** Over the 27 noisy draws, no short path from the
bitter or Ir94e neurons to MN9 is distinguishable as the one whose weight change goes with the loss of suppression:
no tested path-weight measure met its family's prespecified threshold for association with the suppression ratio or
the kept/lost verdict.

"Inhibitory" and "excitatory" below refer to the **last** connection of a path (intermediate → MN9), as in the
protocol; the first connection can have either sign (four Ir94e paths start with an inhibitory connection).

- **Topology (no noise).** None of the 60 sugar, bitter or Ir94e neurons connects to either MN9 neuron directly.
  All Ir94e two-step weight that reaches MN9 through an inhibitory last connection runs through one intermediate
  (`720575940621218694`, 15 paths, summed synapse product 416), and it reaches only the second MN9
  (`720575940645521262`), not the one the authors read; to the authors' MN9 the Ir94e neurons have only three
  intermediates with excitatory output (sum 11). Three intermediates carry 89% (640 of 723) of the corresponding
  bitter weight: `720575940620062288` 46%, `720575940622537477` 30%, `720575940620353300` 12%.
- **Tests (two families of 4 measures, 2 tests each, threshold 0.05 / 8 = 0.00625).** Family 1: the change of the
  summed weight of the paths with inhibitory and with excitatory last connection of each group; family 2: the paths
  through each of the four intermediates with inhibitory output selected within group by the 80% rule. Each against
  the Q-089 suppression ratio of the authors' MN9 (Spearman ρ, permutation p) and against kept/lost (rank-biserial r,
  permutation p). For Ir94e the family-1 inhibitory measure and the single family-2 intermediate are the same set, so
  they give identical values. Largest: the 13 bitter paths through `720575940622537477`, ρ = +0.39, p = 0.046
  (19 draws: +0.47, p = 0.043): a higher suppression ratio in draws with greater summed weight across those 13 paths;
  every other |ρ| ≤ 0.29 and every kept/lost p ≥ 0.09. For the Ir94e inhibitory-output set, ρ = −0.08 (p = 0.70).
- **Six of the 27 draws** (A1, A5, F1, F2, H2, H3) failed the sugar-response requirement, which by itself counts both
  suppressions as lost in those draws; all eight new draws kept the sugar response.
- **Controls (reported, not tested).** The same measure on the sugar neurons' paths against MN9's sugar rate relative
  to the reference: ρ = −0.16 (excitatory output) and +0.22 (inhibitory output); against the two ratios |ρ| ≤ 0.27.
  With the mean of both MN9 neurons as readout no test comes closer (smallest p 0.099). In the 21 draws where sugar was
  kept, the summed inhibitory-output paths have ρ = +0.30 (bitter) and +0.36 (Ir94e) against their ratio (in the
  first 13 such draws, +0.49 for both); no p-value was fixed for this subset.

Reading (within the protocol's wording rule): no tested short-path measure singles out the draws that lost a
suppression. This is a statement about these eight measures at this power, not evidence that the short paths play
no role. Longer routes and the many connections that set the sugar response itself were not tested.

**Pooling.** The summed-weight ratio has mean 1 in each arm, but its logarithm (the tested measure) can have an
arm-dependent mean: for a set with one path, such as the paths through `720575940620353300`, E[L] = −σ² in the
per-connection arms. The permutation tests pool draws across noise levels and noise models, so they do not isolate a
within-arm association (`PROTOCOL.md`, change 1). The card's wording of the measure (synapse-weighted mean of log
multipliers) has an expectation of −σ² per path in the per-connection arms; it is kept as the `*_meanlog` columns,
untested.

## Run

```sh
PY=<python with requirements.txt of Q-080> sh run_all.sh     # tests, then the analysis from results/path_multipliers.json
```

To regenerate the factors from the seeds instead (about 10 seconds), the authors' connectivity file must be in
`$Q080_RUN/external` (downloaded and checked by Q-080's `run_draws.py`; see the README one folder up): run
`$PY paths.py`. It regenerates every draw with Q-080's `noise.py`, compares each draw's factor statistics with
Q-080's `runs/log.jsonl` (all 19 match) and, for A9–A16, with the "run start" records of Q-089's `runs/log.jsonl`
(all 8 match), and appends to `runs/log.jsonl`. The analysis is deterministic (permutations
seeded with 20261210). The log holds two full runs (08:02 and 08:05 UTC); the second only added the neuron lists to
`summary.json` (a file with nine 18-digit IDs failed the site's float-rounding check by chance), and every other
result file is byte-identical between them. A third full run (12 December 2026, Q-092) added A9–A16.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Question, inputs, what had been seen (the Q-089 results and the noise-free path topology), paths, measures, tests, decision rule, wording rule, stopping |
| `paths.py` | Paths from the v630 connectivity file, factor regeneration and check, measures, permutation tests, outputs |
| `test_q091.py`, `run_all.sh` | Tests on hand cases (paths, selection, measure, statistics), then the analysis from the cache |
| `results/by_run.csv` | Per run: arm, every measure (`<set>` and `<set>_meanlog`), the Q-089 outcomes used |
| `results/tests.csv` | Per tested measure: ρ, p, rank-biserial r, p, threshold, verdict; the secondary readout and the sugar-kept subset |
| `results/controls.csv` | The sugar control measures against both ratios and the sugar response |
| `results/summary.json` | Path counts, noise-free weights, ranked inhibitory intermediates and their shares, all tests |
| `results/path_multipliers.json` | The paths (rows of the connectivity file) and the factor of each of their rows in each draw |
| `runs/log.jsonl` | Start, the factor check of every draw, the hashes of the results |

Code: MIT (`LICENSE` of the Q-080 bundle). The connectome (CC BY-NC 4.0) and the model code are not redistributed;
`path_multipliers.json` holds, per path, the two row numbers of the connectivity file, the intermediate neuron's ID,
the synapse product and the sign, and the noise factor of each of those rows in each draw.

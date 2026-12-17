# Q-093: short-path weight changes against suppression read on both MN9 neurons, within one noise level (fly; no new simulation)

Q-089 (`../q089/` in the published bundle) ran two suppression experiments of the Shiu et al. whole-brain fly model
(*Nature* 2024, doi:10.1038/s41586-024-07763-9), sugar + bitter and sugar + Ir94e taste input, on the noisy weight
sets of Q-080. Q-091 (`../q091/`) compared the noise factors on the two-step paths from the taste neurons to MN9 with
the suppression ratio read on the authors' MN9, pooling 19 draws of four noise arms, and found no distinguishable
measure. Two gaps of that design are closed here: the outcome is the ratio read on **both** MN9 neurons (all Ir94e
two-step weight with an inhibitory last connection, and about half of the bitter one, ends on the second MN9), and the comparison is **within arm A** only (8 draws, one lognormal factor per connection, σ 0.71),
so the tested measure has the same expectation in every draw compared. No simulation is run and no factor is
regenerated: the factors are Q-091's.

Protocol: `PROTOCOL.md`, committed before the within-arm associations were computed (repository commit `4d9145a`).
It fixed the ten comparisons and their threshold; Q-091 had already computed seven of the ten measures (pooled over
arms) and the A1–A8 ratios were known (`PROTOCOL.md` §2).

## Result

**One of the ten tested measures is distinguishable.** Across the eight draws of arm A, a larger summed weight on the
25 bitter two-step paths ending on the second MN9 through an inhibitory last connection went with weaker suppression:
a higher ratio of the sugar + bitter response to the sugar-alone response, read on both MN9 neurons (Spearman
ρ = +0.95, exact permutation p = 0.0011, below the threshold fixed in advance, 0.05 / 10 = 0.005). The test ranks the
eight draws; in five of them the summed weight of this set fell below its noise-free value. The smallest p among the
other nine measures was 0.0107.

"Inhibitory" and "excitatory" refer to the **last** connection of a path (intermediate → MN9), as in Q-091.

| Measure (paths) | Paths | Noise-free weight | ρ vs both-MN9 ratio | exact p |
|---|---|---|---|---|
| bitter, inhibitory, to the second MN9 | 25 | 357 | **+0.95** | **0.0011** |
| bitter via `720575940620353300` (to the second MN9) | 1 | 88 | +0.86 | 0.011 |
| bitter, inhibitory, both MN9 | 51 | 723 | +0.81 | 0.022 |
| bitter via `720575940622537477` (to the second MN9) | 13 | 216 | +0.64 | 0.096 |
| bitter, excitatory, to the second MN9 | 33 | 175 | +0.52 | 0.20 |
| Ir94e, inhibitory (all via `720575940621218694`, all to the second MN9) | 15 | 416 | +0.26 | 0.54 |
| bitter, excitatory, both MN9 | 65 | 230 | +0.12 | 0.79 |
| bitter via `720575940620062288` (to the authors' MN9) | 14 | 336 | +0.02 | 0.98 |
| Ir94e, excitatory, to the second MN9 | 16 | 59 | −0.05 | 0.93 |
| Ir94e, excitatory, both MN9 | 25 | 70 | 0.00 | 1.00 |

Bitter measures are compared with the sugar + bitter ratio, Ir94e measures with the sugar + Ir94e ratio.

- **Ir94e.** No Ir94e measure comes near the threshold (largest |ρ| 0.262), including the single intermediate that carries
  all Ir94e inhibitory-output weight to the second MN9.
- **Not specific to MN9 readout choice.** Within arm A the ratio read on the authors' MN9 alone ranks the eight draws
  the same way for sugar + bitter, so the same measure has ρ = +0.95 against it too (reported, not tested; Q-091's
  pooled test of the same outcome did not include this set). Against the second MN9 alone, ρ = +0.76.
- **Sugar control (reported, not tested).** The sugar neurons' paths with an inhibitory last connection have
  ρ = +0.24 against the same ratio (+0.24 for those ending on the second MN9): smaller, but also positive; the two
  correlations were not compared by a test. Against the both-MN9 sugar response relative to the reference, |ρ| ≤ 0.55 for all
  four sugar sets.
- **Kept/lost (reported, not tested).** With 4 kept and 4 lost (sugar + bitter) and 2 / 6 (sugar + Ir94e), an exact
  rank test cannot reach p < 0.005 (smallest attainable p 0.029 and 0.071). The distinguishable measure has
  rank-biserial r = −0.38 (p 0.49) against the both-MN9 bitter verdict: two of the four "lost" draws (A5, A7) are
  lost because the sugar response itself fell below half, not because the ratio rose.

## Reading and limits

- This is an association over **eight draws at one noise level**, chosen as one of ten measures with a Bonferroni
  threshold; it is not evidence that these connections cause the loss of bitter suppression. Exact p = 0.0011 means
  that, of the 40,320 orderings of eight ratios, 46 give a rank correlation at least this strong in either direction.
- **The sign is the reverse of the simplest picture.** The 25 paths run through six intermediates and six last
  connections. In a descriptive check outside the protocol, one sugar two-step path shared a last connection with
  them; that path accounts for 2 of the 621 units of sugar path weight to the second MN9 with an inhibitory last
  connection (and its last connection is on 2 of the 357 units of the bitter set). Longer routes were not examined;
  this task does not ask why.
- **This is the second look at the same factors.** Q-091 tested eight measures on the same draws (pooled over arms);
  the threshold here corrects for the ten measures of this task only. The second-MN9 sets were added because Q-091
  had shown, before this protocol, that all the inhibitory two-step weight of Ir94e and about half of that of bitter
  end on the second MN9 (`PROTOCOL.md` §2).
- Eight more arm-A draws (A9–A16) were run under Q-092 (12 December 2026); the out-of-sample check is below.

## Out-of-sample check on A9–A16 (12 December 2026, task Q-092)

Preregistered in `PREREG-Q092-out-of-sample.md`, committed on 10 December before the draws A9–A16 existed: one
measure (`bitter_inh_mn9b`), one outcome (`both_mn9_P2_ratio`), Spearman ρ over the eight new draws only (A1–A8 not
pooled), one-sided exact permutation p over all 40,320 orderings, replicated if ρ > 0 and p < 0.05.

**Not replicated: ρ = +0.24, one-sided exact p = 0.29.** By the wording fixed in advance: on eight new draws at the
same noise level, the association did not hold; the A1–A8 result is best read as one of ten comparisons on eight
draws. The three-step-path candidate stays a candidate. Per draw: `results/oos_q092.json` (`oos_q092.py`; the factors
of A9–A16 come from Q-091's rerun with 27 draws, checked against Q-089's log). The ten-measure analysis of A1–A8 above
is unchanged (only the input hashes in `summary.json` changed, because Q-091's cache and Q-089's `by_run.csv` gained
the new draws).

## Run

```sh
PY=<python with requirements.txt of Q-080> sh run_all.sh     # tests, then the analysis from the cached inputs
```

`run_all.sh` reads Q-091's `results/path_multipliers.json` (the factors, unchanged) and this folder's
`results/path_targets.json` (which MN9 each path's last row ends on). To re-read the targets from the authors'
connectivity file (in `$Q080_RUN/external`, see the parent bundle's README), run `$PY analysis.py`; it appends to
`runs/log.jsonl`. The analysis is deterministic (exact permutations); a rerun from the cache reproduced every result
file byte for byte.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Question, inputs, what had been seen, the ten measures, the exact test, decision and wording rules, stopping |
| `analysis.py` | Target split, sets (reusing Q-091's `paths.py`), exact Spearman and rank-biserial tests, outputs |
| `test_q093.py`, `run_all.sh` | Tests on hand cases, then the analysis from the cache |
| `results/by_run.csv` | Per A draw: every measure (`<set>`, `<set>_meanlog`), the both-MN9, second-MN9 and authors'-MN9 ratios, verdicts |
| `results/tests.csv` | Per tested measure: ρ, exact p, threshold, verdict; kept/lost r and exact p; ρ and p against the second MN9 alone and the authors' MN9 |
| `results/controls.csv` | The sugar sets against both ratios and the both-MN9 sugar response |
| `results/summary.json` | Measures, m, threshold, path counts, input hashes, all tests |
| `PREREG-Q092-out-of-sample.md`, `oos_q092.py`, `results/oos_q092.json` | The out-of-sample test on A9–A16: rule, script, result |
| `results/path_targets.json` | Row number of each path's last connection → the MN9 it ends on |
| `runs/log.jsonl` | Start (input and script hashes), result hashes |

Code: MIT (`LICENSE` of the Q-080 bundle). The connectome (CC BY-NC 4.0) and the model code are not redistributed.

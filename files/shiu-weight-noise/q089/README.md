# Q-089: do the fly model's suppression predictions survive weight noise of the published size?

The whole-brain fly model of Shiu et al. (*Nature* 2024, doi:10.1038/s41586-024-07763-9) predicts that adding bitter or
Ir94e taste input reduces the response of the proboscis motor neuron MN9 to sugar; in flies, activating either group
reduced proboscis extension to 50 mM sucrose. Our Q-080 (`/articles/shiu-screen-weight-noise/`, registry SS-0075) multiplied every connection
weight by a random factor of a measured size and reran the 106-type screen,
which asked whether each of 106 types activated MN9 (the reference model predicted activation for 11).
Erez Shilo's preprint (Zenodo, doi:10.5281/zenodo.24117929) found with his own re-implementation and the same kind of
noise that Ir94e suppression is the first prediction lost (and bitter suppression also fails at σ 0.5) — scored on 6 trials, without a rerun of the intact brain. Here
the three experiments (sugar 100 Hz; sugar + bitter 100 Hz; sugar + Ir94e 100 Hz) are run with the authors' unmodified
code, 30 one-second trials each, on a reference run, three reruns without weight noise and the 19 weight draws of
Q-080 (the same files, byte for byte), and later on eight more arm-A draws (A9–A16, task Q-092).

Protocol: `PROTOCOL.md`, committed (`051dd4a`) before any simulation of this task. The protocol ends with one
secondary-readout addition (counts for the two-neuron readout, no wording built on them) and one correction to the
account of Shilo's results.

## Result

**Gate passed.** Reference run R0, MN9 `720575940660219265` (the authors' `id_mn9`): sugar 67.13 Hz; sugar + bitter
4.33 Hz (ratio 0.065, bootstrap 95% interval 0.049–0.080); sugar + Ir94e 15.0 Hz (ratio 0.223, 0.199–0.249).

**No-noise runs (R0, C1–C3):** sugar 67.1–69.1 Hz; bitter/sugar 0.065–0.077; Ir94e/sugar 0.214–0.237. Both
suppressions kept in all four; in 10,000 six-trial subsamples of each run, neither was ever lost.

**Rule** (Shilo's): sugar kept if at least half of R0's sugar rate; a suppression kept if sugar is kept and the
combined-stimulus rate is at most half of that run's sugar rate.

| Arm (runs) | Sugar kept | Bitter suppression kept | Ir94e suppression kept | All three kept | Wording (protocol §7), bitter / Ir94e |
|---|---|---|---|---|---|
| A: one factor per connection, σ 0.71 (16; A1–A8 + A9–A16) | 14 (6 + 8) | 8 (4 + 4) | 6 (2 + 4) | 5 (2 + 3) | rule 4 "not distinguishable" / rule 2 "does not survive" |
| B: one factor per synapse, σ 0.71 (3) | 3 | 3 | 3 | 3 | rule 3 "survives in all 3" / rule 3 |
| F: one factor per connection, σ 1.12 (4) | 2 | 1 | 2 | 1 | rule 2 / rule 4 |
| H: one factor per connection, σ 0.89 (4) | 2 | 1 | 1 | 0 | rule 2 / rule 2 |

Why a suppression was lost: in arm A (A1–A8), bitter in A2 and A6 by its ratio (0.66, 0.69), in A1 and A5 because the sugar
response itself fell below half (0.43 and 0.05 of R0); Ir94e in A2, A4, A6, A8 by its ratio (0.87, 0.62, 0.73, 0.56)
and in A1 and A5 by sugar. Rule 1 ("the trial noise of the model can explain Shilo's loss") applies to neither
suppression: no no-noise run lost one, and R0's intervals are far from 0.5.

**The two MN9 neurons can diverge under noise.** In F1 the authors' MN9 fired 3.6 Hz to sugar and the other MN9
(`720575940645521262`) 81 Hz; in A7, 35 Hz against 5.5 Hz. Scored on the mean of both neurons (secondary readout,
counts only), sugar is kept in 6 of 8 A runs (A1–A8), 3 of 3 B, 4 of 4 F and 2 of 4 H; bitter suppression in 4, 3, 2 and 1;
Ir94e suppression in 2, 3, 2 and 0.

**Eight more arm-A runs (12 December 2026, task Q-092).** By an addendum committed before the draws existed
(`PROTOCOL.md`, change 3; R0 not rerun, model inputs and the A1 weight file rechecked byte for byte), A9–A16 were run
with the same experiments and rule; arm A now has 16 runs and "majority" means 9 or more. In A9–A16 sugar was kept in
all 8, bitter suppression in 4 and Ir94e suppression in 4; every loss was by the ratio (bitter 0.58–0.76; Ir94e
0.60–0.87). Over 16 runs: bitter kept in 8 — exactly half, so by the wording rule still "not distinguishable with
this number of runs"; Ir94e kept in 6, lost in 10 — "does not survive weight noise of this size". Arms B, F and H are
unchanged. Across all 16 A draws, the two-neuron readout (counts only) kept sugar in 14, bitter suppression in 8 and Ir94e suppression in 6.

All numbers per run: `results/by_run.csv`; sentences: `results/summary.txt`.

## Run

```sh
PY=<python with requirements.txt of Q-080> sh run_all.sh     # tests, then the analysis from results/runs/*.csv
```

`results/runs/<run>.csv` holds the per-trial MN9 spike counts of every run (both MN9 neurons). The analysis rewrites
`results/by_run.csv`, `summary.json` and `summary.txt`. To rerun the simulations (about 1.5–3 minutes per run on nine
cores after the first; the first run of a fresh environment compiles Brian2's code and took 12.5 minutes): the model
inputs are those of Q-080 (`$Q080_RUN/external`, downloaded and checked by Q-080's `run_draws.py`, see its README),
use a new empty `$Q089_RUN` (the authors' `run_exp` skips any experiment whose spike file already exists there),
set `STOP_UTC` in `run_runs.py` to a future time, remove `results/runs/*.csv` and `runs/log.jsonl` in a working copy,
and run `sh runs/driver.sh` (one process per run). For the eight Q-092 runs also set `STOP_UTC_Q092` to a future time and run `sh runs/driver-q092.sh`: it first regenerates the A1 weight file and checks it against Q-080's recorded SHA-256 (`Q089_SLOW=1` test) and stops if that fails, then runs A9–A16. The weight factors are seeded (Q-080's `noise.py`); the model's random
input is unseeded, as in the authors' code, so spike counts will differ by chance. The neuron lists in
`data/neurons.json` come from the authors' `figures.ipynb` (`python neurons.py <figures.ipynb> [<Shilo's neurons.json>]`;
SHA-256 of the notebook pinned in `neurons.py`).

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Question, inputs, what had been seen, experiments, runs, gate, rule, controls, wording rule, stopping; one change after the commit |
| `PROBE-ideas-run.md`, `probe_ideas_run.py`, `probe_ideas_run.out` | The ideas-run probe of Shilo's published per-copy rates that motivated the task (seen before the protocol) |
| `neurons.py`, `data/neurons.json` | Neuron lists of the authors' Fig. 3a/3b (sugar 21, bitter 21, Ir94e 18 GRNs; MN9); `runs/neurons_check.txt`: identical to Shilo's lists |
| `run_runs.py`, `runs/driver.sh`, `runs/driver-q092.sh` | The runs: the authors' `run_exp`, unchanged; Q-080's weight draws regenerated from its seeds and checked against its log (all 19 byte-identical). The two folder lookups at the top were edited after the runs so that the script also runs inside the published bundle |
| `analyze.py` | Rates, the rule, bootstrap (10,000 resamples of trials per run), six-trial subsamples, wording rule |
| `test_q089.py`, `run_all.sh` | Tests (neuron lists, seeds, rule on hand cases, gate, wording rule; one slow test regenerates A1's weights with `Q089_SLOW=1`), then the analysis |
| `results/runs/<run>.csv` | Per experiment (P1 sugar, P2 sugar + bitter, P3 sugar + Ir94e) and trial: spikes of each MN9 neuron |
| `results/by_run.csv`, `summary.json`, `summary.txt` | Per run: rates, ratios, verdicts, bootstrap intervals, share of bootstrap and six-trial resamples that lose the suppression, the two-neuron readout; per arm: counts and sentences |
| `runs/log.jsonl` | Every step with UTC time: input hashes, script hashes, each run's seed, connectivity SHA-256 and its match with Q-080, duration, result hash, gate |

Code: MIT (`LICENSE` of the Q-080 bundle). The connectome (CC BY-NC 4.0) and the model code are not redistributed.

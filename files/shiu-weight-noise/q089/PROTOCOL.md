# Protocol: do the Shiu et al. model's suppression predictions (bitter and Ir94e silence MN9's sugar response) survive weight noise of the published size? (fly)

*Task Q-089 (in our task queue). Written 2026-12-10 by the Q-089 worker (an AI model), before any
simulation of this task and before any run with perturbed weights. The git commit that adds this file is the
timestamp. What had been seen before the commit is in section 2. Changes after the commit go at the end, with the
time and what had been seen by then.*

## 0. Question

Our page `/articles/shiu-screen-weight-noise/` (Q-080; registry SS-0075) reruns the 106-type screen of the Shiu et al.
whole-brain fly model (*Nature* 2024, doi:10.1038/s41586-024-07763-9) with every connection weight multiplied by a
lognormal factor whose spread is a measured error: σ 0.71 ("synapse size → strength", Holler et al. 2021, our Q-078)
and σ 0.89–1.12 ("synapse count → EPSP" in the fly, our Q-082). It changes 3.5–6 of 106 predictions. All 106 are
**activation** predictions ("this type drives MN9").

Erez Shilo's preprint (Zenodo, 10 November 2026, doi:10.5281/zenodo.24117929; row C44 of our census Q-026, not cited
on the Q-080 page) applied the same kind of noise (one mean-1 lognormal factor per connection) to his own NumPy
re-implementation of the model and reports that the two **suppression** predictions of the paper — sugar + bitter and
sugar + Ir94e silence MN9 — are the first to fail: "at σ = 0.25 two of five copies lost the suppression by Ir94e, and
at σ = 0.5 none kept all seven". His copies were scored on 6 trials of 1 s, and his sweep has no rerun of the intact
brain with new random input.

**Question: with the authors' own code, 30 trials, our existing Q-080 weight draws and no-noise reruns, are the two
suppression predictions lost under weight noise of the measured size, and is the intact model's suppression clear of
the threshold by more than trial-to-trial noise?**

## 1. Inputs

| What | Where | Check |
|---|---|---|
| Model code, connectivity and completeness files (FlyWire v630) | `~/second-substrate-runs/q080/external/` (Q-080's copies, from `philshiu/Drosophila_brain_model` at commit `91bdd1e`) | SHA-256 pinned in `/files/shiu-screen-baselines/inputs.py`; checked at the start of every run |
| Neuron lists | the authors' `figures.ipynb` at the same commit (cells 23–28, Fig. 3a/3b): `neu_sugar` (21 neurons, right labellar sugar GRNs), `neu_bitter` (21), `neu_ir94e` (18), `id_mn9 = 720575940660219265` ("# left") | SHA-256 of `figures.ipynb` `33cd73c0b4b4a291c51b7bab639c4fa28978e49e111ff0d6adbca5687addb84c`; lists copied into `data/neurons.json` by a script and compared with Shilo's `cache/neurons.json` |
| Weight draws | regenerated from Q-080's `noise.py` (seed `20261208000 + 100·arm + k`; A = 1, B = 2, F = 4, H = 5) — the same draws as Q-080 | SHA-256 of every regenerated connectivity file compared with `connectivity_sha256` in Q-080's `runs/log.jsonl` |
| Python environment | Q-080's `.venv` (Python 3.12; numpy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, brian2 2.10.1, joblib 1.6.0) | — |

Comparison of neuron lists, already done before this commit (section 2): the three groups and `id_mn9` in Shilo's
`cache/neurons.json` are identical (same IDs, same order) to the authors' `figures.ipynb`. If the comparison script
disagrees, the difference is recorded; our runs use the authors' lists.

## 2. What was seen before this commit

- The ideas-run probe (`PROBE-ideas-run.md`, `probe_ideas_run.out`): Shilo's per-copy MN9 rates (6 trials). Intact:
  sugar 67.7 Hz, bitter/sugar 0.05, **Ir94e/sugar 0.30**. Noise σ = 0.5: Ir94e/sugar 0.49–0.83, bitter/sugar
  0.25–0.72; σ = 1.0: Ir94e/sugar 0.53–0.92, bitter/sugar 0.44–0.88; sugar → MN9 52–119 Hz up to σ = 1.0. These
  numbers have been seen and motivate the task.
- Shilo's analysis code (`src/analyze.py`): his rule — sugar holds if its MN9 rate is at least 0.5 × the intact rate;
  a suppression holds if sugar holds and the combined-stimulus rate is at most 0.5 × the sugar rate of the same
  (corrupted) brain; his readout is the left MN9 only (`id_mn9`). His text gives a 30-trial validation of the intact
  model: MN9 67.30 Hz at 100 Hz sugar.
- The authors' `figures.ipynb` (downloaded for the neuron lists): Fig. 3a/3b run sugar × bitter and sugar × Ir94e
  at 0–200 Hz each with `run_exp(..., neu_exc=neu_sugar, neu_exc2=<group>, params)` with `r_poi`/`r_poi2`, and read
  out `id_mn9` (left).
- **No simulation of this task has been run.** No MN9 rate under the authors' code for the bitter or Ir94e
  experiments has been looked at by this worker. Q-080's spike files (106 screen types at 50 Hz) do not contain these
  experiments.

## 3. Experiments and runs

Three experiments, each 30 trials of 1 s, with the authors' `run_exp` unchanged and `default_params` except the rates:

| Code | Stimulus | `run_exp` call |
|---|---|---|
| P1 | sugar 100 Hz | `neu_exc=neu_sugar`, `r_poi=100 Hz`, `r_poi2=0 Hz` |
| P2 | sugar 100 Hz + bitter 100 Hz | `neu_exc=neu_sugar`, `neu_exc2=neu_bitter`, `r_poi=100 Hz`, `r_poi2=100 Hz` |
| P3 | sugar 100 Hz + Ir94e 100 Hz | `neu_exc=neu_sugar`, `neu_exc2=neu_ir94e`, `r_poi=100 Hz`, `r_poi2=100 Hz` |

Runs, each = the three experiments on one connectivity file; in this order (worker's decision: the runs the stopping
rule (b) needs first):

1. **R0** — reference, unmodified connectivity.
2. **C1, C2, C3** — no weight noise, new random input (the Poisson input is unseeded in the authors' code, as in
   Q-080's arm C).
3. **A1–A8** — Q-080 arm A: one factor per connection, σ = 0.7132 (Holler et al. 2021, Q-078).
4. **B1–B3** — Q-080 arm B: one factor per synapse, averaged over the synapses of a connection, σ = 0.7132.
5. **F1, H1, F2, H2, F3, H3, F4, H4** — Q-080 arms F (σ = 1.1231, FlyWire counts, Q-082) and H (σ = 0.8921,
   hemibrain counts, Q-082), one factor per connection.

23 runs, 69 calls of `run_exp`, `n_proc = 9`. A run's perturbed connectivity file is written, its SHA-256 compared
with Q-080's log, and deleted after the run. **If a SHA-256 differs** (worker's decision): the run goes ahead only if
the factor statistics logged by Q-080 (`factor_mean`, `factor_sd_log`, `factor_min`, `factor_max`) are reproduced to
a relative 1e-12 — the factors are then the same and the file differs only in encoding; the mismatch is logged and
reported. Otherwise the run is skipped and reported.

**Readout.** Primary: the rate of the left MN9 (`720575940660219265`), spikes over 30 trials / 30 s — the neuron of the
authors' Fig. 3a/3b and of Shilo's rule. Secondary, reported in the tables without verdict sentences: the mean rate of
the two MN9 neurons (`720575940645521262`, `720575940660219265`), the measure of Q-080. Per run and experiment, the
per-trial spike counts of both neurons are saved.

## 4. Gate (kill criterion (a))

In R0: the left-MN9 rate in P1 is within 20% of 67 Hz (53.6–80.4 Hz), **and** both ratios P2/P1 and P3/P1 are ≤ 0.5.
If the gate fails, it is recorded, no further run is started, and only the correction of the Q-080 page's "nearest
earlier work" paragraph is published (Shilo 2026 named with his numbers and the caveat "6 trials, no rerun without
noise").

## 5. Rule per run (Shilo's rule, our reference)

For a run with left-MN9 rates s (P1), b (P2), i (P3) and the reference sugar rate s0 (R0, P1):

- **sugar kept** if s ≥ 0.5 · s0;
- **bitter suppression kept** if sugar kept and b / s ≤ 0.5;
- **Ir94e suppression kept** if sugar kept and i / s ≤ 0.5.

A lost suppression is reported as "lost: ratio > 0.5" or "lost: sugar response below half" (or both). Per arm: in how
many runs each suppression is kept. R0 is scored against itself (sugar kept by definition).

## 6. Trial-noise controls

- **No-noise reruns:** the ratios and verdicts of C1–C3 (and R0).
- **Bootstrap within a run** (per run, per suppression): resample the 30 trials with replacement, independently in P1
  and in P2 (P3), 10,000 replicates, `numpy.random.default_rng(20261210 + run index in the schedule)`; ratio of
  the resampled mean rates; 95% percentile interval, and the share of replicates in which the suppression would be
  lost by the rule of section 5 (sugar kept is judged against the fixed s0).
- **Six-trial subsamples** (worker's decision, secondary, descriptive only): per run, 10,000 draws of 6 of the 30
  trials without replacement, independently per experiment (same generator as the bootstrap, after it); the share in
  which the suppression would be lost by the rule of section 5. This puts a number on how often Shilo's six-trial
  estimate could call a run "lost" when 30 trials call it "kept", and the reverse. No verdict sentence is built on it.

## 7. Wording rule (fixed now; applied per suppression, P2 and P3, and per noise arm A, B, F, H)

"Majority" = more than half of the runs of the arm (A: ≥ 5 of 8; B: ≥ 2 of 3; F, H: ≥ 3 of 4). "No-noise runs" = R0
and C1–C3. In this order, the first that applies:

1. **"The trial noise of the model can explain Shilo's loss"** — if the suppression is lost in at least one no-noise
   run, **or** the bootstrap 95% interval of R0's ratio includes 0.5. (For the arm sentences: the arm result is then
   reported as counts only.)
2. **"The suppression does not survive weight noise of this size"** — if it is lost in a majority of the runs of the
   arm **and** kept in all four no-noise runs.
3. **"The suppression survives in all n runs of this arm"** — if it is kept in every run of the arm and in all four
   no-noise runs (worker's addition to the task's rule; the task's text has only 1, 2 and 4).
4. Otherwise: **"not distinguishable with this number of runs"**, with the count "kept in k of n".

Arms are reported in separate sentences; comparisons between arms are numbers only, without conclusions (3–8 runs).
The sugar activation (P1) is reported as counts ("kept in k of n"), without a wording rule. The secondary readout
(both MN9 neurons) and the six-trial subsamples are reported, not worded.

What this does not show, to be said on the page: the noise sizes are transferred from other measurements (Q-078 from
mouse cortex, Q-082 from fly count–EPSP pairs) as assumptions, as on the Q-080 page; two suppression experiments at one
pair of rates (100 Hz / 100 Hz) are not the model's whole inhibitory behaviour; 3–8 runs per arm.

## 8. Stopping and ceilings (kill criteria (b), (c))

- No run starts after **2026-12-11 12:00 UTC** (the Q-030b window begins 2026-12-11 20:00 UTC). If R0, C1–C3 and arm A
  are not all done by then, the finished runs are analysed and the rest waits until after the window.
- Ceiling: 6 hours of computation in total; no run starts after the ceiling is reached. $0.
- Any outcome is published (the task is not withdrawn because of the result).

## 9. Outputs

`results/runs/<run>.csv` (per experiment: left and right MN9 spikes per trial), `results/by_run.csv` (rates, ratios,
verdicts, bootstrap intervals and shares, six-trial shares), `results/summary.json`, `results/summary.txt`
(sentences of section 7), `runs/log.jsonl` (every step with UTC time, seeds, SHA-256 of connectivity files and
result files).

## Changes after the commit

1. **2026-12-10 01:10 UTC, after all 23 runs and the primary analysis had been seen.** The secondary readout (mean of
   the two MN9 neurons) is also scored with the rule of section 5 (against R0's two-neuron sugar rate), and the counts
   per arm are added to `summary.txt`/`summary.json` and `by_run.csv` (`both_mn9_*_verdict`). Reason: in some runs one
   MN9 neuron fell almost silent while the other kept firing (F1: 3.6 Hz against 81 Hz), so the sugar verdict depends on
   which neuron is read. Counts only; no wording sentence is built on them, and the primary row and wording are unchanged.
2. **2026-12-10, after the independent check.** Correction of section 2, not a change of method: the
   probe's line "sugar → MN9 52–119 Hz up to σ = 1.0" is wrong. Across Shilo's copies at σ 0.1 to 1.0, the sugar
   response ranged from 52.0 to 144.5 Hz (`probe_ideas_run.out`); 119.3 Hz is the maximum at σ = 0.5. Every one of them
   is still above half of his intact rate, which is what the page says. Also, in Shilo's sweep Ir94e suppression alone is
   the first prediction lost (σ = 0.25); bitter suppression also fails at σ = 0.5 (2 of 5 copies), as do other
   predictions in some copies — "the two suppression predictions fail first" in section 0 is therefore too broad.
3. **2026-12-12, before any run of Q-092 (task Q-092 in our task queue). Addendum: eight more arm-A runs, A9–A16.**
   Written before the weight draws A9–A16 exist anywhere (no factor drawn, no simulation run); the commit that adds this
   item is the timestamp. What had been seen: all Q-089 results (A1–A8: bitter suppression kept in 4 of 8, Ir94e in 2
   of 8), the Q-091 and Q-093 results on A1–A8, and the Q-093 preregistration for A9–A16
   (`/files/shiu-weight-noise/q093/PREREG-Q092-out-of-sample.md`).
   - **Runs.** A9, A10, …, A16, in this order: arm A of Q-080's `noise.py` unchanged (one lognormal factor per
     connection, σ = 0.7132), seed `noise.seed("A", k)` = 20261208100 + k. These draws were never made by Q-080, so
     there is no Q-080 log record to compare with: each run logs its seed, the SHA-256 of its connectivity file and the
     factor statistics (`factor_mean`, `factor_sd_log`, `factor_min`, `factor_max`) instead. Same three experiments
     (P1, P2, P3), 30 trials of 1 s, the authors' `run_exp` unchanged, `n_proc = 9`, one process per run. No other run
     (no new R0, C or other arm): the task's scope is fixed at 8 runs.
   - **Gate (kill criterion (a)).** R0 is not rerun. The Q-089 gate (section 4) passed on 2026-12-09/10; before A9
     starts, the model inputs are checked against the pinned SHA-256 (as in every run) and the A1 weight file is
     regenerated and compared byte for byte with Q-080's log (`Q089_SLOW=1` test). If either check fails, no run
     starts and this is recorded.
   - **Ceiling.** No run starts after 2 hours of logged computation of A9–A16 or after 2026-12-13 12:00 UTC. $0.
   - **Analysis.** `analyze.py` unchanged except that A9–A16 are appended to the schedule (so the bootstrap generators
     of the 23 earlier runs are unchanged: seed 20261210 + position in the schedule). Rule (section 5) and controls
     (section 6) unchanged. Arm A then has 16 runs.
   - **Wording for arm A with 16 runs** (section 7, n = 16, majority = 9 or more; fixed now). In this order, the first
     that applies: rule 1 as before; rule 2 "does not survive weight noise of this size" if lost in ≥ 9 of 16 and kept
     in all four no-noise runs; rule 3 "survives in all 16 runs" if kept in all 16; **rule 3a (new, for 16 runs
     only)**: "survives in most runs at this noise size (kept in k of 16)" if kept in ≥ 9 of 16; otherwise rule 4
     "not distinguishable with this number of runs" (only possible at exactly 8 of 16). The counts in A1–A8 and in
     A9–A16 are also reported separately, as description, without a sentence. Arms B, F and H are not changed.
   - *Clarification (2026-12-12, after the runs and the independent check):* "`analyze.py` unchanged except that
     A9–A16 are appended" is too narrow. The per-run analysis and the bootstrap seeds are unchanged; the reporting code
     also adds rule 3a and the separate counts for A1–A8 and A9–A16, as this item specifies. `runs/driver-q092.sh` now
     runs the A1 regeneration check itself before A9 (for replays; the original runs were preceded by the same check,
     logged at 03:06:17 UTC).
   - **What goes to the page:** the arm-A row of the table and the arm-A sentences of "Does the model still
     suppress?" are replaced by the 16-run counts and sentences; the earlier 8-run counts stay visible as the A1–A8
     part.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. On 12 December the words "pass 1" were also removed from the entry of 10 December: it followed the first pass of the independent check. We did not note this here at the time. These edits did not change any rule, numerical result or conclusion. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

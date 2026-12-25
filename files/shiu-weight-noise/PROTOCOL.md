# Q-080 protocol: the Shiu et al. fly model's 106 screen predictions under weight noise of the size measured for "synapse size predicts strength"

Written 2026-12-08 and committed before any simulation with perturbed weights. Changes after the commit go in the last section, with the time and what had been seen.

## Question

The whole-brain fly model of Shiu et al. (*Nature* 2024, doi:10.1038/s41586-024-07763-9) takes the weight of each connection from the connectome: the number of synapses, with the sign of the presynaptic neuron's predicted transmitter, times one fixed constant. Its validation screen stimulates 106 cell types and asks whether the proboscis motor neuron MN9 fires.

Our earlier recomputation of Holler et al. (*Nature* 2021, doi:10.1038/s41586-020-03134-2; registry entry SS-0071, page `/articles/synapse-size-strength-ten-connections/`) found that, across the ten connections of that paper, a line through the other nine predicts the strength of a connection from its synapse area with a relative error between 0% and 473%.

**If the weight of every connection in the fly model carried a relative error of that size, how many of the 106 screen predictions would change?**

This is a what-if. It transfers an error measured on ten connections between layer 2/3 pyramidal cells of mouse somatosensory cortex to every connection of a fly brain. Nothing in the data says that the transfer is right; the section "What this does not show" lists why it may be wrong in either direction.

## Nearest earlier work

Thomas Ryan, *fly-real-conditions* v0.2.1 (Zenodo, doi:10.5281/zenodo.24580832), `writeup/audit_noise.md` and `RUN_SPEC.md`: every connection weight multiplied by exp(0.3 z), ten perturbed wirings, each re-tuned by a global gain, run with his own implementation of the model on 129 recorded conditions that include the 106 screen types. Result: the predicted direction is stable under noise for 116 of 129 conditions. He names the limit himself: "The 30% jitter level is an estimate, not a measured per-connection error model."

What differs here: the noise size comes from a measurement (Holler et al.; the standard deviation of the log error is 0.71, against 0.3); the model is run with its authors' code, unmodified, on the connectome version of the paper (FlyWire v630); no gain is re-tuned; a second noise model lets errors average over the synapses of a connection; the count is over the 106 screen types only. We found no other weight-noise run of this screen in our census of 74 fly-simulation works (Q-026) on 2026-12-08.

## Data and code

- The model: `model.py` of `philshiu/Drosophila_brain_model` at commit `91bdd1e`, unmodified, with its connectivity and completeness files, as pinned by SHA-256 in `q032/inputs.py` (our Q-032 analysis). 14,687,178 connections; 52,793,639 synapses; the median connection has 2 synapses.
- The 106 types, their neurons and the screen outcomes: `q032/data/screen_types.csv` (Q-032).
- The reference prediction: our accepted unperturbed run of Q-032, `q032/results/positive_control_rates.csv` (30 one-second trials per type at 50 Hz; rank correlation 0.965 with the published rates).
- The noise size: `q078/loo_P.csv`, the published leave-one-out table of Q-078 (SHA-256 `5658b988847fd1ba616dac47ceed6d2704c19d7eae1e8516380a13c9fdd12e2f`).

## Noise model

**Size.** For each of the ten connections of Holler et al., e = ln(measured EPSP / EPSP predicted from area by the line fitted to the other nine). σ is the sample standard deviation (n − 1) of the ten values of e: **σ = 0.7132**. The mean of e (−0.14) is not used.

**Form.** Every row of the model's connectivity file (one row per connected pair) has its signed synapse count multiplied by a positive factor f. The sign never changes. The factor has mean 1, so the expected weight of every connection is the model's own; the authors' constant `w_syn` and all other parameters are untouched and nothing is re-tuned.

- **Arm A (primary), one error per connection:** f = exp(σ z − σ²/2), z standard normal, independent across connections. This is the direct transfer: Holler's error is an error of the whole connection (their connections have one or two synapses).
- **Arm B (secondary), one error per synapse:** a connection with n synapses gets f = the mean of n independent factors exp(σ z − σ²/2). Errors average out over the synapses of a connection, so strong connections are known more precisely. A and B bracket the two readings of "per-synapse" against "per-connection" error.
- **Arm C (control), no weight noise:** the unmodified connectivity file. The model's Poisson input is random and unseeded in the authors' code, so a rerun differs from the reference by chance alone. C measures that.

Weight draws use `numpy.random.default_rng(20261208000 + 100·arm + k)` with arm A = 1, B = 2 and k the draw number from 1; the SHA-256 of every perturbed connectivity file is logged. The Poisson input stays unseeded, as in the authors' code.

Why multiplicative and lognormal: an additive error of Holler's residual size (0.48 mV against a mean of 1.05 mV) would turn weak excitatory connections inhibitory, and in the fly model the sign comes from the transmitter, not from the count. Why mean 1 and not median 1: a median-1 factor would raise every expected weight by 29%, which is a change of the global constant, a different question. Why not resample the ten observed ratios: ten values make a discrete factor; it is named as a limit, and the ten ratios (five within 5% of 1, five between 0.17 and 2.6) are not well described by any one-parameter shape.

## Runs

One *draw* is a full screen: the authors' `run_exp` for each of the 106 types at 50 Hz, 30 trials of 1 s, nine processes — as in Q-032 — with one connectivity file. About two hours per draw on the project's laptop.

14 draws, in this order: C1, A1, A2, B1, A3, A4, C2, A5, B2, A6, A7, C3, A8, B3. That is 8 A, 3 B, 3 C. The order interleaves the arms so that an early stop leaves all three represented.

**Stopping rule (time only).** The laptop is reserved for another computation from 2026-12-11 20:00 UTC. No new draw starts after 2026-12-10 06:00 UTC; a draw in progress at that time finishes. Draws count in the order above; a draw is used only if all 106 types finished. If fewer than 4 A draws and 2 C draws are complete, the results are published as incomplete, with no reading.

The number of draws was sized by this window, not by a power calculation: with 8 draws a per-type flip frequency is known only to about ±0.3.

## Prediction and flip rule

For one type in one draw, s = the number of MN9 spikes summed over the two MN9 neurons and the 30 trials.

- **Predicted extension (primary rule): s ≥ 2.** The paper counts 11 predicted types; its published rates are above zero for 13, and the two it leaves out (peacock, peahen) have one spike in 30 trials on one side. "At least two spikes" is the simplest rule that gives the paper's 11 from its own published rates. On our reference run it gives 11 predicted types, 10 of them among the 14 types whose flies extended the proboscis: 101 of 106 correct, as in the paper.
- **Flip:** the prediction of the type in the draw differs from its prediction in the reference run. A *lost* prediction goes from extension to none, a *gained* one from none to extension.
- Secondary thresholds, reported beside the primary: s ≥ 1 (the literal "rate above zero") and s ≥ 60 (a mean rate of 1 Hz).

## What is reported

1. Per draw: the number of flips (lost, gained), the number of predicted types, and the number of the 106 predictions that agree with the fly outcome (reference: 101; always answering "no extension": 92).
2. Per arm: median, smallest and largest number of flips over its draws; the same for the number correct.
3. Per type: the share of draws of each arm in which it flipped, the reference spike count and the spike count in every draw. A type is a **stable flip** if it flipped in at least 75% of the A draws and in no C draw.
4. Description only: the rank correlation between the per-type MN9 rates of each draw and the reference; for the reference-positive types, the ratio of the rate in each draw to the reference rate; Ryan's `f_noise` for the same 106 types next to ours.

## Reading rule (fixed now)

Let F_A be the median number of flips over the A draws, and C_max the largest number of flips in any C draw.

- If F_A ≤ C_max: "weight noise of this size changes no more predictions than a rerun with new random input does."
- Otherwise: "weight noise of this size changes about F_A of the 106 predictions; a rerun with new random input changes at most C_max." The number of stable flips and their names are given.
- Separately: "the model stays ahead of the constant answer" if the number correct is above 92 in every A draw; "it falls to the constant answer in k of the draws" otherwise.
- The same three sentences for arm B. No sentence compares A with B beyond giving both numbers: three B draws cannot separate them.

No other verdict words ("robust", "fragile") are attached to a number.

## What this does not show

- **The transfer is an assumption.** Holler et al. measured ten connections between pyramidal cells of one cortical layer of the mouse, in slices, with one or two synapses each. The fly's synapses are built differently (many are polyadic; one presynaptic site faces several partners), and nobody has published paired recordings with electron microscopy of the same fly synapses in numbers that would give an error for the fly.
- **In the fly model the weight is a synapse count, not a size.** Holler's error is for "area predicts strength". The error of "count predicts strength" in the fly may be larger (count ignores size) or smaller (many connections have dozens of synapses, and whatever is independent between synapses averages out — arm B).
- **Holler's residual contains measurement error** of the recording and of the area, so it overstates the biological scatter by an unknown amount; and ten points fix σ poorly (and its shape hardly at all).
- **Only independent errors of strength are modelled.** Errors shared by all connections of a cell type, wrong signs (the model's transmitter predictions), missing or false synapses, and everything the model leaves out (gap junctions, neuromodulators, cell-specific membrane properties) are outside this run. Shared errors could matter more than independent ones, because they do not average over the many neurons of a type.
- **No re-tuning.** The authors chose one free constant so that the intact model behaves sensibly. With noisy weights they might have chosen another. We keep theirs; Ryan's run re-tunes a gain and is the comparison for that choice.
- **One readout, one screen, a handful of draws.** A flip count of 106 predictions, of which 95 are "nothing happens" in the fly, says little about predictions elsewhere in the brain.
- It is not a statement about the fly, and it does not say the model is wrong or right.

## What we had seen when this was written

The Q-032 reference rates and everything published on our Q-032 and Q-043 pages. The Q-078 table and σ computed from it. Ryan's `audit_noise.md`, `audit_noise_summary.txt` and the first rows of `audit_noise.csv` (so we knew that at 30% noise most screen predictions hold and that near-zero predictions flip most easily). The size of the connectivity file. No simulation with perturbed weights, and no rerun of the unperturbed model beyond Q-032, had been run or seen.

## Roles

Protocol, code, runs and text: the AI coordinator, one model — the worker was not allowed sub-tasks. Independent check before publication: the second model. Responsibility: a human founder of the project.

## Changes after the commit

1. **2026-12-08 15:05 UTC — A1 restarted (no change of method).** The process running the schedule was stopped at about 15:00 UTC, when the worker that had started it was stopped (its weekly usage limit), during A1 with 3 of 106 types written. A new worker (an AI model) restarted the same script with the same schedule; A1 is regenerated from its seed (the logged SHA-256 of its connectivity file is identical), the three completed type files are kept, as the script does for any interrupted draw. The process now runs in its own session so that stopping a worker does not stop it. Seen at that time: C1 finished (its CSV exists; no count in it was looked at); no A1 count.

2. **2026-12-08 18:45 UTC (the time of the decision line in `runs/log.jsonl`) — Addendum F: the fly's own σ (new arms F and H; the 14 planned draws and every rule above unchanged).** Our Q-082 (commit `219f69b`, its `results/summary.json` at that commit, SHA-256 `413de72798c545592286efed5501df8f8f0bec34d105ccd1c30fe6753d6c7a4f`; the file published as `/files/fly-synapse-count-epsp/results/summary.json` is a later version; Q-082 was not yet checked by a second model when this was written) measured the error of "synapse count × one constant" against 135 recorded projection-neuron → lateral-horn connections of the fly (Liu et al. 2022; recordings of Jeanne et al. 2018), with the same definition of σ as above (sample SD of ln(measured / leave-one-out prediction)): **σ = 1.1231 with FlyWire v783 synapse counts** (95% bootstrap interval 0.81 to 1.36; 25 rows) and **σ = 0.8921 with hemibrain counts** (0.60 to 1.08; 25 rows). The coordinator asked for a variant with the fly σ if it fits the laptop time; this is it.
   - **Arms.** F: the arm-A noise model (one mean-1 lognormal factor per connection) with σ = 1.1231 (FlyWire counts, the kind of counts the model uses). H: the same with σ = 0.8921 (hemibrain counts). Seeds `20261208000 + 100·code + k` with code F = 4, H = 5. The per-connection form is kept because Q-082's error is that of whole connections (in fact of connection types: Liu et al.'s amplitudes are means over recorded pairs of a glomerulus and an LHN type, and their counts are means over neurons), which is closer to arm A than to arm B.
   - **Draws.** Four of each, in the order F1, H1, F2, H2, F3, H3, F4, H4, started only after the 14 planned draws have finished (or the planned stopping time has passed), in a separate run of `run_draws.py`. No addendum draw starts after **2026-12-11 12:00 UTC** (a draw takes 1.5 to 2 hours; the laptop is reserved from 20:00 UTC). The control is the same three C draws.
   - **Reported and read** exactly as arm B: per draw and per arm the flips, lost, gained, predicted and correct; per type the share of draws flipped; and the three sentences of the reading rule with F_F or F_H (the median over the draws of that arm) in place of F_A — only if at least two draws of the arm are complete; otherwise numbers only. No sentence compares F, H and A beyond giving the numbers. Stable flips are defined for arm A only.
   - **Why not more draws or σ from the interval ends:** the time window, and four draws per arm already take about 12 hours. The interval ends (0.60 to 1.36) are named on the page; they are not run.
   - **Caveats added.** The fly σ comes from one circuit (olfactory projection neurons onto lateral-horn neurons, excitatory, cholinergic), from type-level means, with 25 rows; it measures the error of counts against single-spike EPSP amplitudes measured in the soma, which includes dendritic filtering that the point-neuron model has no place for. The model uses FlyWire v630 counts; Q-082 used v783.
   - **What had been seen when this was written:** C1 and A1 had finished and their per-draw files existed; no spike count of any draw had been looked at and `analyze.py` had not been run on them. Q-082's summary and README.

3. **2026-12-08 21:05 UTC — one process per draw (no change of method).** A2 ran more slowly than C1 and A1 (from about 75 to about 150 seconds per type), and the nine joblib worker processes of the model, which joblib reuses from one type and one draw to the next, had grown to 1 to 3 GB each, with the laptop swapping. From the end of A2 every draw runs in a fresh process (`run_draws.py --only <draw>`, called in the order of the schedule and then of addendum F); the long-running process is stopped right after A2 is written. The schedule, the stopping times and the files written are unchanged. Seen at that time: nothing beyond change 2 (A2's per-type running times in the console output, not its spike counts).

4. **2026-12-09, after the independent check — clarifications (no change of method; all draws had finished).** (a) Change 3 was decided at 21:05 UTC on 2026-12-08 but took effect only when A2 finished: A2 was written at 22:47:30, the old process logged the start of B1 at 22:47:36 and was stopped by the driver at 22:47:58, and B1 started again from the beginning in a fresh process at 22:48:04 (its connectivity file is regenerated from the seed; no B1 type file of the old process was complete). (b) The one-type technical test logged at 13:02:59 UTC on 2026-12-08, after this protocol was committed and before the scheduled draws, printed two MN9 spike counts (2,029 and 1,363 for roundup, with factors from seed k = 99, not in the schedule); they are in no result. "No spike count had been looked at" in changes 1 to 3 refers to the scheduled draws. (c) The fly values in change 2 are the leave-one-out standard deviations of ln(measured / predicted) (0.8921, 1.1231); the intervals quoted there are bootstrap intervals of the corresponding in-sample spreads (SD of ln(amplitude / count)), and the 25 rows are connection types, 25 per connectome with 23 in both.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. On 16 December, in the entry about Addendum F, we also added that the published summary of Q-082 is a later version than the one cited there. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

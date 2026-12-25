# Protocol: does the model's advantage over the geometric baselines (Q-083b) survive weight noise of the published size (Q-080)? (fly)

*Task Q-088 (in our task queue). Written 2026-12-09 by the Q-088 worker (an AI model), before any bootstrap
interval or verdict for a noise draw was computed. The git commit that adds this file is the timestamp. What had
been seen before the commit is listed in section 2. Changes after the commit are listed at the end with a date and a
reason.*

## 0. Question

Two published results of ours have not been put together:

- **Q-083b** (`/articles/shiu-screen-results/`, section "Geometric baselines"): on the 106 screened types (14
  positives) the Shiu et al. model ranks the screen better than overlap of a type's output synapses with the inputs
  of MN9 (`O_frac_5`) by average precision (AP: +0.45, 95% interval +0.19 to +0.61) and is not distinguishable from
  it by AUROC (+0.07, −0.05 to +0.18); verdict rule 3 of Q-083b.
- **Q-080** (`/articles/shiu-screen-weight-noise/`): weight noise of the size that separates synapse size from
  strength in Holler et al. 2021 (lognormal σ 0.71 per connection) or synapse count from EPSP in the fly (σ 0.89–1.12,
  Q-082) changes 3.5–6 of the 106 model predictions.

Overlap does not use weights, so weight noise cannot touch it; the model does. **Question: does the model's
advantage over geometry hold when the weights carry an error of the size a scan would read them with?**

## 1. Inputs (all already committed; no network, no simulation)

| File | What is used |
|---|---|
| `/files/shiu-weight-noise/results/by_type.csv` | per type: `reference_spikes` (our accepted unperturbed Q-032 run) and `spikes_<draw>` for the 22 draws A1–A8, B1–B3, C1–C3, F1–F4, H1–H4 (MN9 spikes, both MN9 neurons, summed over 30 trials) |
| `/files/shiu-weight-noise/results/draws/<draw>.csv` | used only to check that `spikes_<draw>` = `spikes_mn9_left` + `spikes_mn9_right` (the original header names; see change 3 for the current root-ID names) |
| `/files/shiu-screen-overlap/results/overlap_by_type.csv` | table order, `type`, `label`, `O_frac_5`, `O_gauss_5`, `model` (Q-032's model column = published Shiu 50 Hz MN9 rate), `P2` |
| `/files/shiu-screen-signed-overlap/results/signed_by_type.csv` | `S_frac_5` |
| `/files/shiu-screen-baselines/metrics.py` | AP, AUROC, paired stratified bootstrap (10,000 replicates, seed 20261211), interval — loaded by path, unchanged |

Arms of Q-080 (its `PROTOCOL.md`): A — one lognormal error per connection, σ 0.7132 (Holler et al. 2021); B — one
error per synapse, averaged over the synapses of a connection; C — no weight noise, rerun only (control for the
randomness of the Poisson input); F — σ 1.1231 (FlyWire counts, Q-082); H — σ 0.8921 (hemibrain counts, Q-082).

Rows are taken in Q-083b's table order (the bootstrap's draw order depends on it). Types are joined by name.

## 2. What was seen before this commit

The ideas-run probe (`PROBE-ideas-run.md`, `probe_ideas_run.out`) computed **point values only** (no bootstrap, no
verdict): Q-080's reference run scored by its spike counts has AP 0.728 / AUROC 0.851 (Q-083's model row: 0.7215 /
0.8494); per draw AP 0.58–0.75 and AUROC 0.75–0.85; AP of the model above the AP of every geometric baseline in all 22
draws; AUROC in arm A below `O_gauss_5`'s 0.820 in 6 of 8 draws and below `O_frac_5`'s 0.778 in 2. These numbers have
been seen. Nothing below (rows, baselines, wording rule) was chosen after them beyond what the task text already
fixed before the probe was written up (the task text is the ideas-run worker's; this worker adds only the decisions
marked "worker's decision").

## 3. Model score per draw

The model's score of a type in a draw is its MN9 spike count in that draw (`spikes_<draw>`, both neurons, 30 trials).
Higher = more likely to extend the proboscis. Ties are handled by `metrics.py` (AP: tied scores are one threshold;
AUROC: ties count 0.5). Many types have 0 spikes; that is part of the score, as in Q-080.

**Gate.** From Q-080's reference run (`reference_spikes`), the same measure must reproduce Q-083's model AP and AUROC
(0.7215 / 0.8494) within 0.01 each. The two scores differ by construction: Q-083 used Q-032's `model` column, the
published Shiu rates (Supplementary Table 3, mean of the two MN9 neurons at 50 Hz); `reference_spikes` is our own
simulation of the same model (Q-032's positive control, mean rate × 30 trials, both neurons). Both reference rows
are computed and reported, with their bootstrap against `O_frac_5`. If the gate fails, the difference is described
(kill criterion (a) of the task if it cannot be explained in one attempt) and per-draw rows are still computed but
published only as described there.

## 4. Rows

For each of the 22 draws and for the two reference scores (published rates; our reference run):

- **Primary row.** Paired stratified bootstrap over types (Q-032's `metrics.paired_stratified_bootstrap`, same
  replicates and seed as Q-083b) of model − `O_frac_5`: ΔAP and ΔAUROC with 95% percentile intervals; point AP and
  AUROC of the model. Verdict by Q-083b's rule (section 5 of its protocol, first rule that holds): (1) both upper
  bounds below +0.10 → "overlap ranks the screen no worse than the model"; (2) both lower bounds above 0 → "the model
  ranks the screen better than overlap"; (3) `O_frac_5` − constant has AUROC lower bound above 0 → "overlap ranks
  above chance; the model is not distinguishable from it"; (4) "not distinguishable on this sample". The
  `O_frac_5`-minus-chance interval does not depend on the draw; it is recomputed once and must equal Q-083b's.
- **Secondary rows.** The same differences (ΔAP, ΔAUROC, intervals) of the model against `O_gauss_5` (the best
  geometric baseline by AUROC) and against P2 (Q-032's path predictor).
- **Reference only.** The same against `S_frac_5` (signed overlap; post hoc in Q-083c) — reported, no conclusion.

Per arm: number of draws with ΔAP lower bound above 0, with ΔAUROC upper bound below 0, with ΔAUROC lower bound above
0, and the count of each verdict — for every comparison.

## 5. Wording rule (fixed now)

Per arm A, F, H, one sentence each:

- AP: "the model's advantage over overlap by AP survives noise of this size" — **only** if the lower bound of ΔAP
  (model − `O_frac_5`) is above 0 in **every** draw of the arm; otherwise "holds in k of n draws".
- AUROC: "the model and overlap are not distinguishable" — unless in some draw the upper bound of ΔAUROC is below 0;
  then "in k draws overlap ranks better". If in some draw the lower bound of ΔAUROC is above 0, that is reported as a
  number ("in k draws the model ranks better by AUROC"), not as a change of the published verdict.
- The same two rules for `O_gauss_5` and P2, as secondary sentences; for `S_frac_5` numbers only.
- Arm C is a control: does one rerun of the random input alone change the verdict? Reported as such.
- Arm B (worker's decision: the task names A, F, H and C only): numbers in the table and one sentence of numbers, no
  separate conclusion — averaging over synapses shrinks the error of a connection, so it is the weakest noise.
- Comparing arms with each other: numbers only, no conclusion (3–8 draws per arm).
- The bootstrap interval is over the sampling of types; the draws show the spread over weight errors. No sentence
  turns the count of draws into a probability.

## 6. Kill criteria (from the task)

(a) The gate fails and the difference cannot be explained in one attempt → one sentence on the Q-080 page that the
comparison is not reconciled, without numbers. (b) Some of the 106 types have no score in `by_type.csv` → compute on
the common types only if there are at least 100 of them with at least 12 positives, else stop. (c) Ceiling 3 hours,
$0. An outcome on the merits does not stop the task: either outcome is published.

## 7. Tests (`test_q088.py`)

1. Known answers of AP and AUROC on small hand-made examples (via the imported `metrics.py`).
2. With Q-083b's `model` column, the script's bootstrap reproduces Q-083b's `bootstrap.csv` row model − `O_frac_5`
   (ΔAP +0.4486 [+0.1850, +0.6134], ΔAUROC +0.0714 [−0.0532, +0.1848]) and its `metrics.csv` points.
3. `spikes_<draw>` in `by_type.csv` equals the sum of the two MN9 columns in `draws/<draw>.csv` for every draw.
4. The 106 types join without loss; 14 positives.

## 8. Running

One command: `nice -n 19 python3 analysis.py` (single process; Q-080's background draws on this laptop are not
touched). Outputs in `results/`: `per_draw.csv` (one row per draw × comparison), `by_arm.csv`, `summary.json`.

## Changes after the commit

1. **2026-12-09, after the first run of `analysis.py` (numbers seen).** In the first run the verdict of every
   comparison used rule 3 with the interval of `O_frac_5` against chance, as for the primary row. For the secondary
   rows (`O_gauss_5`, P2, `S_frac_5`) rule 3 now uses the interval of *that* baseline against chance, which is what
   Q-083b's rule means when "overlap" is read as "the baseline compared"; the verdict texts say "the baseline". The
   primary row, the counts of draws and the wording sentences do not change (no secondary verdict is used in a
   sentence). What changed: P2 against chance has an AUROC interval of −0.004 to +0.372, so every P2 verdict went
   from rule 3 to rule 4 ("not distinguishable on this sample"); `O_gauss_5` and `S_frac_5` are above chance and their
   verdicts are as in the first run. Reason: the first run's secondary verdict labels were
   wrong by construction, not chosen by their outcome. A test now checks that `O_frac_5` against chance reproduces
   Q-083b's `minus_chance` row.
2. **2026-12-09, after the independent check (independent pass 1, finding 4).** The generated sentences for arms B and C
   used the phrase "survives noise of this size", which section 5 reserves for arms A, F and H (B is numbers only, C
   has no weight noise). `words()` now gives B and C as numbers only (draws with the ΔAP interval above 0, with the
   ΔAUROC interval below and above 0). No number, count or verdict changed; `per_draw.csv` and `by_arm.csv` are
   byte-identical to the previous run.
3. **2026-12-10, outside this task (column rename in Q-080).** The two MN9 columns of Q-080's `results/draws/*.csv`
   were renamed from `spikes_mn9_left`/`spikes_mn9_right` to `spikes_mn9_720575940645521262`/`spikes_mn9_720575940660219265`
   (the old labels were the reverse of the authors'). The check in section 1 now reads the new names; it uses only their
   sum, so no number changes; `per_draw.csv` and `by_arm.csv` are byte-identical, and only provenance fields (time, commit, script hash) changed in `summary.json`.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

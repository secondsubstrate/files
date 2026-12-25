# Protocol: which paths carry the loss of suppression? Weight factors of the Q-080 draws against the Q-089 ratios (fly; no new simulation)

*Task Q-091 (in our task queue). Written 2026-12-10 by the Q-091 worker (an AI model), before any
weight factor of this task was regenerated and before any association between factors and Q-089 outcomes was
computed. The git commit that adds this file is the timestamp. What had been seen before the commit is in section 2.
Changes after the commit go at the end, with the time and what had been seen by then.*

## 0. Question

Q-089 (`/files/shiu-weight-noise/q089/`, published on `/articles/shiu-screen-weight-noise/`) ran the three
suppression experiments of Shiu et al. (P1 sugar 100 Hz; P2 sugar + bitter; P3 sugar + Ir94e) on the 19 weight draws
of Q-080 (A1–A8: one lognormal factor per connection, σ 0.71; B1–B3: one per synapse, σ 0.71; F1–F4: per connection,
σ 1.12; H1–H4: per connection, σ 0.89). Ir94e suppression was kept in 2 of 8 A runs, bitter suppression in 4 of 8.

**Question: in which runs did the factors on the short paths from the bitter and Ir94e taste neurons to MN9 change
the summed path weight, and does that change go with the run's suppression ratio (P2/P1, P3/P1) and with
kept/lost?** If a few strong paths carry it, the requirement on a scan is narrow (those connections); if no short
path does, the loss is spread out or runs through longer routes.

With 19 runs this is a description. No sentence will say that a path *causes* the loss (section 7).

## 1. Inputs (all already in git or on disk; no simulation)

| What | Where |
|---|---|
| Connectivity v630 (the authors' file) | `$Q080_RUN/external/2023_03_23_connectivity_630_final.parquet`, SHA-256 pinned in Q-032's `inputs.py` (`94db8c65…`) |
| Noise code and seeds | `/files/shiu-weight-noise/noise.py` (unchanged): `perturb`/`factors`, `seed(arm, k)`, `arm_sigma` |
| Check that the regenerated factors are Q-080's | Q-080 `runs/log.jsonl`, record "draw start" of each draw: `factor_mean`, `factor_sd_log`, `factor_min`, `factor_max` (relative tolerance 1e-12, the check of Q-089's `run_runs.py`) |
| Neuron lists | Q-089 `data/neurons.json` (sugar 21, bitter 21, Ir94e 18 GRNs, from the authors' `figures.ipynb`) |
| MN9 | the two MN9 neurons of Q-089: `720575940660219265` (the authors' `id_mn9`, primary readout) and `720575940645521262` |
| Outcomes | Q-089 `results/by_run.csv` (SHA-256 recorded in the log at the start of the analysis): `P2_ratio`, `P3_ratio`, `P2_verdict`, `P3_verdict` (authors' MN9); `both_mn9_*` (secondary) |

## 2. What had been seen before this commit

- All Q-089 results (by_run.csv, the published section): ratios and verdicts per run.
- The **noise-free** topology of short paths, computed once from the v630 file to decide whether direct paths exist
  (no weight factor was drawn):
  - no direct connection from any sugar, bitter or Ir94e GRN to either MN9;
  - two-step paths GRN → X → MN9 (signed weight = synapses GRN→X × signed synapses X→MN9, summed over GRNs):
    bitter: to the authors' MN9 7 intermediates, inhibitory sum −366, of which one neuron (`720575940620062288`)
    −336; to the other MN9 10 intermediates, inhibitory sum −357, largest `720575940622537477` −216, then
    `720575940620353300` −88;
    Ir94e: to the authors' MN9 3 intermediates, all excitatory (sum +11), **no inhibitory two-step path**; to the other
    MN9 7 intermediates, one inhibitory: `720575940621218694` −416;
    sugar: to the authors' MN9 13 intermediates (5 inhibitory, sums +270 / −119); to the other 25 (10 inhibitory,
    +1064 / −621).
- No factor of any draw was regenerated and no factor was compared with any outcome.

## 3. Paths and measures

Target set T = both MN9 neurons (the inhibitory two-step paths of Ir94e reach only the second MN9, and the two MN9s
are the readout of Q-089; the primary outcome stays the authors' MN9 ratio).

For a group G (sugar, bitter, Ir94e), a **path** p is a pair of rows of the connectivity file: g → X and X → t,
g ∈ G, t ∈ T, X any neuron (direct rows g → t would be one-row paths; there are none). Its noise-free weight is
w_p = n(g→X) · n(X→t) (synapse counts, column `Connectivity`); its sign is the sign of X (column `Excitatory` of the
X → t row). In a run, its multiplier is m_p = f(g→X) · f(X→t), the two factors of those rows in that run's draw.

**Measure** of a set of paths S in a run: L(S) = ln( Σ_{p∈S} w_p m_p / Σ_{p∈S} w_p ), the log of the change of the
summed two-step weight. Because every factor has mean 1 and the two factors of a path are independent, E[m_p] = 1 in
every arm, so L has no built-in offset between arms. (The card's wording "mean log-multiplier weighted by synapse
count" — Σ w_p ln m_p / Σ w_p — has expectation −σ² for a per-connection arm, −0.50 in A and −1.26 in F; since F and
H lose suppression more often, that measure would correlate with the outcome through σ alone. It is reported as a
secondary column, `L_meanlog`, not tested.)

**Sets** (fixed now):
- Family 1 (group): for G ∈ {bitter, Ir94e}: S_inh(G) = all inhibitory two-step paths from G to T; S_exc(G) = all
  excitatory ones. Four measures.
- Family 2 (single intermediates): for G ∈ {bitter, Ir94e}, rank the inhibitory intermediates X by |Σ_{g,t} w_p| and
  take the smallest prefix covering ≥ 80% of the group's inhibitory two-step weight, at most 5 per group; for each
  selected X, S(G, X) = the paths of G through X. (From section 2: bitter will give 2–3 neurons, Ir94e 1.)
- Control (not counted in any test family): sugar S_inh and S_exc.

## 4. Outcomes and runs

The 19 noise runs (A1–A8, B1–B3, F1–F4, H1–H4); the four no-noise runs have all multipliers 1 and are left out.
Bitter measures go with P2 (sugar + bitter), Ir94e measures with P3 (sugar + Ir94e). Per measure:
1. Spearman ρ between the measure and the ratio (P2_ratio or P3_ratio, authors' MN9) over 19 runs; p from 100,000
   random permutations of the ratio (numpy `default_rng(20261210)`), two-sided, p = (1 + #{|ρ*| ≥ |ρ|}) / (1 + N).
2. Kept vs lost (verdict starting with "kept" vs "lost"): difference of mean ranks expressed as the rank-biserial
   correlation r_rb; p from 100,000 permutations of the labels, same seed scheme, two-sided.

## 5. Decision rule ("distinguishable")

A measure is **distinguishable** if either of its two p-values is below 0.05 / m, where m = 2 × (number of measures in
its family): family 1 m = 8; family 2 m = 2 × (number of selected intermediates).

## 6. Reported, not tested

- The same statistics with the secondary readout (`both_mn9_P2_ratio`, `both_mn9_P3_ratio` and their verdicts).
- Spearman restricted to the runs where sugar was kept (authors' MN9).
- The sugar control measures against P2 and P3 ratios and against `sugar_rel_R0` (the last is a sanity check: the
  sugar excitatory paths should go with the sugar response).
- `L_meanlog` for every set; the noise-free concentration (share of the group's inhibitory two-step weight in the
  largest 1 and 3 intermediates).
- A per-run table: run, arm, every measure, the outcomes.

## 7. Wording rule (fixed now)

- **No measure distinguishable** (kill criterion a): one sentence on the page, "Over these 19 runs, no short path from
  the bitter or Ir94e neurons to MN9 is distinguishable as the one whose weight change goes with the loss of
  suppression", plus the noise-free concentration fact and a link to the table in the bundle.
- **Some measure distinguishable**: state the association only ("in the 19 runs, the Ir94e/sugar ratio was higher
  where the summed weight of … had fallen, ρ = …"), never "because", "causes" or "explains". If the sugar control
  measure of the same sign has |ρ| at least as large against the same ratio, add that the association is not specific
  to the bitter/Ir94e paths. If only a group measure (family 1) is distinguishable and no single intermediate is, say
  that no single intermediate is distinguishable. A link with a scan requirement is stated only as "consistent with".
- Every sentence names the number of runs (19) and that the arms differ in σ.

## 8. Stopping

(a) as in section 7; (b) ceiling 4 hours of work, $0 (regenerating 19 draws takes seconds to minutes on the CPU).
Hard stop 2026-12-11 20:00 UTC (Q-030b window): unfinished work is committed and reported as paused.

## Changes after the commit

1. *2026-12-10, after the results and the independent check (independent pass 1).* Section 3 says that L "has no built-in
   offset between arms". That is wrong: E[W'/W] = 1 in every arm, but E[ln(W'/W)] is not 0 and depends on σ and on
   how many paths the set has; for a set with one path (bitter via `720575940620353300`) it is −σ² in the
   per-connection arms. The tests were not changed; the page identifies the pooled arms, and the README explains why the tests do not
   isolate a within-arm association. Also: "inhibitory"/"excitatory" in section 3 means the sign of the last connection
   (X → MN9), as the definition there says; the first connection can have either sign.
2. **2026-12-12, before the draws A9–A16 exist (task Q-092). Addendum: the same analysis with the eight new arm-A
   draws.** The list of runs becomes the 19 earlier noise runs plus A9–A16 (27 runs; Q-089 `results/by_run.csv` after
   Q-092). Nothing else changes: the same path sets (chosen from the noise-free graph), the same measures, the same two
   tests per measure with the same permutation seed, the same m per family (family 1 m = 8; family 2 m = 2 × the
   number of selected intermediates) and threshold 0.05 / m, the same wording rule (section 7, with "19 runs" replaced
   by the number of runs used). The factors of A9–A16 are regenerated with `noise.py` and checked against the factor
   statistics in the Q-092 records of Q-089's `runs/log.jsonl` (record "run start" of each run), relative tolerance
   1e-12, in place of Q-080's log. If fewer than 8 new runs exist, the analysis uses those that exist (stated).
   The page paragraph "Which connections carry the loss?" changes only if the decision (any measure distinguishable or
   none) changes; the numbers in it are updated in any case.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

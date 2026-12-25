# Protocol: the one free parameter of the Shiu fly-brain model (W_syn = 0.275 mV per synapse) against measured single-connection EPSPs of 135 lateral-horn connections (Jeanne et al. 2018; Liu et al. 2022)

*Task Q-082 (in our task queue). Written 2026-12-08. The git commit that adds this file is the timestamp; it precedes the analysis scripts and every number in sections 4–6. What we had already looked at or computed before writing it is listed in section 2, in full. Changes after the commit are listed at the end with a date and a reason.*

## 0. What is being checked

The whole-brain model of Shiu et al. (*Nature* 634, 210–219, 2024, doi:10.1038/s41586-024-07763-9) is a leaky integrate-and-fire network on the FlyWire connectome. The weight of a connection is (number of synapses) × W_syn, with sign from the predicted transmitter. Methods: "W syn = 0.275 mV (free parameter; synaptic weight, that is, how much each synapse influences downstream membrane potential)"; "We chose W syn such that activation of sugar GRNs at 100 Hz resulted in roughly 80% of maximal MN9 firing". Everything else (τm = 20 ms, synaptic τ = 5 ms, rest −52 mV, threshold −45 mV) is taken from earlier work.

The assumption under test is **"weight = synapse count × one constant"**. It is not a criticism of the authors: W_syn was set by behaviour, not by single-synapse physiology, and the model does not claim it equals a somatic PSP.

The measurement: Liu, Davoudian, Lizbinski and Jeanne, "Connectomic features underlying diverse synaptic connection strengths and subcellular computation", *Curr Biol* 32, 559–569 (2022), doi:10.1016/j.cub.2021.11.056. They matched mean unitary EPSP (uEPSP) amplitudes of 135 projection-neuron → lateral-horn-neuron (PN → LHN) connection types, recorded by Jeanne et al. (*Neuron* 2018) with two-photon optogenetic stimulation of single PNs, to the hemibrain connectome, and report that amplitude increases linearly with synapse **density** (synapse count / LHN surface area): r² = 0.77, p = 1.0 × 10⁻⁴³ (Figure 3A). They do not report how much synapse **count** alone explains, nor an out-of-sample prediction error.

Two questions:
1. What prediction error does "count × constant" give for amplitude, with one connection left out at a time? What is σ = SD of ln(measured / predicted) — the fly counterpart of the mouse σ = 0.71 (Holler et al. 2021, our Q-078) that Q-080 transfers to the fly model?
2. What PSP per synapse do the data imply, and is it compatible with the peak PSP that one synapse produces in the model's point neuron?

## 1. Data

**Primary: Table S3 of Liu et al. 2022**, in the journal's Supplemental Information PDF (`1-s2.0-S0960982221016420-mmc1.pdf`, https://ars.els-cdn.com/content/image/1-s2.0-S0960982221016420-mmc1.pdf, served without subscription or account; downloaded 2026-12-08; SHA-256 `f7c693deb13c8f7522a0ee58cd39e703d40661ee3c59fd090f2cc08a85afbf28`). 156 rows (12 PN glomeruli × 13 LHN types), columns: mean number of synapses (hemibrain), LHN surface area (µm²), mean synapse density (µm⁻²), mean EPSP amplitude (mV); 21 rows have amplitude "NaN" and are excluded by the authors, leaving 135. The table is read with `pdftotext -layout` (poppler). Table S2 (`1-s2.0-S0960982221016420-mmc2.xlsx`, same address pattern, SHA-256 `c1797bb29fa7aa2a9617b623aabf0e6debf453c4b35fd4b1005a22f6bede4e87`) maps each Jeanne LHN type to hemibrain body IDs and types; it is used only for the FlyWire row (section 5).

The PMC copy (PMC8825683) offers the same files behind a proof-of-work browser check; we do not use it. We do not republish the authors' files; the scripts download them and check SHA-256. The 135 rows we analyse are published in our results table (a prediction error cannot be shown without the values it is computed from), as in Q-078.

**Secondary: FlyWire v783 synapse counts** for the same type pairs (section 5): `Connectivity_783.parquet` from the Shiu et al. model repository (commit `91bdd1e7dcf193f3e7ca5a8933497fcef63b7960`, SHA-256 `efeb23fb99098e9c390f6869969b2a121a2ee92c833cfc45ecb2c1d8e1af0347`) and `Supplemental_file1_neuron_annotations.tsv` of Schlegel et al. (flyconnectome/flywire_annotations, commit `a83b2776d60d5764cef36b927f5f9679c16c47a2`, SHA-256 `b214970b55d2fbe0853bba536fdcb9e28730f4eb7ab06f600491df795da683cd`). Both hashes were pinned in Q-025 on 2026-12-06. The hemibrain is not queried (neuPrint needs an account).

**Model parameters:** `model.py` of the same commit (SHA-256 `fc45837d7122c6ce2a7f3f2f23c515992e4b232aadb919efabb72337fac88e4e`, pinned in Q-032); the script reads t_mbr, tau and w_syn from it and stops if they are not 20 ms, 5 ms and 0.275 mV.

## 2. What we had seen before this protocol

During the feasibility probe (2026-12-08, about one hour) we:
- downloaded the Supplemental PDF and Table S2, extracted the text of Table S3 and printed it in full (so every value was seen);
- read the open PMC text of the article (STAR Methods included) and the Shiu et al. Methods on nature.com;
- computed, to check the reproduction gate and the size of the subsets: Pearson r² of the tabulated density against amplitude over the 135 rows = **0.765** (recomputed density count/area: 0.766); Pearson r² of **count** against amplitude = **0.621**; 73 rows with zero synapses and zero amplitude; 29 rows with amplitude > 0, of which 4 have zero synapses — so **25 rows** have both amplitude > 0 and count > 0; hence 33 rows have count > 0 and amplitude 0;
- computed from the model's equations alone (no data) the peak of the PSP of one synapse: 0.15749 × W_syn = **0.04331 mV** (derivation in section 6).

Not computed before this commit: any leave-one-out prediction, any value of σ, any per-synapse PSP or its median, any bootstrap, anything with FlyWire counts. We also had not opened the FlyWire files for this task.

Repeat novelty search (Keenable, 2026-12-08, three queries): no published leave-one-out or log error for synapse count on these data, and no comparison of W_syn with these measurements. Nearest: Liu et al. themselves (density, r²; a single-compartment model fit with RMS error 0.95 mV); a dispatch by Ganguly and Litwin-Kumar (Curr Biol 2022, doi:10.1016/j.cub.2021.12.037) noting that models commonly assume a linear count → PSP relation; a software page (flymsg) that computes the 0.043 mV peak from the model equations, without data. Kill criterion (b) is not met.

## 3. Reproduction gate

Pearson r² of tabulated density vs amplitude, 135 rows: must be within 0.03 of 0.77. (Probe value 0.765: passes.) If it failed, we would describe the discrepancy and stop.

## 4. Question 1: prediction error of "count × constant" (primary: hemibrain counts of Table S3)

Notation: for row i, n_i = mean synapse count, d_i = density, y_i = mean amplitude (mV). All 135 rows unless stated.

Predictors, each fitted without row i and then applied to row i (leave-one-out, LOO):
- **(C) count × c** — the model's assumption: c = Σ n y / Σ n² over the other 134 rows (least squares through the origin).
- **(D) density × c** — Liu's variable, through the origin, same fit.
- **(M) mean** — the mean amplitude of the other 134 rows (no anatomy).

Rows reported for each predictor: LOO R² = 1 − Σ(y − ŷ)² / Σ(y − ȳ)²; LOO RMSE (mV); in-sample Pearson r² (for C: count vs amplitude, the number the paper does not give).

**σ (the main new number):** on the 25 rows with y > 0 and n > 0, e_i = ln(y_i / ŷ_i) with ŷ_i the LOO prediction of (C); σ = sample SD (n − 1) of the e_i — the same definition as Q-080's σ = 0.7132 (Q-080 PROTOCOL, "Size"). The mean of e is reported, not used. Also reported: σ for (D) on the same rows (how much of the scatter is LHN size), and the share of the 25 rows with |e| > ln 2 (off by more than twofold).

**The rows a ratio cannot score**, reported separately and not hidden:
- the 33 rows with n > 0 and y = 0 (no response seen): how many have a (C) LOO prediction above 0.38 mV, the smallest non-zero amplitude in the table (a data-defined stand-in for "would have been detected"; Liu et al. give no detection limit);
- the 4 rows with n = 0 and y > 0 (a response with no hemibrain synapse): listed by name.

**Bootstrap:** 10 000 resamples of rows with replacement, seed 20261208 (Python `random.Random`), percentile 95% intervals. For σ: resample the 25 rows; within a resample, σ = SD of ln(y/n) (for a predictor through the origin, the LOO σ differs from this only through the small leave-one-out change of c; both point values are reported). For in-sample r² of count and density: resample the 135 rows.

**Comparison with Q-080's σ = 0.71 (rule fixed now).** The fly σ "differs by more than twofold" if σ_fly > 1.42 or σ_fly < 0.355. Because σ rests on 25 rows — fewer than the 30 below which the task's kill criterion (c) forbids a conclusion about fly σ — we apply the stricter form: a dated line goes on the Q-080 page (after that page is published) only if the **whole** 95% bootstrap interval of σ_fly lies outside [0.355, 1.42]. Otherwise the page reports σ_fly with its interval and says the twofold test is not passed or not decidable. Reason: kill criterion (c) was written for losses in type matching, but its purpose (no conclusion about σ from fewer than 30 connections) applies equally to rows lost to zero amplitudes; the interval rule keeps a clear result reportable without leaning on the point value.

## 5. FlyWire counts (secondary; the model's own connectome)

The model counts synapses in FlyWire, not in the hemibrain, and the two reconstructions detect synapses at different densities. So for question 2 the per-synapse PSP must also be expressed per FlyWire synapse.

Mapping, fixed now:
- **LHN type** (Jeanne name, e.g. L12): the set of hemibrain types of the body IDs listed for it in Table S2. A FlyWire neuron belongs to it if any comma-separated entry of its `hemibrain_type` is in that set.
- **PN** of glomerulus G: FlyWire neurons with `cell_class` = `uPN` (if the file names the class differently, the equivalent uniglomerular PN class) and `cell_type` starting with `G_` (e.g. `DM1_lPN`).
- **Count** for an LHN neuron: sum of `Connectivity` (synapses) of all edges from PNs of G **on the same `side`**. Pair value = mean over all FlyWire neurons of the LHN type (zeros included), mirroring the paper's mean over matched hemibrain neurons.
- A pair is lost if its LHN type or glomerulus has no FlyWire neuron. If more than 45 of the 135 rows are lost (a third), the FlyWire rows are reported for the retained rows with that fact in the table caption; if fewer than 90 rows remain, no headline uses them.

Rows: ratio Σ FlyWire count / Σ hemibrain count over the 135 rows; Pearson r² of FlyWire count vs amplitude; σ (as in section 4, LOO, with its bootstrap) on rows with y > 0 and FlyWire count > 0; the PSP per FlyWire synapse (section 6).

## 6. Question 2: PSP per synapse vs the model

**Model.** dv/dt = (v₀ − v + g)/τm, dg/dt = −g/τ, a presynaptic spike adds w = n·W_syn to g. From rest, one synapse gives v(t) − v₀ = W_syn · τ/(τm − τ) · (e^(−t/τm) − e^(−t/τ)), peak at t* = τm·τ/(τm − τ) · ln(τm/τ) = 9.24 ms, peak value **0.15749 · W_syn = 0.04331 mV**. The script computes it in closed form and checks it by Euler integration (dt = 0.001 ms) to 10⁻⁶ mV.

**Data.** Per-synapse PSP q_i = y_i / n_i on rows with y > 0 and n > 0. Reported: median of q with bootstrap 95% interval (10 000, same seed); the through-origin slope c of (C) on all 135 rows (mV per synapse, zeros included) with its bootstrap interval. Both with hemibrain counts (primary) and FlyWire counts (secondary).

**Comparison rule.** The model value 0.04331 mV is "compatible" with the data if it lies inside the 95% interval of the median q; otherwise we report the ratio median q / 0.04331 and which side it falls on. The same is printed against W_syn = 0.275 mV itself, because readers may take W_syn for a PSP size. For question 2 the headline uses FlyWire counts (the model's units) if at least 90 rows are retained in section 5; otherwise hemibrain counts, with that said.

## 7. What the result does not show (to appear on the page)

One system: excitatory cholinergic PN → LHN connections of the lateral horn. Amplitudes are measured at the soma, in an ex vivo preparation; the physiology (Jeanne et al.) and the connectome (hemibrain; FlyWire) come from different flies. The tabulated amplitudes are means over recordings in which a missing response counts as zero. Inhibitory synapses and other brain regions are outside these data. W_syn was set from behaviour and need not equal a somatic PSP: the check concerns the assumption "weight = count × constant", not the authors' choice. Liu et al. show that location of synapses (axon vs dendrite) matters too; our predictors ignore it as the model does.

## 8. Run

`sh run_all.sh`: unit tests, then `analysis.py` (standard library; needs `pdftotext` for Table S3; downloads the two journal files and checks hashes), then `flywire_counts.py` (needs pandas and pyarrow; reads the two FlyWire-side files from `external/` and checks hashes). Seconds. No simulation of the model is run.

## Changes after the commit

- 2026-12-08, before any number of sections 4–6 was computed: the Euler check of the model PSP peak uses dt = 0.0001 ms (not 0.001 ms). Reason: the unit test showed that forward Euler at dt = 0.001 ms is off by 2 × 10⁻⁶ mV at W_syn = 0.275 mV, more than the 10⁻⁶ mV tolerance; the closed-form value, which is the one used, is unchanged.
- 2026-12-08, after the hemibrain rows of sections 4 and 6 had been computed (`results/summary.json`, commit following this one) and before any FlyWire synapse count was computed: the FlyWire mapping of section 5 is amended, because the annotation file does not use the labels the original rule assumed. What we looked at: the values of `cell_class`, `cell_sub_class`, `cell_type`, `hemibrain_type` and `top_nt` for the neurons concerned (no connectivity). Found: (i) PNs have `cell_class` = `ALPN` and `cell_sub_class` = `uniglomerular`, not `uPN`; (ii) four glomeruli (DM4, DP1m, VL2a, VL2p) also have ventral PNs (`_vPN`) with `top_nt` = `gaba` — inhibitory neurons that the recorded, excitatory PN of the glomerulus is not; (iii) `hemibrain_type` is empty where FlyWire's `cell_type` already is a hemibrain type, and FlyWire often names the parent type (e.g. `LHAV6a3`) where the hemibrain splits it (`LHAV6a3_a`), or writes `LHAV2b2a` for `LHAV2b2_a`. Amended rule: **PN** of glomerulus G = `cell_class` `ALPN`, `cell_type` starting with `G_`, `top_nt` = `acetylcholine`. **LHN** type = union over its listed hemibrain types t of: FlyWire neurons any comma-separated entry of whose `cell_type` or `hemibrain_type` equals t or t without its underscore (`LHAV2b2_a` → `LHAV2b2a`); if there is none for t, neurons with an entry equal to t's parent (t without a trailing `_` + letters, e.g. `LHAV6a3`). Parent matches pool subtypes that the hemibrain separates, so those pairs are coarser; the output lists, for every LHN type, which rule matched. Everything else in section 5 is unchanged.
- 2026-12-08, after all rows above had been computed: one **exploratory** row is added and labelled so on the page. The protocol's twofold share uses the constant c fitted through the origin on all rows, which the many connections with synapses but no response pull down, so the responding connections are under-predicted on average (mean of e = 0.89 with hemibrain counts). The added row is the share of the responding rows whose y/n is more than twofold from the median y/n of those rows — the scatter without that shift. It is not part of any rule.
- 2026-12-09, after the independent check (independent pass 1; records kept in our working repository): two omissions in the code are corrected; no rule changes. (i) The bootstrap intervals of the in-sample r² of count and density, promised in section 4, had not been computed; they are now (count 0.38–0.85, density 0.54–0.91). (ii) For the FlyWire rows the "detected" threshold had been taken as the smallest non-zero amplitude of the mapped subset (0.62 mV) instead of the whole of Table S3 (0.38 mV), as section 4 says; both now use 0.38 mV (FlyWire: 8 of 46 silent connections predicted above it, before 6). The bootstrap interval of σ is, as section 4 specifies, that of SD of ln(y/n) (point values 0.87 hemibrain, 1.12 FlyWire); the page now states this next to the leave-one-out σ.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

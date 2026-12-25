# Protocol: does the connectome's edge over a shuffled connectome depend on distance? (Creamer et al. model, *C. elegans*)

*Task Q-030 (in our task queue). Written 2026-12-07, before any model score was computed and before any STAM value was looked at. The git commit that adds this file is the timestamp. Before writing it we only checked design-level facts that do not involve response values: all 154 model neurons have atlas coordinates; the number of measured pairs per distance interval (below); the shape of the published model files. Changes after the commit are listed at the end with a date and a reason.*

## 0. What is being tested

Creamer, Leifer & Pillow, bioRxiv 10.1101/2024.09.22.614271 (v4, 18 May 2026), fit a linear dynamical model of 154 head neurons whose weights are non-zero only between neurons connected in the connectome. In v4 its predicted stimulus-triggered average maps (STAMs) correlate with held-out measured STAMs "82% as well as the reproducibility of the perturbation data themselves"; v3 (26 Sep 2025, the version in PubMed/PMC) says 92%. A model fit to a shuffled connectome (rows and columns of the binary connection matrix permuted, i.e. neuron labels permuted) does "much worse".

R. Ravi (https://www.rohitravi.com/projects/neural-control, September 2026; code not public) claims that the connectome's advantage over a shuffled connectome lies within about 10 µm of the stimulated neuron and that far away it predicts nothing. A label shuffle destroys the strong distance dependence of real wiring (neighbours are more often connected), so a model on the real connectome could beat the shuffle by knowing *who is near whom* rather than *who is wired to whom*.

Question: in the published models, is the real-connectome model better than the shuffled-connectome model for pairs of neurons that are far apart?

## 1. Inputs (pinned)

- Authors' code and trained models: https://github.com/Nondairy-Creamer/Creamer_LDS_2026, commit `bba43302d50a4947804d98b01779856e648237cc` (11 May 2026), MIT licence. Files and SHA-256:
  - `models/connectome_constrained.pkl` `1d2dbb1966794b2e3108de2dfaaad099d1e1989fcc432d65c7f669f3610f302d`
  - `models/shuffled_constrained.pkl` `d59cdacc120b79c59ceffa8d14bbba4038c641cd50b2dea4867a3bb7003ee1c0`
  - `models/fully_connected.pkl` `34c85c16317fc9105abe89575ed1a2660faae4e29ebfebbd6fbd9cd99012be3f`
  - `data/measured_stams.pkl` `e6562954067ad5b84a2a33a434f92c5d21eece5ae56270bfd5d6fe5f8b17669a` (train and held-out test STAMs, 154×154)
  - `data/measured_corr.pkl` `b1f64846cd8136b43db5c96c33ea650619ad218c7e83551f4a3222268bd1f570`
- Neuron coordinates: Skuhersky et al., *BMC Bioinformatics* 23:195 (2022), doi:10.1186/s12859-022-04738-3; file `LowResAtlasWithHighResHeadsAndTails.csv` from https://github.com/bluevex/elegans-atlas commit `65967d8abc38027ca69cdac18024052d168b8575`, SHA-256 `bb45477c58f1a6a920fb7a9dcf800bd1d0b2c0e347311fa6745eed6c923f49d7`. Median soma positions in µm across NeuroPAL animals; the head is the rigidly aligned 10-worm head atlas of Yemini et al. (2021). All 154 model neurons are present. This is an atlas, not the positions in the recorded animals (the Randi et al. data released with the model have no coordinates); individual variability of a few µm is a stated limitation.
- Distance between two neurons: Euclidean distance between their atlas positions.

Inputs are downloaded by `inputs.py`, which checks the hashes; they are not copied into our repository (the atlas repository has no licence file).

## 2. Step 2 — reproduction (tolerance fixed before the run)

Computed exactly as `quick_start_examples/predict_stams.py` in the authors' repository: model STAMs from `lgssm_utilities.calculate_stams(model, window=[15, 30])`, diagonal set to NaN; score = Pearson correlation (`metrics.nan_corr`) between model STAMs and held-out test STAMs over all off-diagonal pairs where the test STAM is not NaN; relative score = score / correlation(train STAMs, test STAMs). The same for the matrix of correlation coefficients (`predict_model_corr_coef` vs `measured_corr`).

- **Reproduced** if the connectome-constrained model's relative STAM correlation is within 0.82 ± 0.01 (v4 text: "relative correlation of 0.82", Fig 1G).
- v4 gives no number in the text for the shuffled and fully connected models. Qualitative claims are reproduced if (i) the shuffled model's STAM correlation is lower than the connectome model's, with the 95% cluster-bootstrap interval of the difference (section 3) excluding 0, and (ii) the fully connected model's relative STAM correlation is within 0.05 of the connectome model's ("adding connections … did not improve").
- If 0.92 comes out instead of 0.82, or anything else, the discrepancy is described; kill criterion (b) applies only if the numbers cannot be obtained within 2 working days.

## 3. Step 4 — analysis on the published models (no refitting)

**Pairs.** Ordered pairs (stimulated *j*, responding *i*), *i* ≠ *j*, with a non-NaN held-out test STAM (11,010 pairs; in the STAM matrices rows are responders, columns are stimulated neurons). Noise ceiling per subset: correlation of train and test STAMs over pairs in that subset where both are non-NaN.

**Distance intervals** (µm, fixed in advance; pair counts known before the commit, values not looked at): [0, 10) — 881 pairs with both train and test; [10, 15) — 1,261; [15, 25) — 3,039; [25, 40) — 2,693; ≥ 40 — 2,819. "Near" = < 10 µm, "far" = ≥ 15 µm (pooled; 8,551 pairs). The 10 and 15 µm cut-offs are taken from Ravi's claim, not chosen by us.

**Primary quantity.** Δ_far = r(connectome model, test) − r(shuffled model, test) over far pairs, raw Pearson correlations (dividing both by the same noise ceiling does not change the sign; the relative version is reported too).

**Uncertainty.** 95% percentile interval from a cluster bootstrap over stimulated neurons: resample the stimulated neurons (columns) with replacement, take all their pairs in the subset, recompute both correlations and their difference; 2,000 resamples, `numpy.random.default_rng(20261207)`. Pairs sharing a stimulated neuron are not independent, so a pair-level bootstrap would be too narrow; it is reported only as a secondary check.

**Verdict on the claim "the advantage exists only near the stimulated neuron":**
- **Supported** if Δ_near has a 95% interval above 0 and Δ_far's interval contains 0 or lies entirely below +0.05.
- **Refuted** if Δ_far's 95% interval lies entirely above 0 (the real wiring beats the shuffle for far pairs). If it is also below +0.05, the page says the far advantage is real but small.
- **Inconclusive** otherwise.
- **Kill criterion (c):** if Δ_far's interval is wider than ±0.1 (half-width > 0.1), only the reproduction is published, with that caveat.

**Secondary (reported, no verdict attached):**
1. Δ and the noise ceiling in each of the five intervals, raw and relative to the noise ceiling, with cluster-bootstrap intervals.
2. Wiring classes by the connectome model's own mask (`param_props['mask']['dynamics_weights']`, entry [i, j] = weight from j to i): **direct** (mask[i, j]); **two-step** (not direct, some k with mask[i, k] and mask[k, j]); **no path within two steps**. Δ per class, and per class × near/far.
3. The fully connected model in the same table (its gap to the connectome model by distance).
4. How strongly wiring depends on distance: fraction of pairs with a direct connection per interval, for the real and the shuffled masks.
5. A sensitivity run with "far" = ≥ 25 µm.

The same analysis is applied to the correlation-coefficient matrices as a secondary result (no verdict).

## 4. Step 5 — refits with a distance-preserving shuffle (conditional)

Only if one fit on this machine (Apple M1 Max, 10 cores) takes ≤ 12 hours. The authors' README gives ~40 h single-process and ~10 h on 10 CPUs. The mask is built from the real connectome mask by degree-preserving edge swaps: pick two directed off-diagonal edges a→b and c→d; propose a→d and c→b; accept if both are absent, no self-loop appears, and the multiset of distance intervals {interval(a,d), interval(c,b)} equals {interval(a,b), interval(c,d)}. 20 × (number of edges) attempts, seeds 1–5. This keeps every neuron's in- and out-degree and the distance histogram of edges. Each shuffled model is fit with the authors' code and the same settings as a refit of the real connectome (also fit by us, so both are compared under identical settings). If a fit takes longer than 12 hours, or our refit of the real connectome does not land within 0.05 of the published relative correlation, this step is dropped and the page says so.

Verdict for step 5 (if run): the real connectome's advantage "is explained by distance" if the mean relative STAM correlation of the distance-preserving shuffles is within 0.05 of the real-connectome refit or above it; "is not explained by distance" if every distance-preserving shuffle is below the refit by more than 0.05; otherwise mixed.

## 5. What this cannot show

A linear model of calcium signals; one data set (Randi et al. 2023); atlas positions, not per-animal positions; low reproducibility of the responses themselves across animals; a published model per condition (one shuffle), so differences between shuffles are not sampled in step 4. A null result ("no difference by distance") is published the same way as a positive one.

## Changes after the commit

- 2026-12-07, before step 4 was run: the "supported" and "refuted" rules overlap when Δ_far's interval lies entirely in (0, +0.05). Resolved as the refuted rule already says: such a result is "refuted, far advantage real but small". Order of checks: kill criterion (c), refuted, supported, inconclusive.
- 2026-12-07, after step 4: step 5 timing — one EM step 213.8 s, so one fit is about 11.9 h (within the 12 h limit), but the planned 4 fits (real-connectome refit + 3 distance-preserving shuffles) need about 48 h of all 10 cores. The full plan of section 4 is one real-connectome refit plus 3-5 distance-preserving shuffles, i.e. 4-6 fits, about 48-71 h projected from one timed step (no full fit was timed). By the coordinator's decision, step 5 is moved to a separate task (Q-030b, waiting for compute) and step 4 is published now, marked as preliminary until the refits. `results/step5_timing.txt` records the run.
- 2026-12-07, after the independent check, points where the delivered analysis is narrower than section 3 says: (1) secondary item 1 promised intervals for the noise ceiling and the relative difference; `by_distance.csv` gives point values only for those, with cluster-bootstrap intervals for the raw differences; (2) the correlation-coefficient matrices are symmetric, so a bootstrap over one axis ("stimulated neurons") does not capture dependence through the other neuron; those intervals are reported as descriptive only. The column `noise_ceiling_train_test_r` is the train-test correlation of the measured maps, a benchmark rather than an upper bound on model performance; the page calls it "train-test r". No result or verdict changed.
- 2026-12-16, two corrections of this file (task Q-153; no result or verdict changed): (1) the entry "after step 4" above gives the plan of section 4 as "4 fits (real-connectome refit + 3 distance-preserving shuffles)" and then as "3-5 distance-preserving shuffles, i.e. 4-6 fits, about 48-71 h". Section 4, as committed, fixes seeds 1–5: the planned step was one real-connectome refit plus five distance-preserving shuffles, six fits, about 71 h projected from one timed step. The page said "three to five" until 16 December 2026 and now says five. (2) Section 0 dates Ravi's page "September 2026": that is when the page says his project started. The step of his page that reports the locality of the connectome's advantage is dated 6 October 2026 (our copy of the page, fetched 11 December 2026); the page and registry entry SS-0035 give that date.

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

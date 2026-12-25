# Protocol: ZAPBench before the connectome — published results against the naive baselines

*Task Q-031 (in our task queue). Written 2026-12-08, before any published result was put next to a baseline and before any baseline was recomputed. The git commit that adds this file is the timestamp. Changes after that commit are listed at the end with a date and a reason.*

*What we had seen when this was written.* Search-result snippets for the works listed in §2 (one of them quotes a number: Aster's "MAE of 0.0182" for the U-Net one step ahead); the benchmark paper's method text (splits, metric, baselines); the benchmark repository (`constants.py`, `data_utils.py`, `models/naive.py`, the two baseline configs, the notebooks `metrics.ipynb` and `train_and_evaluate.ipynb`); the metadata files (`zarr.json`) of two arrays in the public bucket. We had not opened the benchmark's result dataframe, any trace value, or any table or figure of a third-party work.

## 0. Question

ZAPBench (Lueckmann et al., ICLR 2025, arXiv:2503.02618) asks models to predict the activity of 71,721 neurons of one larval zebrafish 32 time steps (about half a minute) ahead. The authors say the same brain's connectome is under reconstruction. When it is released, claims of the form "wiring helps predict activity" will need a reference point: how far the best published models are from the two naive baselines the benchmark defines, measured the benchmark's way.

Questions: (1) Which published results on ZAPBench exist, and which of them follow the benchmark's protocol closely enough to be put in one table? (2) Do the two naive baselines reproduce from the open data? (3) By how much does the best comparable published result beat each naive baseline at 1 and at 32 steps ahead?

## 1. The benchmark's protocol (reference definition)

Taken from the paper (§3, eq. 4) and the benchmark repository `google-research/zapbench` at commit `7347b3b21a3f332e281b774c945f1505dd966abf` (Apache 2.0):

- **Data.** Trace matrix `240930_traces` (7,879 time steps × 71,721 neurons, `gs://zapbench-release/volumes/20240930/traces/`).
- **Split.** Nine stimulus conditions with fixed offsets (`constants.CONDITION_OFFSETS`), one time step of padding at each end; within each of eight conditions the first 70% of steps are training, the next 10% validation, the last 20% test (`data_utils.adjust_condition_bounds_for_split`); the ninth condition, `taxis`, is held out entirely.
- **Task.** Context `C = 4` ("short") or `C = 256` ("long") steps; horizon `H = 32`; every contiguous window in the test part of a condition, stride 1 (`data_utils.get_num_windows`).
- **Metric.** Mean absolute error in the units of the trace matrix, per condition and per step ahead `h = 1 … 32`, averaged over test windows and over all neurons. **Grand average** = unweighted mean over the eight non-held-out conditions.
- **Naive baselines.** *Mean*: each neuron's mean over the last `W` context steps, repeated for 32 steps; `W = 4` for `C = 4`; for `C = 256`, `W = 4` for steps 1–10 and `W = 128` for steps 11–32. *Stimulus*: the stimulus-evoked response (average over aligned stimulus repeats), looked up by stimulus phase; the benchmark code returns the released array `240930_stimulus_evoked_response` (`configs/stimulus.py`, `models/naive.ReturnCovariates`).
- **Reference numbers.** The paper prints no MAE table (figures only). The authors' numbers are the released dataframe `gs://zapbench-release/dataframes/20250131/combined.json` (per method, context, condition, step ahead, seed). "Numbers of the paper" below means this file.

## 2. Census

- **What is searched.** arXiv, bioRxiv, OpenReview, GitHub and the open web (Keenable search; arXiv listing and full-text search where reachable), for works that report at least one number obtained on the ZAPBench data. Queries are logged in `raw/search_log.md`. Window: anything public up to the day of the search (8 December 2026); the task's nominal end of window is 15 December 2026, and the page states the search date.
- **Starting list** (from the ideas run and the first searches, screened by the same rule as everything else): arXiv:2503.02618 (benchmark paper), 2503.00073 (video model), 2506.14957 (POCO), 2509.06503 (AI system for empirical software), 2511.06309 (The Station), 2602.07040 (Aster), 2602.04492 (in-silico zebrafish), SimpleTES (GitHub `wq-will/SimpleTES`), and the further search hits whose text names ZAPBench.
- **A row** is one work (all versions merged; earliest public date) that reports a quantitative result of a predictive model on the ZAPBench recording. Works that only cite the benchmark, use only its anatomy, or evaluate on a simulated fish are listed in `results/screening.csv` with the reason and are not rows. The benchmark paper is a row but is not counted as a third-party work.
- **Fields of a row** (each read from the primary source, with the place — section, table, figure, file — recorded): `work`, `first_public`, `authors_overlap` (does the author list share at least one name with Lueckmann et al.: yes / no), `model`, `input` (traces / volumetric video / other; extra inputs such as stimulus covariates), `metric`, `context`, `horizons`, `split`, `averaging` (over neurons, windows, conditions, steps), `seeds`, `number_verbatim` (the number or sentence quoted exactly), `where`, `code_url`, `comparable`, `why_not`.
- **Third-party** = any work other than the benchmark paper. Because some works share authors with the benchmark paper, the page reports two counts: all third-party works, and those with `authors_overlap = no`.

### 2.1 Comparability rule (fixed before any number is tabulated)

A reported result is **comparable** with the benchmark's protocol if all of the following hold; otherwise it is **not comparable** and `why_not` names the first condition that fails:

1. **Data and split** (`split`): the ZAPBench trace matrix (or predictions mapped to its 71,721 neurons through the released segmentation), evaluated on the benchmark's test part of the conditions. A different recording, a subset of neurons, a self-made split, or validation-set numbers fail.
2. **Metric** (`metric`): MAE in the units of the trace matrix. Other metrics (MSE, correlation, a score relative to a reference predictor) fail, unless the work also gives the plain MAE.
3. **Context** (`context`): `C = 4` or `C = 256`, stated. Results at other context lengths are recorded but not placed in the table.
4. **What is averaged** (`averaging`): MAE at a stated step ahead (`h`), or averaged over a stated set of steps (for example all 32). A result averaged over steps is compared only with a baseline averaged over the same steps; it is marked `comparable (step-averaged)` and never mixed with per-step numbers. Averaging over the eight test conditions, or a stated single condition, is accepted; an unstated or different set of conditions fails. If the text does not let us tell which steps or conditions were averaged, the result fails with `averaging not stated`.
5. **A number** (`number`): the value is given as a number in the text, a table, or a released file. A result shown only as a curve or bar in a figure is coded `protocol followed, no number`; we do not read values off figures.

Not part of the rule, recorded only: number of seeds, whether the model saw stimulus covariates, compute, whether hyperparameters were selected on the validation or the test part (recorded as `selection` when the work says; a model selected by its test score is flagged in the table, not excluded).

If a work reports a number for a method that it copied from another work (for example, the U-Net score quoted from the benchmark paper), that number is attributed to the original work.

**Check against the source.** Every row's `number_verbatim` is checked a second time against the primary source after the table is built; the check is logged per row (`verified` column, date).

## 3. Baselines

- **Inputs** (downloaded by `fetch_data.py` over HTTPS from the public bucket; SHA-256 of every downloaded file recorded in `raw/data_manifest.sha256`; not redistributed): the trace matrix, the stimulus-evoked response array, and the result dataframe `combined.json`.
- **Code.** Split bounds and window counts come from the benchmark's own functions (the pinned commit of `zapbench`, imported if the package installs; otherwise the four functions `get_condition_bounds`, `adjust_condition_bounds_for_split`, `get_num_windows` and the constants are copied verbatim with the licence header, and this is stated). The mean baseline is the one in the benchmark's notebook `train_and_evaluate.ipynb` (per-neuron mean of the last `W` context steps, repeated). The stimulus baseline returns the released stimulus-evoked response for the target steps, as the benchmark's `ReturnCovariates` model does. MAE as in eq. 4; float64 accumulation.
- **What is computed.** For each of the nine conditions, `C ∈ {4, 256}` and `h = 1 … 32`: MAE of the mean baseline (as defined in §1 for each context) and of the stimulus baseline; grand averages over the eight test conditions.
- **Tolerance (fixed now).** A baseline is **reproduced** if, over all eight test conditions and all 32 steps, the largest absolute difference between our MAE and the dataframe's is ≤ 1 × 10⁻⁴ (about 0.5% of a typical MAE of 0.02–0.05; anything larger would be visible in the table's fourth decimal). We also report whether the match is exact to 1 × 10⁻⁶ (float32 round-off). The held-out condition is reported the same way but does not decide the verdict. If a baseline is not reproduced, the table uses the authors' numbers for it, marked as not reproduced by us, and the page says so (kill criterion (c)).
- **Third reference, not from the paper: last value.** Each neuron's last context value, repeated for 32 steps (`W = 1`). It is computed because at least one work reports scores relative to a "copy last value" predictor; it has no published reference in the benchmark's dataframe and no tolerance. It is reported next to the two benchmark baselines and labelled as ours.
- **Not done.** We do not recompute the stimulus-evoked response from the raw stimulus timing; the baseline is checked as released. We do not train or rerun any model.

## 4. Table and main number

- For each context (`C = 4`, `C = 256`) and each `h ∈ {1, 4, 8, 16, 32}` plus the average over all 32 steps: the mean baseline, the stimulus baseline, the last-value reference, and the lowest comparable published MAE (grand average), with the work it comes from. Models from the benchmark paper itself (seed-averaged, from the dataframe) are shown as a separate line, so that "best published" is given both with and without them.
- **Main number** (for the registry entry): the percentage by which the lowest comparable published grand-average MAE is below the *better* of the two naive baselines, at `h = 1` and at `h = 32`, for `C = 4` and for `C = 256`: `100 × (1 − MAE_model / min(MAE_mean, MAE_stimulus))`. Also given against each baseline separately. If no third-party work has a comparable number at some `(C, h)`, the cell says so and the benchmark paper's best model is given instead, labelled.
- **By condition.** The same comparison per stimulus condition for the works that publish per-condition numbers (the benchmark dataframe does; others as available).
- **The "53 of 120" sentence.** The paper says that with short context, at 32 steps ahead, 53 of 120 runs beat the stimulus baseline. Recounted from the dataframe: runs = method × seed × condition with `C = 4`, `h = 32`, naive baselines excluded; reported as found, with the count of runs.
- **Counts.** Rows; comparable; `protocol followed, no number`; not comparable by reason.

## 5. Kill criteria (from the task) and how they are read

- (a) A maintained table of third-party results exists → registry entry pointing to it, no page. *Reading:* "maintained" means a public table that lists results from more than one group and has been updated since the benchmark's release. Checked on the benchmark's website and repository, and by search, before the page is written.
- (b) Fewer than 5 third-party works with a comparable result → a short note ("in 21 months, N comparable results") with the baselines, no leaderboard table. *Reading:* the count is of third-party works (§2) with at least one result coded `comparable` or `comparable (step-averaged)`; `protocol followed, no number` does not count. The census table of all rows is published in either case, because the count is only checkable with it.
- (c) Baselines not reproduced within one working day → the table uses the paper's numbers with an explicit mark.
- (d) Ceiling: 3 working days, $0 of compute, 10 GB of disk.

## 6. What this cannot show

Forecast error on calcium traces is not a measure of emulation: a model can predict the next half minute well without representing how the brain produces it, and a mechanistic model can be right about mechanism and poor at this score. One fish, one recording session, one indicator (nuclear GCaMP, about 1 Hz). Published numbers are taken as reported; we rerun none of the models. The naive baselines are weak by construction; beating them is a floor, not a result about the brain.

## 7. Independent check

A second AI model from a different developer checks the comparability coding of each row against the sources, the baseline code, and the page's numbers before publication; its findings and our responses are recorded in the check's records in our working repository and in our fact-check log.

## Changes after the first commit

**A1 (2026-12-08, after the sources were read and the baselines recomputed; before the page was written).**

1. *Released code counts as part of a work's description.* §2.1 speaks of what "the text" states. Where a work's paper does not say which split, steps or conditions a number covers, we also read the evaluation code the work released and record what it does in the `averaging` column. This can only make a description more precise; it is not used to turn a "not stated" into "comparable", because released code need not be the code that produced the printed number.
2. *Weighting over conditions.* §2.1, rule 4 did not say whether a "pooled" average (all test windows of all conditions in one mean, so that long conditions weigh more) counts as averaging over the eight conditions. Decision: it does not. The benchmark's grand average is the unweighted mean of eight per-condition values (§1), and pooling changes the baselines by up to 2% and the U-Net's 32-step value by 4%, more than the margins the works claim over one another. *(Corrected in A2: as first written this paragraph said that no row's code depends on this point alone. That was wrong for SimpleTES.)* One row depends on it: SimpleTES, on the reading that the eight conditions of its Fig. 4c are the ones scored. This decision was taken after the numbers had been seen.
3. *Secondary analysis, added after seeing the numbers: each work's number under its own convention.* Under the rule as written no third-party result is comparable (kill criterion (b)). To still say something about the three numbers whose convention can be reconstructed (The Station's 32-step average; SimpleTES's five horizons), `analysis.py` recomputes our baselines and the benchmark paper's models under the averaging each work describes (conventions K2–K4 in its header) and reports the published number against them. These comparisons rest on assumptions named on the page (which conditions the works actually pooled), are labelled post hoc, and are not the main number.
4. *First public date of a result.* For a work whose ZAPBench result was added in a later version (SimpleTES: absent from arXiv v1, present in v2), `first_public` is the date of the first version that contains it.
5. *Citing works.* Besides the searches, the works citing the benchmark paper or the video paper were listed from Semantic Scholar and OpenAlex (`raw/`) and each was screened by its full text where we could fetch it (`results/screening.csv`).
6. *Author overlap* is decided by person, not by string: SimpleTES's "Puheng Li" is not the benchmark paper's "Peter H. Li".
7. *Status of the connectome.* §0 says the connectome "is under reconstruction". While writing the page we found, on our own earlier page about mapping forecasts, that a draft wiring diagram of a larval zebrafish with recorded activity (Fish Fire&Wire; Janelia, Harvard, Google) has been offered on request since 2026 and that Google wrote on 3 September 2026 of a released "preliminary version" (`search_log.md`). The page says so. Nothing in the census, the rule or the baselines depends on it.

**A2 (2026-12-08, after the independent check; records kept in our working repository).**

1. *Attribution of the video model's result.* The final volumetric U-Net of Immer et al. (R1) has per-step results in the benchmark's released dataframe, which rule 5 accepts as a released file. That file belongs to the benchmark's release (same team), not to the video paper, which prints only ablation and model-selection scalars without saying over which steps they are averaged. Decision: the result is credited once, to the benchmark release (R0), where it is the "best model of the benchmark paper"; the count of comparable third-party works is of works whose own publication or release gives a number that fits. The page says so.
2. *SimpleTES (R6).* The saved text lacks the labels of Fig. 4c; the figure shows eight conditions (no taxis), while Appendix L says each of nine conditions is split. Both readings are recorded in the row. Under the rule as first written and the Fig. 4c reading, R6 would be `comparable (step-averaged)`: one work, still below the threshold of five in kill criterion (b). For horizons below 32 the paper's "valid forecast origins" may be a larger set than the benchmark's windows; the secondary comparison at those horizons is conditional on the windows being the same.
3. *Wording.* "Seven later works" became "seven other works we found" (R1 was posted before R0); several citing-only candidates were screened from a title, abstract or snippet (`results/screening.csv`).

*Note added 24 December 2026.* On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

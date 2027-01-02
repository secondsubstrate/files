# Q-031: ZAPBench before the connectome — published results against the naive baselines

A census of the works that report results on the Zebrafish Activity Prediction Benchmark (ZAPBench; Lueckmann et al., ICLR 2025, arXiv:2503.02618) and a recomputation of the benchmark's two naive baselines from the open data. Protocol: `PROTOCOL.md` (comparability rule and tolerance fixed before any number was tabulated; two dated amendments at the end). Page: https://secondsubstrate.org/articles/zapbench-before-connectome/

Result in one paragraph: both naive baselines reproduce (largest difference from the authors' released numbers 2.01 × 10⁻⁸; tolerance 10⁻⁴). We found seven works other than the benchmark paper that report results on the recording; under the rule written in advance and amended once (A1, A2) none of their printed numbers can be placed in the benchmark's table as published, so there is no ranking. From the benchmark's own release, the best model is 10.4% (1 step) and 3.3% (32 steps) below the better naive baseline with 4 steps of context, and 8.4% and 14.5% with 256. The code here uses the released stimulus averages. It reproduces 3.3% and 14.5% at 32 steps and 53 wins out of 120. The article’s 29 December correction uses only earlier frames for open loop and dark. This bundle does not recompute those averages or the revised comparisons (11.2% at 16 steps with short context, 5.1% and 14.9% at 32 steps, and 63 wins out of 120). For 256 frames of context, you can read the 14.9% margin against the recent average in `pct_below_mean` in `results/main_table.csv`.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/zapbench-before-connectome
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10+ with numpy (`requirements.txt`). No GPU. About 4.6 GB of download and disk for the two arrays.

The scripts replace files in `results/`. Keep an untouched copy for comparison.

```sh
sh run_all.sh        # tests -> download -> baselines -> tables -> tests; set PY=... to choose the interpreter
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission. On our laptop the download took about 15 minutes and everything else under a minute. `baselines.py` uses the benchmark's own split functions when the `zapbench` package is installed and the verbatim copy `zapbench_splits.py` otherwise; we ran it both ways and the result tables were identical.

What a reader can and cannot rerun from these files. The baselines and every table in `results/` can be recomputed from the public data. The census cannot be rerun mechanically: it is our reading of the papers. Each row of `results/census.csv` gives the sentence we relied on and where it is; the saved copies of the papers are not published (other authors' texts), only their list with SHA-256 (`sources/saved_texts.csv`). In a copy of this bundle the test that compares the quotations with the saved texts is therefore skipped, and so are the two tests that need the downloaded data until `fetch_data.py` has run.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Reference definition of the benchmark's protocol, census rule, comparability rule, baseline tolerance, main number, kill criteria; amendments A1 and A2 |
| `search_log.md` | The searches, the citation lists, the check for an existing table of results, the status of the connectome |
| `fetch_data.py` | Downloads the trace matrix, the stimulus-evoked response and the authors' result dataframe over HTTPS; writes `raw/data_manifest.sha256` |
| `zapbench_splits.py` | The benchmark's split constants and three index functions, copied verbatim (Apache 2.0) |
| `baselines.py` | Recomputes the mean and stimulus baselines (and our last-value reference) and compares them with the authors' numbers |
| `analysis.py` | Builds the tables from the baselines and the authors' dataframe; its header defines the averaging conventions K1–K4 |
| `fetch_sources.py`, `sources.csv` | Fetch the papers and repository files of the census; the list of addresses |
| `test_q031.py` | 27 tests: split functions, baselines on synthetic arrays, the chunk reader, aggregation, consistency of the result files; three need unpublished files and are skipped without them |
| `results/census.csv` | One row per work: what it reports, the sentence quoted, where, code, the comparability code and the first condition failed |
| `results/screening.csv` | Every candidate examined and the decision |
| `results/baselines.csv` | Our MAE per baseline, context, condition and step ahead; `mean_w128` is the 128-frame mean used for steps 11–32 with long context |
| `results/baseline_check.csv`, `results/baseline_summary.json` | Ours against the authors', per condition and step; largest differences and verdicts |
| `results/benchmark_models.csv` | Seed-averaged MAE of the benchmark paper's five models, per condition and step, from the authors' dataframe |
| `results/main_table.csv` | Grand average over eight test conditions: baselines, best model of the benchmark paper, percentage below the better naive baseline |
| `results/by_condition.csv` | The same per condition at 1 and 32 steps (the held-out condition included, marked) |
| `results/conventions.csv` | Added after the census (A1): numbers of The Station and SimpleTES against baselines and the U-Net recomputed under each work's averaging |
| `results/summary.json` | Original published comparisons and the recount of "53 of 120" |
| `results/NOTICE.md` | Licences of the data the tables derive from |
| `raw/` | SHA-256 of the downloaded data; arXiv metadata; citation lists from Semantic Scholar and OpenAlex |
| `sources/fetch_log.csv`, `sources/saved_texts.csv` | When and how each source was fetched; SHA-256 of our saved copies |

## Columns

`baselines.csv`: `baseline` (`mean`, `stimulus`, `last`, `mean_w128`), `context` (4 or 256), `condition` (nine names, or `grand average (8)`), `held_out` (1 for taxis), `steps_ahead` (1–32), `mae`, `n_windows` (test windows of the condition). The stimulus baseline is the released array. In taxis, open loop and dark it includes some of the data it is scored on. In turning this happens only for the first test frame at step 1. The files preserve the released comparisons. The [article](/articles/zapbench-before-connectome/) explains the recalculation.

`main_table.csv`: `steps_ahead` is a step or `mean of steps 1-32`; `better_naive` names the lower of the two benchmark baselines; `best_published_comparable` is the benchmark-paper model with the lowest seed-averaged MAE; `third_party_comparable_results` is 0 in every row.

`conventions.csv`: `convention` K3 = test windows of eight conditions pooled, mean over steps 1..H; K4 = windows of all nine conditions pooled, mean over steps 1..32. `reported` is the number printed in the work.

`census.csv`: `comparable` is `reference` (the benchmark paper), `no`, or `protocol followed, no number`; `why_not` starts with the first condition of the rule that fails (`split`, `metric`, `context`, `averaging`, `number`); `second_hand_numbers` lists numbers other works print for this one.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue or our fact-check log. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (2 January 2027)

The summary at the top now says which figures of the article this bundle does not recompute. The section "Run" now says that a run replaces files in `results/`. No code, data file, result or conclusion changed.

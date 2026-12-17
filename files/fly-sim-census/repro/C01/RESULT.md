# C01 — result: reproduced

**Run:** 2026-12-06 22:10 – 2026-12-07 00:46 (+03:00), Apple M1 Max, Python 3.12.13, numpy 2.5.5, scipy 1.18.1, torch 2.15.0 (`pip-freeze.txt`). Code: github.com/cicisoso/a-frozen-Drosophila-connectome, commit 14a1c4bb9b9a (git clone). Derived inputs from the repository's `data/` (no download needed). No patches.

**Commands (repository root):**

```sh
python run_conditions.py fly    --norm input --k 1500 --g 1.5 --a 0.5 --amp 1.0 --tag _g15   # 102.6 min
python run_conditions.py config --norm input --k 1500 --g 1.5 --a 0.5 --amp 1.0 --tag _g15   # 109.6 min (run in parallel)
rm results/readouts_fly_g15.json results/readouts_config_g15.json   # the script skips readouts already present
python analyze_fast.py fly_g15 config_g15
```

`--tag _g15` gives the output the name of the main regime the README's `results/` use; the parameters match `results/states/*_g15/meta.json`. The README says about 65 minutes per condition on a laptop; the authors' own `meta.json` records 153 and 163 minutes, ours 103 and 110 (two conditions in parallel).

**Target:** whole-network token-recall accuracy by lag, connectome (`fly_g15`) and degree- and sign-preserving rewiring (`config_g15`) — 18 numbers. All 18 match the authors' files within 0.0001 absolute (0.04 % relative; tolerance 5 %): `recall_comparison.csv`. The first language readout (next-word perplexity 89.091 against the authors' 89.091) also matches. **Verdict: reproduced.**

`analyze_fast.py` completed all readouts for `fly_g15` (`readouts_fly_g15_ours.json`); for `config_g15` it computed the language readouts, the recall curve and sentence position, and we stopped it before it wrote the final JSON, which is all the target needs. Our `config_g15` recall values come from the lines the script prints (`c01_analyze.log`), because it writes the JSON only at the end. Only the recall values were compared for the verdict.

**What the numbers say about the README's summary.** At lags 4–8 the connectome's recall is 1.4–1.7 times the rewired network's (0.30 vs 0.19 at lag 4); at lags 0–2 the two are equal or the rewired network is ahead (0.475 vs 0.544 at lag 2). "Keeps a token twice as long" is the README's summary; the curve we regenerated supports a longer tail, not a doubling at every lag. We do not have the manuscript, so we cannot say which measure the authors used for "twice".

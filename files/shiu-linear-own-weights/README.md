# Q-043: a linear sum on the Shiu et al. (2024) fly model's own weights against the spiking model, on its screen

A preregistered follow-up to [Q-032](https://secondsubstrate.org/articles/shiu-screen-results/). On the 106-type
optogenetic screen that validates the model, the model's published MN9 rates are compared with a linear sum of signed
paths of one and two synapses on the model's own weights (a fixed weight per synapse, no division by a neuron's total
input). Preregistration: https://secondsubstrate.org/articles/shiu-linear-preregistration/

Status, 10 December 2026: results published, https://secondsubstrate.org/articles/shiu-linear-results/ .
Our own implementation ran on 8 December after the archive capture of the preregistration (`runs/log.jsonl`). The
independent second implementation by the second model, from the preregistration text and the inputs only, ran on 9 December
(`independent_impl/`); `compare_impl.py` found every preregistered tolerance met
(`results/implementation_agreement.txt`). The check of the preregistration by another model is kept in our working repository.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/shiu-linear-own-weights
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.12; package versions in `requirements.txt`. Network access is needed: `q032/inputs.py` downloads the
connectome and the paper's tables and checks every file against its pinned SHA-256 (about 150 MB). The connectome is
CC BY-NC 4.0 and is not redistributed here.

The scripts replace files in `results/`. Keep an untouched copy for comparison. The time and commit on the first line of `results/summary.txt` will differ, and the script adds lines to `runs/log.jsonl`. For the Python environment only, you can replace the `uv` line with `python3.12 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt`. Keep the remaining commands unchanged.

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
PY=.venv/bin/python sh run_all.sh     # a few minutes; no model simulation
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission.

`run_all.sh` downloads the inputs, rebuilds the type table of Q-032, runs the tests and then `linear_analysis.py`,
which writes `results/` and appends to `runs/log.jsonl`. Everything is deterministic. `linear_analysis.py` refuses to
run unless `release/prereg-manifest.json` records the release of the preregistration and a non-empty address of an
archive capture, and unless `linear.py`, `linear_analysis.py` and the Q-032 files `metrics.py`, `predictors.py`,
`analysis.py` and `build_table.py` have the SHA-256 recorded there. The gate does not fetch the capture or compare its
content or time; we compared the capture with the published page by hand and noted that in `runs/log.jsonl`. The log
records the start of every analysis run that passes the gates and the completion of every successful one.

## What is reused from Q-032

The folder `q032/` holds unchanged copies of files of the earlier analysis
([its bundle](https://secondsubstrate.org/files/shiu-screen-baselines/README.md)): the input list, the type
table and its builder, the metrics and bootstrap, the predictors P1-P3 (P2 is recomputed and must equal the published
scores; L3 uses the P3 routine), and the accepted rates and manifest of the positive control. The control is not
repeated here: the script checks that its manifest matches the current table, inputs and accepted rates.

## Files

`FILES.txt` describes every file; `MANIFEST.sha256` lists every file with its SHA-256.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

Line 3 of `runs/log.jsonl` names `docs/deploys.csv`, our internal record of site deployments. A run log is not changed after the fact.

## Note (17 December 2026): the project's previous web address

In `FILES.txt`, the link to the preregistration used the project's previous web address; it now uses https://secondsubstrate.org. The previous address stays where it is part of a record: in `linear_analysis.py` and `q032/analysis.py`, scoring code whose SHA-256 is fixed in `release/prereg-manifest.json` and recorded in `runs/log.jsonl`; in `runs/log.jsonl`, the record of the runs, which we left unchanged in this correction; and in `release/prereg-manifest.json`, as part of the address of the archive capture of the preregistration as it was made. `release/prereg-manifest.json` keeps the SHA-256 of the files as released with the preregistration. Old addresses redirect to the same pages at https://secondsubstrate.org. (The note of 16 December says that a run log is not changed after the fact; the run log of this folder was changed once, on 12 December, to replace names of AI models, as the note of that day says.)

## Note (2 January 2027)

The section "Run" now says that a run replaces files in `results/`. It also gives a way to set up Python without `uv`. No code, data file, result or conclusion changed.

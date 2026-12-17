# Q-032: the Shiu et al. (2024) fly brain model against a sum of connectome paths on its own screen

A preregistered comparison on the 106-type optogenetic screen that validates the model: the model's published MN9 rates
against a parameter-free sum of short signed connectome paths. Preregistration: https://secondsubstrate.org/articles/shiu-screen-preregistration/
Results: https://secondsubstrate.org/articles/shiu-screen-results/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/shiu-screen-baselines
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.12; package versions in `requirements.txt`. `git` and network access are needed: `inputs.py` downloads the
connectome and the paper's tables and checks every file against its pinned SHA-256. The connectome is
CC BY-NC 4.0 and is not redistributed here.

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
REPLAY=1 PY=.venv/bin/python sh run_all.sh     # about 15 minutes in our reader-path check; no model simulation
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission.

With `REPLAY=1` the positive control is repeated from our accepted rates (`results/positive_control_rates.csv`): rank
correlation 0.965 with the published rates, same direction for 105 of 106 types. Everything else is recomputed: the
type table, the 18 tests, the power simulation, the predictors, metrics and bootstrap (deterministic). After the run
`results/scores_by_type.csv`, `metrics.csv`, `bootstrap.csv` and `power.csv` are byte-identical to the published files.
Three things do change, by design: the first line of `results/summary.txt` (time of the run), two new records at the end of
`runs/log.jsonl`, and a new file `results/positive_control_rates_replay.csv` with the same bytes as the accepted rates.
So `shasum -a 256 -c MANIFEST.sha256` after a run reports those two files as changed.

Without `REPLAY=1` the script also reruns the model itself (Brian 2, 106 types, 30 trials each; two to three hours on
nine cores). Its input is random and unseeded, as in the model's own code, so the rates differ slightly from ours.

## The independent implementation

`independent_impl/` holds a second implementation written by the second model from the preregistration text alone, with its
outputs. `.venv/bin/python compare_impl.py independent_impl` (not part of `run_all.sh`) compares its published outputs with
ours under the preregistered tolerances and rewrites `results/implementation_agreement.txt`. To rerun `independent_analysis.py` itself, note
that it was written for another layout: it reads `inputs/` and writes `out/` relative to `independent_impl/`. After
`inputs.py` has run:

```sh
cd independent_impl && ln -s ../external inputs && mkdir -p out && ../.venv/bin/python independent_analysis.py
cd .. && .venv/bin/python compare_impl.py independent_impl/out
```

## Files

`FILES.txt` describes every script and result; `MANIFEST.sha256` lists every file. `release/prereg-manifest.json` has the
SHA-256 of the files released with the preregistration and the time of release. `data/COLUMNS.md` gives the origin and
licence of every column of `data/screen_types.csv`.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (17 December 2026): the project's previous web address

In `FILES.txt`, the link to the preregistration used the project's previous web address; it now uses https://secondsubstrate.org. The previous address stays where it is part of a record: in `analysis.py`, whose SHA-256 is recorded in `runs/log.jsonl` and in the preregistration release of `/files/shiu-linear-own-weights/`, and in `runs/log.jsonl`, the record of the runs, which also gives the address of the archive capture of the preregistration as it was made; we left the run log unchanged in this correction. Old addresses redirect to the same pages at https://secondsubstrate.org.

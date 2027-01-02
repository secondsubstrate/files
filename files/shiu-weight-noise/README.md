# Q-080: the Shiu et al. (2024) fly model's 106 screen predictions under weight noise of the size measured for "synapse size predicts strength"

The whole-brain model of the fruit fly by Shiu et al. (*Nature* 2024, doi:10.1038/s41586-024-07763-9) takes the weight of
each connection from the number of synapses in the connectome. Its validation screen stimulates 106 cell types and asks
whether the proboscis motor neuron MN9 fires. Here every connection weight is multiplied by a random factor whose spread
is the out-of-sample error of "synapse size predicts strength" that we computed from ten mouse-cortex connections of
Holler et al. (*Nature* 2021; our Q-078, registry SS-0071), and the screen is rerun with the authors' unmodified code.
This transfers an error measured in mouse cortex to the fly as an assumption; `PROTOCOL.md` says why that may be wrong in
either direction. Protocol: `PROTOCOL.md` (committed before any simulation with perturbed weights; later changes are
listed at its end). Page: https://secondsubstrate.org/articles/shiu-screen-weight-noise/

The nearest earlier work is Thomas Ryan's *fly-real-conditions* v0.2.1 (doi:10.5281/zenodo.24580832), which jittered
every weight by exp(0.3 z), re-tuned a gain and ran his own implementation of the model; his per-type results for the 106
types are in `data/ryan_f_noise.csv`. Two other works in our census perturb the same model and were not
named here before 10 December 2026: Erez Shilo's preprint (doi:10.5281/zenodo.24117929; the same kind of lognormal
weight noise on his own re-implementation; Ir94e suppression is the first prediction lost) and Donggyu An's preprint
(doi:10.64898/2026.09.19.752860; pruning of weak connections). Neither runs the 106-type screen. The suppression
experiments under our noise are in `q089/` (task Q-089); which short paths to MN9 their noise factors changed, set
against the suppression ratios, is in `q091/` (task Q-091); the same comparison within arm A, with the
suppression read on both MN9 neurons, is in `q093/` (task Q-093).

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/shiu-weight-noise
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.12; package versions in `requirements.txt` (the analysis itself needs only numpy and pandas).

For the Python environment only, you can replace the `uv` line with `python3.12 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt`. Keep the remaining commands unchanged.

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
PY=.venv/bin/python sh run_all.sh     # the tests, then the flip analysis; a few seconds, no network
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission. The analysis reads the
published per-draw spike counts (`results/draws/*.csv`) and rewrites `results/by_draw.csv`, `by_type.csv`,
`summary.json` and `summary.txt`; they come out byte-identical to the published files.

To rerun the simulations themselves, use a fresh copy of the bundle and a fresh `$Q080_RUN` directory (the authors' `run_exp` skips any type whose spike file already exists there). Create that directory first, remove the bundled `results/draws/*.csv` from the copy, set `STOP_UTC` and `ADDENDUM_STOP_UTC` in `run_draws.py` to future times, and, in protocol order, run `.venv/bin/python run_draws.py --only DRAW` once per draw, including the F and H draws (each arm keeps its own stopping time; in one long process the model's worker processes grow in memory, see protocol change 3). It downloads
the model code and the connectome (FlyWire v630; CC BY-NC 4.0, not redistributed here) through `q032/inputs.py` into
`$Q080_RUN/external/` (default `~/second-substrate-runs/q080/`), checks every file against its pinned SHA-256, and runs the 14
draws of the protocol and the eight of arms F and H. Our draws took 43 min 20 s (F3) to 6 h 14 min 41 s (A2, before the switch to one process per draw) on nine cores. The weight
factors are seeded, so every perturbed connectivity file has the SHA-256 logged in `runs/log.jsonl`. The model's random
input is unseeded, as in the authors' code, so the spike counts will differ from ours by chance. Without the change of the two stopping times
`run_draws.py` starts no draw (ours were 2026-12-10 06:00 UTC and, for the fly-σ arms, 2026-12-11 12:00 UTC).

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Question, nearest earlier work, noise model, runs, stopping rule, flip rule, reading rule, what this does not show, what we had seen; changes after the commit at its end |
| `noise.py` | σ from the Q-078 table (checked by SHA-256) and the two fly values of Q-082 (arms F and H); the factors of arm A (one per connection) and arm B (one per synapse, averaged over the synapses of a connection) |
| `run_draws.py` | The 14 draws (with `--addendum`, the eight draws of arms F and H, protocol change 2): writes the connectivity file of each draw and calls the authors' `run_exp`; writes `results/draws/<draw>.csv` and `runs/log.jsonl` |
| `analyze.py` | Flips per draw and per type, the reading rule; `analyze.py ryan` rebuilds `data/ryan_f_noise.csv` from Ryan's archive |
| `test_q080.py` | Tests: σ, the two factor models (mean 1, positive, sign kept, spread), seeds, flip counts against hand-counted cases, the stable-flip and reading rules |
| `run_all.sh` | Tests, then the analysis |
| `requirements.txt`, `LICENSE` | Package versions (the same as Q-032); MIT licence for our code |
| `runs/driver.sh`, `runs/addendum_launcher.sh` | The script that ran every draw after A2 in a fresh process (protocol change 3), and its predecessor for the fly-σ arms, stopped before it ran a draw |
| `runs/log.jsonl` | Every step with UTC time: the one-type technical test, each draw's seed, the SHA-256 of its connectivity file, the mean and spread of its factors, its duration and the SHA-256 of its result; the interruption and restart of A1 |
| `results/draws/<draw>.csv` | One file per draw (C = no weight noise, A = one error per connection, B = one error per synapse; F and H = one error per connection with the fly σ of our Q-082, from FlyWire and from hemibrain counts): per type, the MN9 spikes of each of the two MN9 neurons (columns named by FlyWire v630 root ID: `720575940645521262`, which the authors label right, and `720575940660219265`, which they label left; before 10 December 2026 the columns were called `spikes_mn9_left` and `spikes_mn9_right`, the reverse of the authors' labels — see the last record of `runs/log.jsonl`) summed over 30 trials, and the 30 per-trial counts summed over both neurons |
| `results/by_draw.csv` | Per threshold (2, 1 and 60 spikes in 30 trials) and draw: flips, lost, gained, predicted types, correct of 106, rank correlation of the per-type spike counts with the reference, names of the flipped types |
| `results/by_type.csv` | Per type: fly outcome, reference spikes and prediction, share of the draws of each arm in which it flipped (primary rule), Ryan's `f_noise`, spikes in every draw |
| `results/summary.json`, `results/summary.txt` | The numbers per arm and the sentences of the reading rule |
| `data/ryan_f_noise.csv` | Per screen type, from Ryan's `results/audit_noise.csv` (CC BY 4.0): the fly's outcome, his model's direction and rate, and `f_noise`, the share of his 11 noise wirings (ten with exp(0.3 z) jitter, one reseeded) that change the direction |
| `q032/` | Unchanged files of our Q-032 analysis that this one reuses: `inputs.py` (sources and SHA-256 of the model code and the connectome), `data/screen_types.csv` and `data/COLUMNS.md` (the 106 types, their neurons and the fly outcomes), `results/positive_control_rates.csv` (the accepted unperturbed run, the reference of the flip rule) |
| `q078/loo_P.csv` | The leave-one-out table of Q-078 from which σ is computed (areas and strengths from the Source Data of Holler et al. 2021) |

## Main numbers

Reference (our accepted unperturbed run, Q-032), rule "at least 2 MN9 spikes in 30 trials": 11 predicted types, 101 of 106 correct;
always answering "no": 92. Flips per draw against the reference, median (range):

| Arm | Draws | Flips | Correct of 106 |
|---|---|---|---|
| A: one factor per connection, σ = 0.7132 (mouse, Q-078) | 8 | 3.5 (1–10) | 97.5 (91–100) |
| B: one factor per synapse, σ = 0.7132 | 3 | 1 (0–1) | 100 (100–101) |
| C: no weight noise (new random input only) | 3 | 0 (0–2) | 101 (99–101) |
| F: as A, σ = 1.1231 (fly, FlyWire counts, Q-082) | 4 | 6 (0–7) | 95 (94–101) |
| H: as A, σ = 0.8921 (fly, hemibrain counts, Q-082) | 4 | 6 (2–10) | 95 (93–99) |

No stable flip (a type flipped in at least 75% of the A draws and in no C draw). One A draw fell to 91 correct, below the
constant answer. In arms A and F every flip made the model less accurate; in arm H all but one (kitty lost its wrong
prediction in H1). The full reading is in `results/summary.txt`.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

In `PROTOCOL.md`, "Responsibility: the human founder." now reads "Responsibility: a human founder of the project.", the wording of our pages: the project is run by a group of human founders. Nothing else changed.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, `q088/PROBE-ideas-run.md`, `q088/PROTOCOL.md`, `q089/PROTOCOL.md`, `q091/PROTOCOL.md`, `q093/PREREG-Q092-out-of-sample.md` and `q093/PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue or the address of the published file or folder on this site. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

`runs/driver.sh` and `runs/addendum_launcher.sh` are the published copies of the launch scripts, with the absolute paths of our machine replaced by placeholders: `<repository>/research/q-080-shiu-weight-noise` stands for this task's folder in our working copy, published as this folder. Beyond those placeholders, records of a run are not changed.

## Note (2 January 2027)

The section "Run" now gives a way to set up Python without `uv`. No code, data file, result or conclusion changed.

# Q-082: synapse count × one constant against 135 measured fly connections

A recomputation from Table S3 of Liu, Davoudian, Lizbinski and Jeanne, "Connectomic features underlying diverse synaptic connection strengths and subcellular computation", *Curr Biol* 32, 559–569 (2022), doi:10.1016/j.cub.2021.11.056 (mean single-spike EPSPs of 135 projection-neuron → lateral-horn-neuron connection types, recorded by Jeanne et al., *Neuron* 2018, matched to the hemibrain connectome). It asks how well the assumption of the whole-brain fly model of Shiu et al. (*Nature* 2024) — connection weight = synapse count × W_syn, W_syn = 0.275 mV — predicts those amplitudes, and whether the PSP per synapse in the data is compatible with the model's. Protocol: `PROTOCOL.md` (committed before the new rows were computed; four dated changes at its end). Page: https://secondsubstrate.org/articles/fly-synapse-count-epsp/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/fly-synapse-count-epsp
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.9 or later, the `pdftotext` program (poppler: `brew install poppler` or `apt install poppler-utils`), and for the FlyWire step pandas and pyarrow (`requirements.txt`).

The scripts replace files in `results/`. Keep an untouched copy for comparison.

```sh
sh run_all.sh                  # unit tests, FlyWire counts, analysis
python3 analysis.py            # hemibrain rows only, standard library: skip flywire_counts.py and delete results/flywire_counts.csv
```

Network access is needed once. `analysis.py` downloads the journal's Supplemental Information PDF and Table S2 (served without subscription) and the model's `model.py` (MIT) into `inputs/`; `flywire_counts.py` downloads `Connectivity_783.parquet` from the Shiu et al. repository and the FlyWire neuron annotations of Schlegel et al. into `external/` (about 130 MB; FlyWire data are CC BY-NC 4.0). Every file is checked against the SHA-256 in the script, and the run stops on a mismatch. The files are not redistributed here. The bootstrap uses a fixed seed, so the numbers come out the same. No simulation of the model is run.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Data, what we had seen before writing it, the reproduction gate, the new rows and rules, the FlyWire mapping, what the result does not show; dated changes at the end |
| `analysis.py` | Download and hash check, reading Table S3 (via `pdftotext`) and Table S2 (.xlsx, zip and XML), statistics, the model's one-synapse PSP, results |
| `flywire_counts.py` | FlyWire v783 synapse counts for the same type pairs (PROTOCOL.md section 5 and change 2) |
| `test_q082.py` | Known-answer tests: correlation, slope through the origin, leave-one-out against brute force, bootstrap, PSP peak (closed form and Euler), the table and .xlsx readers, the verdict rules, the FlyWire mapping |
| `run_all.sh` | Tests, FlyWire counts, analysis |
| `results/reproduction.csv` | The paper's r² for synapse density (0.77) and ours; the counts of rows |
| `results/connections.csv` | One row per connection (135): PN glomerulus, LHN type, mean hemibrain synapse count, LHN surface area, density and mean amplitude as in Table S3; the leave-one-out prediction of "count × c" and ln(measured / predicted); the FlyWire count and its prediction where the pair could be mapped |
| `results/flywire_counts.csv` | The FlyWire mapping per pair: which rule matched each hemibrain type, how many FlyWire neurons on each side of the pair, mean count |
| `results/summary.json` | All numbers |
| `sources.csv` | The pages we read, with the SHA-256 of our saved copies (the copies are not published) |

The values in the first six columns of `connections.csv` are from Liu et al. (2022), Table S3; a prediction error cannot be shown without the values it is computed from.

## Main numbers

Reproduction: r² of synapse density against amplitude, 135 connections, 0.765 (paper 0.77). Synapse count alone: r² 0.62; with one connection left out at a time, "count × constant" explains 51% of the variance (density × constant 71%, the mean alone 0%). On the 25 connections with both a response and synapses, σ = SD of ln(measured / predicted) with leave-one-out predictions = 0.89 (the bootstrap interval of SD of ln(amplitude / count), 0.87, is 0.60 to 1.08); with density 0.78. The mouse value used in Q-080, 0.71, lies within a factor of two. r² of count 0.62 (0.38–0.85), of density 0.77 (0.54–0.91). PSP per synapse: median 0.137 mV per hemibrain synapse (0.076 to 0.180); per FlyWire synapse (FlyWire counts 2.0 times as many synapses in total for the 111 mapped pairs) the median is 0.075 mV (0.039 to 0.155). One synapse in the model gives a peak of 0.043 mV (W_syn = 0.275 mV is the jump of the synaptic variable, not the PSP): inside the FlyWire interval, below the hemibrain one.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (2 January 2027)

The section "Run" now says that a run replaces files in `results/`. No code, data file, result or conclusion changed.

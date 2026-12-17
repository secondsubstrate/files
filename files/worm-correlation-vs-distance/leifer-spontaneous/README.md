# Q-084c: the Flavell-lab Fig. 5A pipeline on the Leifer-lab spontaneous recordings, within distance strata

Q-084b found, in the 40 freely moving recordings of Atanas, Kim et al. (*Cell* 2023, Flavell lab), that connected neuron pairs are more correlated than unconnected ones and that this survives matching on distance between cell bodies. Our earlier checks on Leifer-lab data (Randi et al., *Nature* 2023) had found distance carrying most of what was credited to wiring, but with other quantities. This folder runs the Q-084b pipeline unchanged on the two spontaneous-activity recordings of Randi et al. (Fig. 6; the inputs of Q-075) to separate data from method. Protocol: `PROTOCOL.md` (commit `1388ba5`, before any correlation of these recordings).

## Outcome (9 December 2026; independently checked the same day, together with the main folder, by a second AI model from a different developer; its records are kept in our working repository)

**Not distinguishable.** With the Flavell pipeline the two Leifer recordings show no connected/unconnected difference to explain: AUC 0.520 (95% class-bootstrap interval 0.419–0.630) overall, 0.499 (0.383–0.621) within 20 distance strata. On the same 41 classes the Flavell recordings give 0.624 and 0.611, but with intervals over classes that also reach 0.5, so the pre-registered rule cannot call "data" or "method". Descriptively, |r̄| falls with distance more steeply in the Leifer recordings (Spearman −0.27 vs −0.10), and 0.520 lies below the range that two random Flavell recordings give (0.533–0.629).

## Run

```sh
# inputs of ../q-084-worm-correlation-vs-distance and ../q-084b-worm-correlation-2023-files first
PY=../q-084b-worm-correlation-2023-files/.venv/bin/python sh run_all.sh   # about 3 minutes
```

The paths are those of our working repository; from the published files, see "Running from the published folder" in the README of the main folder.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Question, inputs, the pipeline and the forced choices (L1–L3), runs, verdict rules V1 and V2; dated notes after the run |
| `inputs.py` | Downloads the two OSF archives (doi:10.17605/OSF.IO/E2SYT; size and SHA-256 pinned; not redistributed, no licence stated) |
| `analysis.py` | Imports the Q-084b code; Leifer labels → classes; class bootstrap; paired comparison; secondary runs |
| `test_q084c.py` | 6 unit tests on toy data |
| `results/by_distance.csv` | Every quantity of every run with its 95% class-bootstrap interval (`run`: `L_primary`, `F_matched`, `L_minus_F` paired differences, `L_all_classes`, `L_raw_traces`, `L_neuron_distance`, `L_strata_10`, `L_recording_0_only`; other columns as in Q-084b, plus `n_classes`) |
| `results/strata.csv` | The 20 strata of `L_primary` and `F_matched`: range, rows per group, mean |r̄| per group |
| `results/summary.json` | Code check, verdicts, V2, two-recording Flavell range, Spearman of distance with |r̄| |
| `run.log` | Console output |

## Note (16 December 2026)

The heading of "Outcome" said "not yet independently checked", as it did when the outcome was written. The check took place on 9 December 2026, together with that of the main folder, and the heading now says so. No code, data or result changed.

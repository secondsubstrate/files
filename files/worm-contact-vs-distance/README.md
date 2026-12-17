# Q-037: does membrane contact predict causal responses beyond cell-body distance? (*C. elegans*)

An open check of one sentence from R. Ravi's project page (https://www.rohitravi.com/projects/neural-control; code private): "nerve-ring membrane contact predicts the map beyond synapses and cell-body distance; synapses add nothing given contact … partial correlation 0.04, on two EM contact maps". Protocol: `PROTOCOL.md` (committed before any response value was correlated). Page: https://secondsubstrate.org/articles/worm-contact-vs-distance/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/worm-contact-vs-distance
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.12+ with `requirements.txt`.

```sh
uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
PY=.venv/bin/python sh run_all.sh    # inputs (pinned, SHA-256 checked) -> tests -> analysis, about a minute once the inputs are downloaded (about 30 seconds before the S8 rows were added on 8 December 2026); a first run, with the downloads, takes longer (91 and 180 seconds on the two passes of our reader-path check of 7 December 2026)
```

`sh run_all.sh` and not `./run_all.sh`: files downloaded one by one have no execute permission. `git` and network access are needed for the inputs.

`inputs.py` clones the Creamer et al. repository at commit `bba4330` (MIT; measured STAMs and the model's connectome mask), downloads the Skuhersky et al. (2022) position atlas at commit `65967d8`, the Brittin et al. (2021) membrane-contact archive `adjacency.tar.bz2` from Zenodo 4383277, and the `wormneuroatlas` 0.0.7.3 wheel from PyPI (for the Randi et al. 2023 atlas file `funatlas.h5`) and, since 8 December 2026, for the synapse counts of Witvliet et al. 2021, datasets 7 and 8, and of White et al. 1986, used by S8; the package is GPL-3.0-or-later and none of its synapse counts are redistributed here). Nothing from these is redistributed here except the per-pair values in `results/pairs.csv`: STAMs and synapse flags from Creamer et al. (MIT licence), contact areas computed from Brittin et al. (Zenodo record licence CC BY 4.0; the archive README also carries an MIT-style permission notice, Copyright 2020 C. Brittin, S. Emmons and N. Cohen), and distances computed from the Skuhersky et al. atlas. The licence and permission texts are in `results/NOTICE.md`.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Pre-registered statistic, bootstrap, verdict rule and tolerance; dated changes at the end; addenda of 8 December 2026 for S8 and S9 (synapse counts), each written before its numbers were computed |
| `stats.py` | Restricted cubic spline, partial rank correlation, cluster bootstrap over stimulated neurons, verdict, name mapping |
| `analysis.py` | Reads the inputs, builds the pair table, runs the primary and secondary analyses |
| `test_q037.py` | Unit tests on synthetic data (15) |
| `results/partial_correlations.csv` | Every partial correlation with its 95% cluster-bootstrap interval; the rows with subset `S8_frame` were added on 8 December 2026 (protocol addendum) |
| `results/descriptive.csv` | Contact vs distance, fraction of pairs in contact per distance interval, agreement of the two animals |
| `results/pairs.csv` | The 7,136 analysis pairs: test and train STAM, atlas distance, contact area in each animal, synapse flags |
| `results/summary.json` | Eligible neurons (126) and neurons that occur in at least one analysed pair (120; 94 stimulated), the same for the atlas check (173 / 158 / 139), headline numbers and the verdict; block `S8_weighted_synapses`: pairs, the neuron dropped, shares of pairs with a synapse, the S8 values and the reading fixed in the addendum, the S9 values and their reading |
| `results/NOTICE.md` | Licence and permission notices for the redistributed values |

## Columns of `partial_correlations.csv`

`analysis` (`primary`; `S1_with_synapses` controls synapses in both directions too; `S2_synapse_given_contact` is the synapse j→i given distance and contact; `S3_abs_stam` uses |STAM|; `S4_by_distance` within distance intervals; `S5_train_stam` uses the training-split STAM on the pairs measured in both splits; `S6_randi_atlas_dFF` uses the Randi et al. atlas ΔF/F; `S7_any_contact` uses contact > 0; the rows added on 8 December 2026 use the 6,966 pairs whose neurons occur in the Witvliet et al. files, all but those of VB1: `S8_weighted_synapses_witvliet` controls distance and log(1 + synapse count) for chemical synapses in each direction and electrical junctions, mean of Witvliet datasets 7 and 8; `S1_with_synapses_on_S8_frame` is S1 on the same pairs; `S8b_weighted_synapses_four_datasets` uses the mean of four connectomes, the two of White et al. 1986 included; `S8c_any_synapse_witvliet` uses present/absent in place of the counts; `S8d_posthoc_any_and_weighted_witvliet` uses both and was added after the S8 numbers were seen; `S9_synapse_count_given_contact` is the rank of the synapse count from the stimulated to the responding neuron (chemical plus electrical, same files) given distance and the rank of contact, under a second addendum; `S2_synapse_given_contact_on_S8_frame` is S2 on the same pairs; `S9b_chemical_count_given_contact` uses the chemical count only; `S9c_synapse_count_given_distance_only` leaves contact out); `animal` (`l4` = JSH, `adult` = N2U contact map); `subset` (`S8_frame` = the 6,966 pairs of the S8 rows); `rho` (partial Spearman correlation given a restricted cubic spline of distance: 5 knots, or 3 knots within the distance subsets of S4); `lo`, `hi` (95% cluster bootstrap over stimulated neurons, 2,000 resamples, seed 20261207); `n_pairs`; `n_clusters` (stimulated neurons); `ravi_0.04_in_ci` (whether 0.04, Ravi's value for contact, lies in the interval; blank in the eight synapse rows added with S9, where the comparison does not apply; the S2 rows of 7 December carry a value, which should be ignored for the same reason).

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

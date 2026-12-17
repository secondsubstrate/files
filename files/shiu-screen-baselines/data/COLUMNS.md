# Origin and licence of every column

Sources: **[S]** Shiu et al. 2024, *Nature* 634:210–219, doi:10.1038/s41586-024-07763-9, Supplementary Table 3 (CC BY 4.0, with the article; attribution: Shiu et al. 2024). **[R]** `sez_neurons.pickle` in github.com/philshiu/Drosophila_brain_model at commit 91bdd1e7 (repository MIT; the IDs are FlyWire v630 root IDs). **[F]** FlyWire v630 connectivity as distributed in that repository (FlyWire data: CC BY-NC 4.0, https://join.flywire.ai/guidelines). **[Q]** computed by this project.

Licence of a column computed from others: CC BY 4.0 with attribution to [S] if it uses [S]; CC BY-NC 4.0 if it uses [F]; CC0 if it uses only [Q] and identifiers.

## data/screen_types.csv (one row per screened type, in the order of [S])

| Column | Origin | Licence |
|---|---|---|
| `table_order` | [Q] row number in [S] | CC0 |
| `type` | [S] first column | CC BY 4.0 [S] |
| `pickle_name` | [R] key matched to `type` ignoring case | identifier |
| `label` | [Q] 1 if `observed_fraction` > 0 | CC BY 4.0 [S] |
| `observed_fraction` | [S] "MN9 Optogenetic Activation Rate" | CC BY 4.0 [S] |
| `model_score` | [Q] round((`mn9_50hz_left` + `mn9_50hz_right`) / 2, 12) | CC BY 4.0 [S] |
| `mn9_50hz_left`, `mn9_50hz_right`, `mn9_200hz_left`, `mn9_200hz_right` | [S] "50/200 Hz MN9_Left/Right" | CC BY 4.0 [S] |
| `published_shortest_path` | [S] "Shortest Path" | CC BY 4.0 [S] |
| `n_neurons`, `root_ids` | [R] | identifiers |
| `lines` | [S] "Split-GAL4 behavioral information" | CC BY 4.0 [S] |

## results/scores_by_type.csv

| Column | Origin | Licence |
|---|---|---|
| `table_order`, `type`, `label`, `observed_fraction`, `n_neurons` | as in `screen_types.csv` | as there |
| `model` | `model_score` | CC BY 4.0 [S] |
| `P1`, `P2`, `P3` | [Q] from [F] and [R] | CC BY-NC 4.0 |
| `model_200hz` | [Q] mean of the two 200 Hz columns of [S] | CC BY 4.0 [S] |
| `published_shortest_path` | [Q] minus the path length of [S]; "No path" = −99 | CC BY 4.0 [S] |

## results/positive_control_rates.csv

| Column | Origin | Licence |
|---|---|---|
| `type`, `label`, `published_mean_hz` | as `type`, `label`, `model_score` above | CC BY 4.0 [S] |
| `ours_mn9_…_hz`, `ours_mean_hz` | [Q] our simulations of the Shiu model (its code, MIT) on [F] | CC BY-NC 4.0 |

`results/metrics.csv`, `results/bootstrap.csv`, `results/summary.txt`: summary statistics computed by [Q] from the columns above; we place them under CC BY-NC 4.0 with attribution to [S] and FlyWire. `results/power.csv`: synthetic, CC0. `runs/log.jsonl`: CC0.

`independent_impl/scores_by_type.csv` and `*.json`: the same quantities as our files of the same names, computed independently; same licences column by column.

Ryan's archive (fly-real-conditions v0.2.1, doi:10.5281/zenodo.24580832; data CC BY 4.0, code MIT) is used only to cross-check the type-to-neuron map; nothing from it is copied into these files.

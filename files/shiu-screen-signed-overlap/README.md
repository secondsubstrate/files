# Q-083c: signed overlap — synapse geometry plus the transmitter sign — against the Shiu et al. (2024) screen

Q-083b found that the overlap of a type's output synapses with other neurons' synapses onto MN9 ranks the 106-type
screen above chance (AUROC 0.78) but with low average precision (0.27; model 0.72), and noticed afterwards that most
high-overlap negatives are inhibitory. This folder tests that hypothesis — suggested by the same data, so not an
independent test — by weighting each output site with its neuron's sign, the sign the model itself uses.

Protocol: `PROTOCOL.md` (committed in `cff2f37` before any signed score; changes at its end).

**Result (primary S_frac_5, the model's sign).** AP 0.55, AUROC 0.76, 6 of the top 11 positive.
- Part A (does the sign add to geometry, on AP): *supported* — +0.28 over unsigned overlap (95% interval +0.06 to
  +0.48); AUROC unchanged (−0.02, −0.20 to +0.13). Partly built in, because the hypothesis came from these data.
- Part B (against the model), rule 3: **signed overlap ranks above chance; the model is not distinguishable from it**
  — by AUROC the model is better (+0.09, +0.03 to +0.16), by AP the interval just includes zero (+0.17, −0.01 to
  +0.33). Signed overlap's AP (0.55) is above P2's (0.42), not distinguishably.
- Four positive types are inhibitory by the model's sign; signed geometry ranks them low, and the model gives all
  four a rate of 0 as well.


## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/shiu-screen-signed-overlap
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

**Running from the published folders.** The scripts find the folders they read from by the names those folders have in our working repository. Download this folder and [`shiu-screen-baselines/`](https://secondsubstrate.org/files/shiu-screen-baselines/README.md), [`shiu-screen-distance/`](https://secondsubstrate.org/files/shiu-screen-distance/README.md) and [`shiu-screen-overlap/`](https://secondsubstrate.org/files/shiu-screen-overlap/README.md) side by side, each into a folder named as on the site (see "Get the files" in each README), then add the repository names once, in the parent folder, and go into this folder:

```sh
ln -s shiu-screen-baselines q-032-shiu-screen-baselines
ln -s shiu-screen-distance q-083-shiu-screen-distance
ln -s shiu-screen-overlap q-083b-shiu-screen-overlap
cd shiu-screen-signed-overlap
```

Then, in this folder:

```sh
sh run_all.sh     # Python 3.12+ with numpy; about 10 minutes on one core
```

`data/neuron_sign.csv` is committed; `signs.py` rebuilds it (pyarrow; the model's connectivity file from Q-032's
inputs, SHA-256 checked). The synapse subset, ID map and unsigned scores come from `../q-083b-shiu-screen-overlap/`.

The published `data/neuron_sign.csv` is enough for `run_all.sh`. To rebuild it with `signs.py`, run `python3 inputs.py` in `shiu-screen-baselines/` and link the connectivity file it downloads into this folder: `mkdir -p external && ln -s ../../shiu-screen-baselines/external/2023_03_23_connectivity_630_final.parquet external/` (run in this folder; `signs.py` checks its SHA-256).

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | hypothesis and its origin, sign source, rules; changes after the commit |
| `signs.py`, `data/neuron_sign.csv` | per screened neuron: the model's sign, `top_nt`, sign from `top_nt` |
| `signed.py` | signed overlap scores |
| `analysis.py` | metrics, bootstrap, both parts of the rules, descriptive numbers |
| `test_q083c.py` | tests on toy data |
| `results/signed_by_type.csv`, `metrics.csv`, `bootstrap.csv`, `summary.json` | results |
| `run.log` | output of the run |

Licence: code MIT; `data/` and `results/` CC BY-NC 4.0 with attribution as in Q-083b and to Shiu et al. (2024) and
Eckstein et al. (2024).

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

The scripts read files from the folders of other tasks by their names in our working repository (`../q-0…/`), which a reader who downloads the published folders does not have. The section "Run" now says which published folders are needed, how to give them those names and where `signs.py` expects the connectivity file. `publish.sh`, our internal script that copied this folder to the site, is no longer published here: it works only inside our working repository. No analysis code, data file or result changed.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue or our fact-check log. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (2 January 2027)

In the section "Run", the setup of the folders now comes before the command that needs it and ends with the step into this folder. The upper bound of the AUROC interval for signed minus unsigned overlap is corrected here from +0.14 to +0.13, as in the published results and the article. No code, data file, result or conclusion changed.

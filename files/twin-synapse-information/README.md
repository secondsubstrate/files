# Q-086: how many bits about its shared history does a synapse's size carry?

The mutual information between the sizes of «twin» synapses — two synapses made by the same axon on the same dendrite (or, in one data set, the same pair of cells) — in three open data sets: Bartol et al., *eLife* 4:e10778 (2015), rat CA1; Dorkenwald et al., *eLife* 11:e76120 (2022), mouse visual cortex L2/3; Kasthuri et al., *Cell* 162:648 (2015), mouse somatosensory cortex, as paired by Dvorkin and Ziv, *PLoS Biology* 14:e1002572 (2016). If the two sizes are conditionally independent given their shared history, the twin mutual information bounds from below what one size says about that history (data-processing inequality); we estimate it from the correlation of log sizes with a joint Gaussian model, and the estimates are not themselves guaranteed minima. It is compared with the «4.7 bits per synapse» capacity count of Bartol et al., which is a different quantity. Protocol: `PROTOCOL.md` (committed before any new Q-086 pair statistic was computed — the Q-085 pair statistics were already known; amendments at its end); what we had seen before: `PROBE-task.md`; all runs: `RUNLOG.md`. Page: a section of https://secondsubstrate.org/articles/synapse-bits-precision/ (Q-085).

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/twin-synapse-information
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.9 or later; no packages to install.

The scripts replace files in `results/`. Keep an untouched copy for comparison.

```sh
sh run_all.sh     # unit tests, the analysis, addendum B (about 3 more minutes), addendum C (about 1.5 minutes)
```

The first run downloads, and checks by SHA-256: the authors' archive of Bartol et al. (545 MB, from the address in the paper; set `BARTOL_TARBALL=/path/to/suppfiles.tar.gz` if you have it), the Dorkenwald table (0.3 MB, Zenodo), and the S1 Data spreadsheet of Dvorkin and Ziv (0.2 MB, PLoS). The Bartol archive has no licence statement and is not redistributed. Reading the Bartol files and finding the pairs is done by the Q-085 code (`q085_analysis.py` in this bundle; `../q-085-synapse-bits-precision/analysis.py` in the repository). After the downloads the run takes about 25 seconds; every resampling uses a fixed seed per row.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | Question, data, what we had seen, gates G1–G3, estimators, rows R1–R5, words fixed for the page, kill criteria, amendments A1–A4 |
| `PROBE-task.md` | Before the protocol: why Motta et al. 2019 could not be used, where the Kasthuri pairs are, what Dorkenwald publish for the gate, novelty search |
| `RUNLOG.md` | Every run with its output |
| `analysis.py` | Downloads and hash checks, xlsx reader (standard library), estimators, rows, wording rules |
| `q085_analysis.py` | Copy of the Q-085 code that reads the Bartol files and identifies the pairs (bundle only) |
| `test_q086.py` | Known-answer tests: digamma, symmetric correlation, Gaussian mutual information, the KSG estimator against the analytic value for correlated and independent Gaussian samples, the xlsx reader, the grouping of Kasthuri pairs |
| `results/rows.csv` | One line per row: pairs, clusters, r with 95% interval, I_G with interval, permutation null and p, history-model value, KSG where computed |
| `results/summary.json` | Everything, including gate details and the outcome of each wording rule |
| `sources.csv` | Pages read, with SHA-256 of our saved copies (Dvorkin and Ziv full text; the Q-085 copies of the two eLife papers) |
| `addendum_b.py` | Q-086b (protocol addendum B): two-state mixture fit, information in the pair of states and in within-state residuals (Dorkenwald); controls «same axon, different dendrite» and «different axon, same dendrite» from the Kasthuri pairs' synapses; Bartol's formula on the Kasthuri pairs with a random-pair baseline |
| `test_q086b.py` | Known-answer tests for it: EM on a synthetic mixture, the threshold, 2 × 2 information, phi, within-stratum permutation |
| `results/addendum_b_rows.csv`, `results/addendum_b.json` | Its rows and everything else it computes, including the wording rules WB1–WB3 |
| `PROBE-ideas-run-c.md` | Before addendum C: the two fly data sets, their hashes and counts, novelty search |
| `fly_data.py` | Q-086c readers: Barnes et al. 2022 S1 File; the two pickled tables of Fritz et al. 2025 (pinned SHA-256, decoded with local stand-ins for nine pickle globals; `pickle.load` on the real classes is never used); CATMAID skeleton download |
| `rda_read.py` | Minimal reader of R `.rda` data files (standard library; used for the gate diagnostic) |
| `addendum_c.py` | Q-086c (protocol addendum C): twin information in two fly larva data sets, the same-release-site control, same-pre and same-post controls, the authors' branch pieces; gates G4, G5a, G5b |
| `test_q086c.py` | Tests for them: a hand-built pickle decoded and a foreign global refused; cluster-sum correlation equals the pair-level one; merge rule; the branch split against a hand tree; weighted least squares; p of Pearson r; a hand-built `.rda` |
| `results/addendum_c_rows.csv`, `results/addendum_c.json` | Its rows, gates, the post hoc gate diagnostic, wording rules WC1–WC2 and skeleton hashes |
| (repository only) `sources/elife_rp108643.json`, `sources/barnes2022_plosone.xml` | Saved full texts of the two fly papers; listed with SHA-256 in `sources.csv`, not shipped in this bundle |

## Main numbers (bits = mutual information between twin sizes, Gaussian estimate from the symmetric correlation of log sizes; 95% bootstrap intervals)

| Data set | Pairs | r | Bits |
|---|---|---|---|
| Bartol, rat CA1, spine head volume, ten pairs | 10 | 0.81 (0.35–0.99) | 0.76 (0.10–2.70) |
| — without the one off-diagonal pair (post hoc) | 9 | 0.97 (0.75–0.99) | 1.95 (0.60–2.96) |
| — same axon, different dendrite (control) | 128 | −0.06 (−0.23–0.08) | 0.00 |
| Dorkenwald, mouse V1, spine head volume, two-synapse connections | 160 | 0.42 (0.28–0.54) | 0.14 (0.06–0.25); KSG 0.13 |
| Kasthuri, mouse S1, PSD size | 124 (85 groups) | 0.26 (0.05–0.42) | 0.05 (0.00–0.14); KSG 0.06 |
| Kasthuri, spine volume | 124 (85 groups) | 0.41 (0.24–0.54) | 0.13 (0.04–0.25) |

Gates: Bartol median pair CV 0.0829 (paper 0.083); Dorkenwald r of log spine volumes, mirrored, 0.4176 (paper 0.418); Kasthuri r of PSD sizes 0.2295 (Dvorkin and Ziv 0.23), 124 pairs in 85 groups. Capacity count for comparison: 4.72 bits (Bartol). Motta et al. 2019 was not used: its data server no longer exists in DNS (`PROBE-task.md`).

## Addendum B (Q-086b): what the cortical 0.14 bits are made of; Kasthuri controls

| Row | Bits (95% interval) |
|---|---|
| Dorkenwald: pair of states, our two-state fit on all 1,961 synapses (boundary 0.10 µm³) | 0.06 (0.01–0.14); ratio to the Gaussian size estimate 45% (11–95%), a ratio of two estimators, not a partition |
| — same, the authors' state parameters for two-synapse connections (boundary 0.07 µm³) | 0.14 (0.06–0.25), 100% (56–176%) |
| — within-state residual sizes, 112 same-state pairs | 0.00 (0.00–0.04); r 0.04 (−0.17–0.23) |
| — hidden states of the authors' model (arithmetic on their Table 3) | 0.31 |
| Kasthuri controls (the 187 synapses were selected through twin groups, and many control pairs reuse a synapse): same axon, different dendrite, 64 pairs (PSD) | r −0.08 (−0.32–0.08): none |
| Kasthuri, different axon, same dendrite, 1,751 pairs (PSD) | r −0.01 (−0.04–0.02): none |
| Bartol's formula on the Kasthuri twins, range 60 (PSD / spine volume) | 3.17 (3.03–3.54) / 3.43 (3.10–3.71); random pairs 2.99 / 3.05 |

Wording rule WB1 (fixed before the numbers): «the data do not tell the two apart» — no analog part is found, but the state's share depends on the boundary.

## Addendum C (Q-086c): the fly larva

Same measure on *Drosophila* larva synapses (postsynaptic density area), protocol addendum C. Data: Fritz et al., eLife reviewed preprint 108643 (2025), nociceptive circuit mdIV → local interneurons at the first (L1) and third (L3) larval stage; Barnes et al., *PLoS ONE* 2022, four circuits of the L1 larva. One synapse = one release site (connector) on one postsynaptic neuron.

| Row | Pairs (clusters) | r | Bits (95% interval) |
|---|---|---|---|
| Fritz L1, twins, all pairs within a connection | 1,771 (41) | 0.06 (−0.03–0.20) | 0.003 (0.000–0.029) |
| Fritz L3, twins, all pairs within a connection | 34,033 (54) | 0.01 (−0.00–0.02) | 0.0001 (0.0000–0.0003) |
| Fritz L3, the notebook's branch pairs (125; nine join pieces of different neurons, see RUNLOG) | 125 | 0.18 (0.03–0.33) | 0.025 (0.0005–0.081) |
| Fritz L3, one release site, different postsynaptic neurons | 741 (426) | 0.09 (0.03–0.16) | 0.007 (0.0005–0.019) |
| Fritz L3, same presynaptic neuron, different neurons and sites | 172,879 (6) | −0.00 (−0.01–0.00) | 0.0000 |
| Fritz L1, one release site, different postsynaptic neurons | 148 (89) | 0.07 (−0.06–0.21) | 0.003 (0.000–0.033) |

Gates: the median-area ratio of the two pickles (0.80572) and the branch pairs as printed by the authors' notebook (25 pairs, r 0.190; 125 pairs, r 0.185) are reproduced exactly; the paper's text gives other pair counts (37 and 172). The Barnes data fail their gate — the published regression of summed area on count (R² 0.905) gives R² 0.880 from the file and from the authors' own edge table — so their rows are in `results/addendum_c.json` but not used. Wording rule WC1 (fixed before the numbers): in both stages «in the fly larva twins share almost nothing» (upper ends below 0.059 bits, the lower end of the cortical interval).

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026)

`PROBE-ideas-run-c.md`, which this README and `PROTOCOL.md` cite as the record of what was seen before addendum C, was missing from this folder from 12 December 2026, when the files of the independent checks were withdrawn from publication. It is published again. Its last section, about the order of our internal task queue and the timing of the independent check, is replaced by a one-line note; the sections on the question, the data, the counts and the novelty search are unchanged. No number, result or verdict changed.

## Note (16 December 2026): addresses of our internal files

In `PROBE-task.md` and `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our task queue, our drafts, the address of the published file or folder on this site or a note that the file is kept in our working repository and not published. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

Paths of our working repository remain in code and in the run log, which are not changed after the fact: the docstring of `analysis.py` (`research/q-085-synapse-bits-precision/analysis.py`, published as `/files/synapse-bits-precision/analysis.py`), a comment in `q085_analysis.py` (`research/q-080-shiu-weight-noise/PROTOCOL.md`, published as `/files/shiu-weight-noise/PROTOCOL.md`), and one entry of `RUNLOG.md`, which points to our fact-check log (`docs/drafts/fact-check-log.md`).

## Note (17 December 2026): the project's previous web address

In `q085_analysis.py`, our copy of the Q-085 script, the address from which its function `load_loo_errors` downloads `/files/synapse-size-strength/results/loo_P.csv` used the project's previous web address; it now uses https://secondsubstrate.org. The Q-086 analyses do not call that function; nothing else changed, and nothing was recomputed. The note of 16 December leaves paths in code as they were; this address is changed because it is a working download address, used when the script is run on its own. (The same note says that the run log is not changed after the fact; `RUNLOG.md` was changed once, on 12 December, to replace names of AI models, as the note of that day says.)

## Note (2 January 2027)

The section "Run" now says that a run replaces files in `results/`. No code, data file, result or conclusion changed.

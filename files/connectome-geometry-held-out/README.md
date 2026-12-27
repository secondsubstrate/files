# Does the Connectome Still Beat Geometry When the Time Course Is Fitted on Other People? — files

These files hold the code and the summary results behind [the article](https://secondsubstrate.org/articles/connectome-geometry-held-out/). They test a comparison that Lluís Torres-Hugas, Luiz Pessoa and Alex Arenas made in-sample, with the model’s time course fitted on other participants and with each held-out participant’s own resolution matrix and a fitted signed multiplier. The comparison comes from “Linking connectome structure to transient brain dynamics” ([bioRxiv, version 1, 17 December 2026](https://doi.org/10.64898/2026.12.16.774499), CC BY 4.0, not peer reviewed).

The calculation runs the authors’ public code on their public processed data, both unchanged: [github.com/llui2/meg-transient-dynamics](https://github.com/llui2/meg-transient-dynamics), release v2.0.0, commit `cf211d0fd47e1f252b59707622218d464726a30d`, MIT licence, archived at [doi:10.5281/zenodo.24335696](https://doi.org/10.5281/zenodo.24335696). Their data are not in this folder. See “Data and terms” below before you download them.

## What is here

- [q180.py](q180.py) — the calculation: the reproduction check, check A (held-out participants), check B (forecast in time) and the summaries.
- [test_q180.py](test_q180.py) — tests on simulated data with a known answer, and tests of the summaries and of the outcome rule.
- [split_spread.py](split_spread.py) — descriptive, added after the run: how the main quantity varies over the 100 splits.
- [results.json](results.json) — group-level results of checks A and B.
- [reproduction.json](reproduction.json) — our rerun of the authors’ fits against their saved results and against their Table S3.
- [split_spread.json](split_spread.json) — the output of `split_spread.py`.

## What is not here, and why

- **The authors’ signals and mixing matrices.** They are the authors’ files, derived from Human Connectome Project (HCP) data. Get them from the authors’ repository.
- **Our scores for each participant** (`participant_scores.csv`, written by `q180.py summarize`) **and the raw arrays of both checks** (`out/a.npz`, `out/b.npz`). They are data about individuals derived from HCP data. The HCP terms allow derived data to be redistributed only under the same terms, and we could not see how to ensure that on an open page. The rows are numbered in the order of the participant list in the authors’ public code, so the numbering does not hide who is who. Running the code regenerates these files.
- **Our rerun of the authors’ per-recording fits.** It carries HCP participant numbers. `reproduction.json` gives the comparison.

## How to run

Python 3.12 with the package versions the authors used. The authors’ repository is about 1.5 GB.

```sh
git clone https://github.com/llui2/meg-transient-dynamics
git -C meg-transient-dynamics checkout cf211d0fd47e1f252b59707622218d464726a30d
python3.12 -m venv env
env/bin/pip install numpy==2.5.4 scipy==1.18.1 pandas==3.1.0 nibabel==5.4.2 networkx==3.7
export Q180_AUTHORS=$PWD/meg-transient-dynamics
mkdir -p out
env/bin/python test_q180.py                                 # about 1.5 minutes
env/bin/python q180.py run-a --workers 8 --out out/a.npz    # about 18 minutes on a laptop
env/bin/python q180.py run-b --workers 8 --out out/b.npz    # about 3 minutes
env/bin/python q180.py summarize out/a.npz out/b.npz        # writes results.json and participant_scores.csv
env/bin/python split_spread.py out/a.npz > split_spread.json
```

For the reproduction check, run the authors’ own stage `./run.sh fit spectrum` in a copy of their repository with a fresh `MEG_CACHE` (about 6 minutes), then `env/bin/python q180.py check-reproduction <the new spectrum.csv>`.

## The plan, fixed before the calculation

We committed three things to our repository in this order on 19 December 2026: what we had read and what the files allow (commit `f2579964`), the plan below (`381340ff`), and the code with its simulated test (`d602f562`). The results came after (`45c87e2b`). An independent reviewer confirmed the order of the commits. A commit history cannot by itself prove when a first run took place.

**Setting.** As in the authors’ Figure 3: 100 parcels (Schaefer2018), all 99 non-constant graph modes, the authors’ band-pass filter and their search for the relaxation time τ between 0.001 and 10 s (`fit_wide`), the window from −0.1 to 0.9 s. Bands: 2–4, 4–6, 6–9 and 9–13 Hz. Networks: Structural, EDR and Local (`Geometric` in the files). The participant is the unit. The four conditions and the four bands are averaged within each participant with equal weights. Every difference is Structural minus control.

**Step 1, reproduction.** Rerun the authors’ `spectrum` stage. Tolerances: |ΔR²| ≤ 10⁻⁶ for each of the 7,344 fits, and 0.01 percentage points for each of the eight entries of Table S3 between 2 and 13 Hz.

**Check A, held-out participants (primary).** One hundred random splits of the 51 participants into halves of 25 and 26 (`numpy.random.default_rng(180)`), each used in both directions. On the training half: average the filtered signals and the resolution matrices, fit τ with the authors’ function, compute the 198 coefficients by least squares, and keep the latent trajectory. For each held-out participant j the prediction is that trajectory passed through j’s own resolution matrix R_j and multiplied by one number g = ΣP·X / ΣP², fitted to j’s own response over all parcels and samples. R² follows the authors’ formula (25) on j’s data. The benchmark (called “ceiling” in the plan and in `results.json`) is the same calculation with the training half’s average signal as the prediction.

**Main quantity.** D_A: we subtract the higher of the two controls’ mean scores from Structural’s mean score, with means taken over participants. This equals the smaller of the two mean paired differences. The 95% interval comes from 10,000 bootstrap resamples of participants (`default_rng(1800)`), and we choose the better control again in each resample. The splits are not redrawn inside the bootstrap.

**Gate A.** If the benchmark, averaged over the four bands, is at least 0.10, check A gives the outcome. Otherwise A is reported descriptively and check B gives the outcome. The plan set no gate for single bands.

**Check B, forecast in time (fallback).** Within each recording, filter the signal cut at 0.4 s, fit on −0.1 to 0.4 s, and continue the fitted modal functions to 0.4–0.9 s. The target is the authors’ signal, filtered over the whole epoch. No multiplier. Gate B: the best network’s mean forecast R² must be at least 0.05.

**Outcome rule**, applied to unrounded numbers, with [lo, hi] the 95% interval of D and m = 0.01:

| Condition | Outcome in `results.json` |
| --- | --- |
| lo > 0 | `holds` |
| hi < 0 | `reverses` |
| lo ≤ 0 ≤ hi and hi < m | `disappears` (an advantage of one percentage point or more is ruled out) |
| lo ≤ 0 ≤ hi and hi ≥ m | `undecided` |
| both gates closed | `undecided: no out-of-sample check is possible on the public files` |

**Descriptive, with no rule:** differences for each band and control; check A without the multiplier; the distribution of τ.

**Tolerance for an independent second implementation:** 10⁻⁶ on participant-level R², on D and on the interval limits; the outcome must match exactly.

## Results

All differences are in percentage points of R² (100 · ΔR²).

| Quantity | Value | Field in `results.json` |
| --- | --- | --- |
| Benchmark, mean over bands | 0.119 (gate A open; threshold 0.10) | `A.ceiling`, `A.gate_open` |
| R² on held-out participants: Structural, EDR, Local | 0.103, 0.098, 0.092 | `A.mean_r2` |
| **D_A over the better geometric network (EDR in this sample)** | **+0.56, 95% interval 0.25 to 0.87** | `A.main.D`, `A.main.ci`, `A.main.best_control` |
| Structural − EDR alone | +0.56 (0.25 to 0.87) | `A.main.per_control.EDR` |
| Structural − Local alone | +1.10 (0.72 to 1.48) | `A.main.per_control.Geometric` |
| Outcome | `holds` (check A is primary) | `primary`, `outcome` |
| Without the multiplier: R² | −0.103, −0.110, −0.112; benchmark 0.018 | `A.nogain.mean_r2`, `A.nogain.ceiling` |
| Without the multiplier: D_A over the better geometric network | +0.64 (−0.91 to +1.55) | `A.nogain.main.D`, `A.nogain.main.ci` |
| Without the multiplier: Structural − EDR alone | +0.64 (−0.69 to +2.03) | `A.nogain.main.per_control.EDR` |
| Median multiplier over the three networks | 0.33 | `A.gain_median` |
| Check B: mean forecast R² | −0.113, −0.146, −0.124 (gate B closed; threshold 0.05) | `B.mean_r2`, `B.gate_open` |

The outcome rule applies to the first D_A row only. The plan set no rule for the variant without the multiplier, and the difference between the two estimates was not tested. With the multiplier, the interval over the better control and the interval against EDR alone differ only in the third decimal of a percentage point (upper limits 0.869 and 0.870), because Local is the better control in some resamples.

By band, Structural − EDR on held-out participants (`A.bands.*.per_control.EDR`), next to the authors’ in-sample means from Table S3. These are descriptive.

| Band (Hz) | Held-out | Authors, in-sample |
| --- | --- | --- |
| 2–4 | +1.01 (0.34 to 1.69) | 0.96 |
| 4–6 | +1.65 (0.98 to 2.36) | 4.60 |
| 6–9 | −0.25 (−0.67 to 0.18) | 4.87 |
| 9–13 | −0.19 (−0.33 to −0.06) | 1.00 |

Reproduction (`reproduction.json`): 7,344 fits, largest |ΔR²| 5.0 · 10⁻¹², all eight entries of Table S3 within 0.01 percentage points. Over the 100 splits (`split_spread.json`), the lead over the better geometric network in each split runs from +0.14 to +0.95 and is positive in all of them. These are divisions of the same 51 people.

Two independent implementations, one of them by an AI model from a different developer, reproduced all 357 participant-level scores within 10⁻⁶, and the outcome. Each was written from the plan before its author read our code or results. Those implementations are not part of these files.

In the simulated test (`test_q180.py`), check A favoured Structural when the simulated responses came from Structural (D_A = +13.2) and EDR when they came from EDR (−18.5). With the signs of the parcels scrambled, the benchmark fell to 0.020, below the gate.

## Departures from the plan, and corrections after review

- **Time origin in check B.** The plan put the origin of the temporal basis at −0.1 s. The code uses the first training sample, −0.0988 s. With τ fixed, this changes no forecast R² by more than 4.7 · 10⁻¹⁴. The code and the numbers are left as run.
- **Numerical gaps between implementations in check B** (up to 3.8 · 10⁻⁶ in R² for single recordings, 2.4 · 10⁻⁷ for participants) come from τ. The authors’ search returns a slightly different τ when the same input numbers are stored in a different memory order, in one example 0.4662406425 against 0.4662405587. An earlier note of ours wrongly blamed the time origin.
- **The benchmark is not the agreement of two group means.** The plan called it “the agreement of two halves of the sample”. It is the transfer of one half’s mean to single people after fitting g to each person’s data.
- **The multiplier does more than convert units.** The plan justified g by differing amplitude units. In the data g is negative in 21–22% of cases for the three networks and 18% for the benchmark, and its median is 0.33. Without g, D_A is +0.64 and its interval includes zero. The plan set no outcome rule for that variant.
- **Benchmark in the simulated test.** The plan expected about 0.5. The test gave 0.29 and 0.28. Its assertion was only that the benchmark is above the gate. The benchmark is a reference point, not an upper bound: in that test the model on the true network scored 0.50.
- **Width of the interval.** The plan guessed that ignoring the shared training halves makes the interval too narrow. Neither the direction nor the size of that effect was measured.
- **Added after the run or after review:** `split_spread.py`; the counts of participants; tests of the summaries, of their guards and of the borders of the rule. They do not change `results.json`.

## Limits

One parcellation (100 parcels) and one frequency range (2–13 Hz). The matrix R_j and the multiplier g come from the held-out participant. The benchmark was 0.119, just 0.019 above our threshold of 0.10. Reversing time or randomly flipping regional signs gave rough reference scores of 0.015 to 0.020. These checks do not establish a chance level. We did not subtract them. The interval treats the predictions as fixed. Check B is uninformative: its training signal is distorted near the cut (in the two slowest bands it agrees with the authors’ filtered signal over the fitting window with an R² of about 0.3), and it is not a forecast from the past of the original MEG recording, because the authors’ source reconstruction uses the whole epoch. The archive holds only responses pooled over two runs, so a test from one run to the other cannot be made with these files.

## Data and terms

The authors’ processed files are derived from WU-Minn HCP Open Access data and are subject to the [HCP Open Access Data Use Terms](https://www.humanconnectome.org/study/hcp-young-adult/document/wu-minn-hcp-consortium-open-access-data-use-terms). They hold a trial-averaged response and a resolution matrix for each participant and condition: data about individuals, not group summaries. Under those terms the released HCP data “are not considered de-identified”, and we make no claim that they are. Anyone who uses HCP data or data derived from them agrees, among other things, not to attempt to establish the identity of, or to contact, any participant, and to redistribute original or derived data only under the same terms. We did not download original HCP recordings and made no attempt to identify or contact anyone. If you run this code, the per-participant files it writes are derived HCP data, and the same terms apply to them.

Acknowledgment, in the wording the HCP asks for: Data were provided in part by the Human Connectome Project, WU-Minn Consortium (Principal Investigators: David Van Essen and Kamil Ugurbil; 1U54MH091657) funded by the 16 NIH Institutes and Centers that support the NIH Blueprint for Neuroscience Research; and by the McDonnell Center for Systems Neuroscience at Washington University.

HCP methods: Van Essen DC, Smith SM, Barch DM, Behrens TEJ, Yacoub E, Ugurbil K, for the WU-Minn HCP Consortium (2013). The WU-Minn Human Connectome Project: An overview. NeuroImage 80:62–79, [doi:10.1016/j.neuroimage.2013.05.041](https://doi.org/10.1016/j.neuroimage.2013.05.041). Larson-Prior LJ, Oostenveld R, Della Penna S, Michalareas G, et al. (2013). Adding dynamics to the Human Connectome Project with MEG. NeuroImage 80:190–201, [doi:10.1016/j.neuroimage.2013.05.056](https://doi.org/10.1016/j.neuroimage.2013.05.056).

See [LICENSE](LICENSE) for terms on our own work. The authors’ code is under the MIT licence and their preprint under CC BY 4.0. Table S3 values in `q180.py` and `reproduction.json` are quoted from the preprint.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/connectome-geometry-held-out
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

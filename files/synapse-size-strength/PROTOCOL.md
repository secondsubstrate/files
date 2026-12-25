# Protocol: how precisely do ten connections let synapse size predict synapse strength? (Holler et al., *Nature* 2021)

*Task Q-078 (in our task queue). Written 2026-12-08. The git commit that adds this file is the timestamp; it precedes the analysis script and every number in section 4. What we had already looked at before writing it is listed in section 2, in full. Changes after the commit are listed at the end with a date and a reason.*

## 0. What is being checked

Holler, Köstinger, Martin, Schuhknecht and Stratford, "Structure and function of a neocortical synapse", *Nature* 591, 111–116 (2021), doi:10.1038/s41586-020-03134-2. The abstract says: "We find a linear relationship between synapse size and strength, providing the missing link in assigning physiological weights to synapses reconstructed from electron microscopy."

The evidence is ten synaptically connected pairs of layer 2/3 pyramidal neurons in slices of mouse somatosensory cortex, recorded and then reconstructed in the electron microscope (16 synapses in the ten connections). Figure 3c plots, for each connection, the mean amplitude of the excitatory postsynaptic potential (EPSP, mV) against the summed area of its postsynaptic densities (cPSD, µm²).

The paper reports a correlation and a slope. It does not report how far off a prediction of strength from size would be for a connection that was not used to draw the line. That is the number someone needs who wants to read weights off an electron-microscope reconstruction. Our question: **what prediction error and what intervals do these ten points support?**

We do not dispute the measurements, and a small n is a property of a very hard experiment, not a criticism of the authors.

## 1. Data

Only the Source Data that the journal serves with the article, without subscription or account. Nothing from other papers is pooled in.

| File | Journal label | SHA-256 |
|---|---|---|
| `41586_2020_3134_MOESM4_ESM.xlsx` | Source Data Fig. 3 | `c0e7c1d76df8f6a1542bd4642830fe6ffd61fa679499c420d184cfe183e3681c` |
| `41586_2020_3134_MOESM9_ESM.xlsx` | Source Data Extended Data Fig. 6 | `2240de167a39d15301bce687f6e8e7a3edaa131378d15547c2a39c0e7a58f6ff` |

URL pattern: `https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-020-03134-2/MediaObjects/<file>`. Downloaded 2026-12-08. The script downloads the files and refuses to run if a hash differs. We do not republish the files.

- **Primary data set (P):** sheet "Fig. 3c", columns L–N: ten connections, cPSD area and mean EPSP amplitude.
- **Secondary data set (S):** file MOESM9, sheet "eFig. 6a": the same ten connections, cPSD area and the summed synaptic current the authors estimated with their compartmental model (nA). It removes dendritic attenuation, but depends on the model.
- **Reproduction only (R):** sheet "Fig. 3f": 16 synapses, PSD area and estimated synaptic current. No new rows are computed on it, because in the six connections with two synapses the current was divided between the two synapses in proportion to their PSD areas (journal, Extended Data Fig. 7b), so the 16 points are not 16 independent measurements of a size–strength relation.

## 2. What we had seen before this protocol

During the feasibility probe (same day) we: downloaded the nine Source Data files and took their hashes; read the legends of Fig. 3 and of the Extended Data figures on the open pages of nature.com (the main text is behind the paywall) and the numbers printed in the image of Fig. 3; printed the contents of the sheets named above; and computed, to see whether the authors' numbers can be reproduced at all:

- P: least-squares slope 7.967, its standard error 2.439, Pearson r 0.756, Spearman r 0.733, residual standard deviation 0.483 mV, intercept 0.149 mV;
- R: slope 1.086, standard error 0.192, Spearman r 0.785;
- S: slope 1.037, standard error 0.273, Spearman r 0.673;
- that the mean of each EPSP column of sheet "Fig. 3c" equals the tabulated mean EPSP.

Not computed before this commit: any bootstrap, any leave-one-out prediction, any prediction interval, any P value, any baseline. The residual standard deviation was seen, and it enters the prediction interval; we say so rather than pretend the interval is blind. The analysis choices below follow the task text written before the probe (Q-078 in our task queue, item 2), plus additions that we mark as ours.

## 3. Reproduction of the authors' numbers

Target values, from the journal's Fig. 3 (legend and image) and Extended Data Fig. 6 legend:

| Item | Journal |
|---|---|
| Fig. 3c: n | 10 |
| Fig. 3c: slope of the linear fit | 7.97 ± 2.44 |
| Fig. 3c: Spearman r, two-tailed P | 0.73, 0.02 |
| Fig. 3f: n; slope; Spearman r, P | 16; 1.09 ± 0.19; 0.79, 0.0005 |
| Extended Data Fig. 6a: slope | 1.04 ± 0.27 |

Rule: a slope, its standard error or a correlation is reproduced if our value is within 5% (relative) of the journal value. A P value is reproduced if our value, rounded to the number of digits the journal prints, equals the printed value; we compute the P of a Spearman correlation two ways (t approximation with n − 2 degrees of freedom; exact permutation distribution for n = 10) and report both; either one matching counts, and we say which. The correlation and P of Extended Data Fig. 6a are printed only in an image we have not read; we report ours without a target.

If the Fig. 3c slope or correlation is not reproduced, the kill criterion (c) of the task applies: we publish the discrepancy in one line and compute no new rows.

## 4. New rows

Computed on P (primary) and repeated on S (secondary). x = cPSD area, y = strength, n = 10. Seed for all resampling: 20261208.

**4.1 Interval of the correlation.** Bootstrap over connections: 10,000 resamples of ten connections with replacement; for each, Spearman and Pearson r; 95% percentile interval (2.5th and 97.5th percentiles). A resample in which all x or all y are equal has no correlation; such resamples are counted, reported and left out. Also reported: the share of resamples with r ≤ 0, and, as an analytic cross-check for Pearson r, the Fisher z interval.

**4.2 Leave-one-out prediction error.** For each connection: fit the least-squares line y = a + b·x to the other nine, predict the left-out one. Error is reported as |predicted − measured| / measured (fraction of the measured amplitude; the task's definition) — median and largest over the ten — and in the units of y (median absolute error, root mean square error). Because a relative error is dominated by the weakest connection, we also report the ratio predicted / measured for each connection.

*Ours, added here:* the same leave-one-out errors for two reference predictors, so that the size-based error can be read against something:
- **no-size baseline:** predict the mean strength of the other nine connections (ignores size);
- **proportional rule:** y = k·x through the origin, k fitted on the other nine by least squares — the form in which "weight proportional to size" is usually applied to a reconstruction.

And the leave-one-out R² = 1 − Σ(error of the line)² / Σ(error of the no-size baseline)²: the share of out-of-sample squared error that size removes.

**4.3 Prediction interval.** Ordinary least squares on all ten; 95% prediction interval for the strength of one new connection of the same kind with cPSD area equal to the sample mean: ŷ ± t(0.975; 8) · s · √(1 + 1/n), where s is the residual standard deviation. Reported in the units of y and as a fraction of ŷ. Also reported at the smallest and largest observed x (with the usual leverage term); never outside the observed range. The interval assumes independent, normally distributed errors of equal variance around a straight line; with ten points this cannot be checked, and we say so on the page.

**4.4 Sensitivity (ours).** The Spearman and Pearson r of P recomputed ten times, each time leaving one connection out: smallest and largest value and which connection drives each. No verdict hangs on it.

## 5. What counts as the result

There is no pass/fail verdict on the paper. The result is the table of section 4 next to the authors' numbers. Wording rules fixed now:

- we report the numbers whatever they are, including if the size-based prediction is no better than the no-size baseline, or much better;
- we describe the interval of the correlation by its ends, and do not call the relation "confirmed" or "refuted";
- the phrase for the reality map states n, the correlation with its interval and the median leave-one-out error, and says they come from one synapse type in slices.

## 6. What this does not show (fixed now, goes on the page)

One synapse type (between layer 2/3 pyramidal neurons, mouse somatosensory cortex), in slices, responses averaged over at least 100 trials. Nothing about inhibitory synapses, other cell types, the fly, or the living animal. Ten connections that passed the authors' quality control out of the pairs they recorded: we cannot say how the selection affects the numbers. Measurement error of the PSD areas and of the mean EPSPs is not modelled. The prediction error within this sample is not the error of applying the line to another data set, where the method of measuring size differs.

## 7. Code and check

One script, standard library only (no numpy or scipy; the .xlsx files are read as zip + XML), with unit tests (known-answer tests for the regression, the rank correlation, the t quantile and the exact permutation P), run by one command. An independent check by a second AI model from a different developer re-runs the code, re-derives the main numbers and checks the quotations before anything is published.

## 8. Kill criteria (from the task)

(a) Source Data not downloadable without subscription — did not fire (section 1). (b) A published estimate of the prediction error on these data — three searches on 2026-12-08 (Keenable) found none; repeated before publication. (c) Authors' numbers not reproduced — see section 3. (d) Ceiling: one working day, $0.

## Changes after the first commit

- **2026-12-08, after the analysis, at the request of the independent check.** (1) Section 3 names the exact permutation P for n = 10. After registration we also computed it for Fig. 3f (n = 16): it rounds to the journal's 0.0005, while the t approximation named in section 3 rounds to 0.0003. (2) The stopping rule of section 3 names the Fig. 3c slope and correlation; the script's gate (`primary_ok`) also requires n and the standard error of the slope to be reproduced. All four were reproduced, so the difference had no effect. (3) Two reference texts were added to the saved sources after the analysis: the journal's Reporting Summary (59 recorded pairs, ten in the final data set) and two citing papers. (4) The Source Data label the summed PSD area in µm³ (sheet "Fig. 3c", cell M2; sheet "eFig. 6a", cell B1); we treat it as µm², as printed on the axis of Fig. 3c. (5) The commit order shows when files entered git, not when calculations were made; section 2 is our account of the latter. (6) The novelty search was repeated with a fourth query before publication; nothing found.

*Note added 24 December 2026.* On 11 December 2026 we changed the labels of some list items (their order and text are the same), and on 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

# Protocol: the Flavell Fig. 5A pipeline on the pre-stimulus segments of the 113 wild-type Leifer atlas recordings, resampling animals (*C. elegans*)

*Task Q-084d (in our task queue; the last task of the Q-084 line). Written 2026-12-09, before any number of these segments was computed: no segment length (except the one disclosed below), no label count and no correlation. The git commit that adds this file is the timestamp. Changes after it are listed at the end with a date and a reason.*

## 0. Why

Q-084c ran the Q-084b pipeline on the two spontaneous recordings of Randi et al. 2023 and could not separate data from method: with two recordings the intervals had to resample classes and were too wide. The 113 wild-type recordings of the signal propagation atlas (same lab, same microscope, immobilised animals) would allow resampling animals, if each has enough activity recorded before its first optogenetic stimulation. Question as in Q-084c: with the Flavell pipeline unchanged, does the connected/unconnected difference in |r̄| survive within distance strata in Leifer-lab recordings (verdicts and V2 rule of Q-084c)?

**Disclosed before writing:** while checking that the files can be read, we opened one recording (`pumpprobe_20210824_104000`): volume interval Dt = 0.5 s, first stimulation at volume 39 (`i0s[0] + shift_vols[0]`), 114 neurons of which 60 carry a label. No other recording was opened and no trace was read.

## 1. Inputs

- The authors' archive `exported_data_full.tar.gz` (OSF doi:10.17605/OSF.IO/E2SYT, https://osf.io/download/34m5v/, 1,143,920,663 bytes, SHA-256 `f59e8f1f…9165`; the copy downloaded for Q-075, hash checked again before use; no licence stated, nothing redistributed). The 113 wild-type recordings: `../q-075-worm-spontaneous-vs-distance/authors_code/wild_type_recordings.txt`.
- The authors' libraries at the commits listed in `../q-075-worm-spontaneous-vs-distance/authors_code/README.md` (with the same workarounds), used only to read: labels and label confidences (`Brains.get_labels(0, return_confidences=True)`), the stimulation times (`Fconn.i0s + Fconn.shift_vols`, `Fconn.Dt`), and the traces with the authors' standard processing (`Signal.from_file(folder, "green", remove_spikes=True, smooth=True, smooth_mode="sg_causal", smooth_n=13, smooth_poly=1, photobl_appl=True, matchless_nan_th_from_file=True)`, the `signal_kwargs` of their `Funatlas` q-value code).
- Everything else as in Q-084c (Witvliet 7+8, reference table, Skuhersky atlas, class lists of change 1; Q-084b code imported).

## 2. Segments (the cut is fixed here)

- **Pre-stimulus segment** of a recording: volumes 0 … s₁ − 1, where s₁ = the first stimulation volume, i0s[0] + shift_vols[0]. Nothing after s₁ is used, also not between stimulations.
- **Minimum length: 240 volumes (120 s at Dt = 0.5 s; in seconds if Dt differs).** A recording with a shorter segment is excluded. Reason: 120 s is twice the 60 s window over which the authors fit responses, and well below the 385–800 s of the Flavell recordings and the 600 s of the two Leifer spontaneous recordings; shorter segments give correlations dominated by smoothing and photobleaching transients.
- Traces with any missing value in the segment are dropped for that recording (Pearson needs complete pairs).
- **Minimum number: 20 qualifying recordings** (half of the 40 Flavell recordings), and, in group any, at least 100 connected rows.

## 3. Pipeline

Q-084c section 2, with these Leifer-atlas specifics: a label is used if its confidence is ≥ the authors' own threshold for using a label in the atlas (we take confidence ≥ 0.5 — the threshold below which `Funatlas` reports a label as unreliable is not stated in the code we read; if the code shows another default, we use that and say so), it is not empty, and it maps (Q-084c rule L1) to a neuron of the reference table; a name labelled more than once in a recording is dropped there. 94 fitted classes, L/R split of change 1. Correlations over the pre-stimulus segment. |r̄| = |mean over recordings of the per-recording class-pair mean|. Rows, groups, distance, 20 strata and quantities as Q-084b section 4.

## 4. Uncertainty and verdict

95% percentile intervals from 2,000 bootstrap resamples of the qualifying recordings (`default_rng(20261208)`), as in Q-084b. V1 (rules 1a/1b/2/3 of Q-084b, group any; chem and elec descriptive). V2 of Q-084c, with F = Q-084b primary (40 Flavell recordings, animal bootstrap, all 94 classes) and, as the like-for-like comparator, F restricted to the classes that occur in the Leifer rows (animal bootstrap on the Flavell side; the two bootstraps are independent and differences are formed from independent draws).

## 5. Kill criteria

(a) Fewer than 20 recordings reach 120 s before the first stimulation, or fewer than 100 connected rows → **stop**: report the distribution of pre-stimulus lengths and compute no correlation. (b) The archive or the libraries cannot be read without new spending → stop. (c) Cap half a working day, $0, `nice`; nothing in the Q-030b window (2026-12-11 20:00 – 12-14 20:00 UTC).

## 6. What this cannot show

As Q-084c: atlas positions, optical mixing, correlation not causation; in addition, pre-stimulus segments are the first minutes after mounting and laser onset, which may differ from later activity.

## Changes after the commit

- 2026-12-09, after the segment count (`segments.py`, `results/segments.csv`; archive SHA-256 checked, equal to section 1). **Stopped by kill criterion (a).** Dt = 0.5 s in all 113 recordings; the first stimulation comes 19.0 to 107.0 s after the start (median 21.5 s; 90th percentile 40 s); 32 recordings have at least 30 s, 5 at least 60 s, **none reaches 120 s**. No label was counted, no trace read, no correlation computed. The label-confidence threshold of section 3 was therefore never needed. The rule is not relaxed after seeing the lengths: correlations over 20–40 s of smoothed, photobleaching-corrected traces would not be comparable with the 385–800 s of the Flavell recordings, and the coordinator closed the Q-084 line with this task.

*Note added 24 December 2026.* On 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

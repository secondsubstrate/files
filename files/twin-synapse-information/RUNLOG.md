# Q-086 run log

All runs on 2026-12-09 on the project laptop (macOS, Python 3 standard library), `nice -n 10`, about 25 s each after the downloads. Inputs: the Q-085 copies of the Bartol files and the Dorkenwald CSV (SHA-256 checked by the Q-085 code), the S1 Data xlsx of Dvorkin and Ziv downloaded by `analysis.py` (SHA-256 `24dae1e8…92929`).

Protocol committed first: `0ce5820` (2026-12-09 ~06:20 UTC).

## Run 1 (one generator for all rows, rows as in the protocol)

```
gates: G1 True, G2 True, G3 True
R1   n= 10 r=0.806 [0.371, 0.988]  I_G=0.756 [0.107, 2.676] p=0.0040
R1a  n= 13 r=0.429 [-0.161, 0.979] I_G=0.146 [0.000, 2.286] p=0.0795
R2   n=128 r=-0.059 [-0.224, 0.080] I_G=0.003 [0.000, 0.005] p=0.7266
R3   n=160 r=0.418 [0.280, 0.537]  I_G=0.138 [0.059, 0.246] p=0.0005  KSG 0.141 (p 0.034)
R3a  n=160 r=0.353 [0.200, 0.490]  I_G=0.096 [0.030, 0.198] p=0.0005
R3b  n=270 r=0.356 [0.226, 0.485]  I_G=0.098 [0.038, 0.193] p=0.0005
R4   n=124 r=0.264 [0.059, 0.415]  I_G=0.052 [0.002, 0.136] p=0.0005  KSG 0.073 (p 0.198)
R4a  n=124 r=0.408 [0.243, 0.544]  I_G=0.131 [0.044, 0.253] p=0.0005
R4b  n= 72 r=0.211 [-0.029, 0.457] I_G=0.033 [0.000, 0.169] p=0.0185
words: W1 R1/R3/R4 distinguishable from zero; W2 R3/R4 agrees; W3 below the capacity count; W4 all intervals overlap
```

## Run 2 (post-hoc R1b added, amendment A1; still one generator)

R1b: n = 9, r = 0.966 [0.769, 0.992], I_G = 1.948 [0.644, 2.962], p = 0.0010. Later rows moved in the third decimal (R3 KSG p 0.050, R4 KSG p 0.236). Words unchanged.

## Run 3 (one generator per row, amendment A2) — the numbers in `results/`

```
R1   n= 10 r=0.806 [0.354, 0.988]  I_G=0.756 [0.096, 2.703] p=0.0030
R1b  n=  9 r=0.966 [0.753, 0.992]  I_G=1.948 [0.605, 2.957] p=0.0005   [A1, post hoc]
R1a  n= 13 r=0.429 [-0.174, 0.979] I_G=0.146 [0.000, 2.306] p=0.0710
R2   n=128 r=-0.059 [-0.228, 0.078] I_G=0.003 [0.000, 0.004] p=0.7411
R3   n=160 r=0.418 [0.281, 0.537]  I_G=0.138 [0.059, 0.245] p=0.0005  KSG 0.131 (p 0.062)
R3a  n=160 r=0.353 [0.203, 0.493]  I_G=0.096 [0.030, 0.201] p=0.0005
R3b  n=270 r=0.356 [0.225, 0.483]  I_G=0.098 [0.037, 0.192] p=0.0005
R4   n=124 r=0.264 [0.052, 0.416]  I_G=0.052 [0.002, 0.137] p=0.0015  KSG 0.063 (p 0.206)
R4a  n=124 r=0.408 [0.244, 0.543]  I_G=0.131 [0.044, 0.252] p=0.0005
R4b  n= 72 r=0.211 [-0.036, 0.450] I_G=0.033 [0.000, 0.163] p=0.0200
words: unchanged
```

Gate details (identical in all runs): G1 median CV 0.08294. G2: 160 dual connections; r of volumes 0.289 (mirrored) / 0.293 (id order); of log volumes **0.4176** (mirrored, within 0.002 of 0.418) / 0.433 (id order). G3: 124 pairs, 85 groups (72 / 10 / 2 / 1); r of PSD sizes in sheet order **0.2295**; mirrored 0.217; log 0.295 / 0.264.

KSG note: the orientation SD of the KSG estimate is ≈ 0.06 bit and its permutation p for R3 sits around 0.05 across seeds; the KSG p is not part of any wording rule (W2 compares the KSG value with the E1 interval).

## Q-086b, addendum B — run 1 (2026-12-09, ~11:20 UTC), the numbers in `results/addendum_b.*`

Addendum B committed and pushed first: `85dc378` (on main after rebase; originally `9943b83`). Command: `nice -n 15 python3 addendum_b.py` (tests first: `python3 -m unittest test_q086b`, 7 tests OK). 3 min 10 s, one core, mostly the KSG of R4d (1,751 pairs; 50 orientations, 100 permutations as fixed in B2). Inputs: the same Dorkenwald CSV and S1 Data xlsx (copied from the Q-085/Q-086 worktree, SHA-256 checked by the code). No earlier row recomputed; `results/summary.json` is read for R3/R4.

```
{
 "B1_mixture": {
  "n_synapses": 1961,
  "w_L": 0.23347094858465872,
  "S_mean": -3.2635130568435917,
  "S_sd": 0.5584680219508137,
  "L_mean": -1.7639419968659582,
  "L_sd": 0.49538907298089874,
  "S_mean_log10": -1.4173257122063851,
  "L_mean_log10": -0.7660702756362887,
  "S_sd_log10": 0.24253958025266248,
  "L_sd_log10": 0.21514474079077162,
  "loglik_1": -2431.137934726322,
  "loglik_2": -2336.3441362822923,
  "BIC_1": 4877.438289105036,
  "BIC_2": 4710.594321695567,
  "two_states_found": true,
  "threshold_ln": -2.2684154682432593,
  "threshold_um3": 0.10347601127688649
 },
 "B1b_latent_I_bits": 0.31255894380122634,
 "B2_pool": {
  "synapses": 187,
  "axons": 73,
  "dendrites": 27
 },
 "words_WB2": {
  "R4c": "sharing only the axon gives no information distinguishable from zero",
  "R4d": "sharing only the dendrite gives no information distinguishable from zero"
 }
}
B1: counts {'SS': 85, 'LL': 27, 'SL': 48} phi 0.309 I_state 0.0670 corr 0.0624 [0.011, 0.144] p 0.0005; I_total 0.1382; share 0.452 [0.112, 0.953]
    analog n=112 (SS 85, LL 27) r 0.0412 [-0.166, 0.233] I_G 0.0012 [0.000, 0.040] p 0.3383 KSG -0.0297 p 0.6128
    share vs KSG(R3) 0.477; WB1: the data do not tell the two apart
B1a: counts {'SS': 74, 'LL': 43, 'SL': 43} phi 0.442 I_state 0.1433 corr 0.1390 [0.058, 0.246] p 0.0005; I_total 0.1382; share 1.005 [0.562, 1.755]
    analog n=117 (SS 74, LL 43) r 0.0661 [-0.128, 0.246] I_G 0.0032 [0.000, 0.045] p 0.1609
R4c   n=   64 cl= 11 r=-0.083 [-0.324, 0.083] I_G=0.005 [0.000, 0.005] p=0.7306 KSG -0.047 (p 0.651)  PSD size, control: same axon, different dendrite
R4cv  n=   64 cl= 11 r=0.101 [-0.327, 0.350] I_G=0.007 [0.000, 0.094] p=0.2109  spine volume, control: same axon, different dendrite
R4d   n= 1751 cl= 15 r=-0.011 [-0.043, 0.016] I_G=0.000 [0.000, 0.000] p=0.4623 KSG -0.105 (p 1.000)  PSD size, control: different axon, same dendrite
R4dv  n= 1751 cl= 15 r=0.058 [-0.036, 0.209] I_G=0.002 [0.000, 0.032] p=0.0050  spine volume, control: different axon, same dendrite
B3 psd: twins CV 0.2839 [0.209, 0.320] -> 3.169 bits [3.031, 3.535] (own range: 3.43 / 2.81); random CV 0.3333 -> 2.986; controls R4c 0.447, R4d 0.344; WB3: the twins are closer than random pairs
B3 spine_volume: twins CV 0.2283 [0.180, 0.302] -> 3.426 bits [3.098, 3.713] (own range: 3.21 / 2.94); random CV 0.3144 -> 3.052; controls R4c 0.356, R4d 0.286; WB3: the twins are closer than random pairs
```

Notes on this run:
- **WB1 (primary B1): «the data do not tell the two apart».** The analog part is not distinguishable from zero (r 0.04, interval −0.17 to 0.23), but the hard-assigned state carries only 45% (11–95%) of I_G(R3), below the 80% of the rule. With the authors' Table 3 parameters (B1a, no wording rule) the state carries 0.139 bits, 100% (56–176%) of I_G; analog again zero. The difference between B1 and B1a is the threshold: our fit on all 1,961 synapses puts 23% of them in L and the threshold at 0.103 µm³; the authors' dual-connection fit has 42% L. 48 of 160 pairs are mixed (S/L) under B1 and are not in the analog test.
- B1b: the latent states of the authors' model share 0.313 bits — more than the 0.14 bits the two observed sizes share; arithmetic on published numbers only.
- R4dv: permutation p 0.005, but the cluster-bootstrap interval of r (15 dendrites) reaches below zero, so by W1 «not distinguishable».
- R4d KSG: −0.105 corrected, p 1.000. The 1,751 pairs reuse each of the synapses many times (duplicate points up to the 1e-9 jitter), which the nearest-neighbour estimator does not handle; the value carries no information and is shown only because the protocol fixed it.
- B3: by Bartol's formula (R = 60) the Kasthuri twins give 3.17 bits (PSD; 3.03–3.54) and 3.43 (spine volume; 3.10–3.71) against 2.99 and 3.05 for random pairs of the same 187 synapses; WB3 «closer than random pairs» for both.

## Q-086c, addendum C — runs 1 and 2 (2026-12-09)

Protocol addendum C committed and pushed first (38eab6c), code and tests committed before run 1 (`addendum_c.py`, `test_q086c.py`). Run 1: `nice -n 15 python3 addendum_c.py`, 93 s wall. After run 1 the post hoc G4 diagnostic (`g4_diagnostic`, reading the authors' `count_area.rda` with `rda_read.py`) and a test for it were added; run 2 printed every line of run 1 identically plus the diagnostic line. Run 2 output (`python3 -m unittest test_q086c`: 10 tests OK):

```
G4 {'edges': 80, 'slope': 15622.929157664816, 'intercept': -7392.569893036427, 'R2': 0.8799084715271968, 'slope_unit_power_of_10': None, 'pass': False}
G4 diagnostic (post hoc) {'count_area_edges': 80, 'count_area_contacts': 540.0, 'w=1/n': {'slope_um2': 0.015622929157664816, 'intercept_um2': -0.007392569893036424, 'R2': 0.8799084715271968, 'through_origin_slope_um2': 0.014527733617955717, 'through_origin_R2_uncentred': 0.903223521677718}, 'w=1/n^2': {'slope_um2': 0.013553653018305627, 'intercept_um2': -0.002085961238921609, 'R2': 0.6747526845772054, 'through_origin_slope_um2': 0.01274024654711586, 'through_origin_R2_uncentred': 0.8075529833206496}, 'unweighted': {'slope_um2': 0.017884841573847184, 'intercept_um2': -0.022660478702267395, 'R2': 0.9632207375540425, 'through_origin_slope_um2': 0.01697882509974498, 'through_origin_R2_uncentred': 0.9628005929509456}}
R6           n=  3893 cl=  63 r=0.099 [0.005, 0.236] I_G=0.007 [0.000, 0.041] p=0.0005  twins: same pre, same post (all within-connection pairs)
R6a          n=  3893 cl=  63 r=0.040 [-0.010, 0.092] I_G=0.001 [0.000, 0.006] p=0.0005  twins, log area centred on circuit mean
R6-LN-Basin  n=   123 cl=  18 r=0.254 [0.050, 0.471] I_G=0.048 [0.002, 0.181] p=0.0020  twins, circuit LN-Basin alone
R6-ORN-PN    n=  2953 cl=   8 r=0.034 [-0.072, 0.082] I_G=0.001 [0.000, 0.005] p=0.0005  twins, circuit ORN-PN alone
R6-broad-PN  n=   166 cl=   7 r=0.189 [-0.099, 0.612] I_G=0.026 [0.000, 0.338] p=0.0030  twins, circuit broad-PN alone
R6-cho-Basin n=   651 cl=  30 r=0.015 [-0.048, 0.093] I_G=0.000 [0.000, 0.006] p=0.3373  twins, circuit cho-Basin alone
R6s          n=    61 cl=  52 r=0.006 [-0.215, 0.246] I_G=0.000 [0.000, 0.045] p=0.4053  control: same release site (connector), different postsynaptic neuron
R6p          n=  1907 cl=  28 r=0.086 [0.024, 0.169] I_G=0.005 [0.000, 0.021] p=0.0005  control: same presynaptic neuron, different postsynaptic neuron, different site
R6q          n=  4040 cl=  20 r=0.079 [-0.017, 0.136] I_G=0.005 [0.000, 0.014] p=0.0005  control: different presynaptic neuron, same postsynaptic neuron
R6u          n=  6408 cl=  63 r=0.040 [-0.003, 0.092] I_G=0.001 [0.000, 0.006] p=0.0005  twins, profiles not merged, same-connector pairs excluded
R6k {'n_pairs': 63, 'r': 0.4063895641984334, 'I_G': 0.13020768468765143, 'KSG_corrected': 0.09041540936907955, 'KSG_p_perm': 0.19760479041916168, 'not_computed': None}
G5a {'median_ratio_l3_l1': 0.8057202938985756, 'pass': True}
G5b l1 {'n_pairs': 25, 'r': 0.19009301071606444, 'p': 0.3627472782804476, 'paper_reading': False, 'notebook_reading': True, 'pass': True, 'rows_without_piece': 0}
R7           n=  1771 cl=  41 r=0.065 [-0.027, 0.199] I_G=0.003 [0.000, 0.029] p=0.0040  twins: same pre, same post (all within-connection pairs)
R7s          n=   148 cl=  89 r=0.069 [-0.065, 0.212] I_G=0.003 [0.000, 0.033] p=0.2079  control: same release site (connector), different postsynaptic neuron
R7p          n=  6570 cl=   6 r=0.015 [-0.023, 0.036] I_G=0.000 [0.000, 0.001] p=0.0595  control: same presynaptic neuron, different postsynaptic neuron, different site
R7q          n=  4109 cl=  12 r=-0.018 [-0.071, -0.004] I_G=0.000 [0.000, 0.000] p=0.7571  control: different presynaptic neuron, same postsynaptic neuron
R7br         n=    41 cl=  28 r=0.324 [-0.105, 0.611] I_G=0.080 [0.000, 0.337] p=0.0165  twins on the same branch piece (authors' split), all pairs
R7u          n=  1799 cl=  41 r=0.065 [-0.027, 0.200] I_G=0.003 [0.000, 0.029] p=0.0020  twins, profiles not merged, same-connector pairs excluded
R7bd         n=    25 cl=  25 r=0.189 [-0.244, 0.571] I_G=0.026 [0.000, 0.285] p=0.1919  authors' set: branch pieces with exactly two contacts
R7k {'n_pairs': 41, 'r': None, 'I_G': None, 'KSG_corrected': None, 'KSG_p_perm': None, 'not_computed': 'fewer than 50 pairs'}
G5b l3 {'n_pairs': 125, 'r': 0.18492324502982183, 'p': 0.038963172765295095, 'paper_reading': False, 'notebook_reading': True, 'pass': True, 'rows_without_piece': 0}
R8           n= 34033 cl=  54 r=0.010 [-0.002, 0.020] I_G=0.000 [0.000, 0.000] p=0.0448  twins: same pre, same post (all within-connection pairs)
R8s          n=   741 cl= 426 r=0.095 [0.027, 0.162] I_G=0.007 [0.001, 0.019] p=0.0075  control: same release site (connector), different postsynaptic neuron
R8p          n=172879 cl=   6 r=-0.002 [-0.007, 0.001] I_G=0.000 [0.000, 0.000] p=0.4826  control: same presynaptic neuron, different postsynaptic neuron, different site
R8q          n= 82330 cl=  12 r=-0.001 [-0.008, 0.005] I_G=0.000 [0.000, 0.000] p=0.5124  control: different presynaptic neuron, same postsynaptic neuron
R8br         n=   233 cl= 150 r=0.183 [0.047, 0.317] I_G=0.025 [0.002, 0.077] p=0.0050  twins on the same branch piece (authors' split), all pairs
R8u          n= 34567 cl=  54 r=0.009 [-0.003, 0.019] I_G=0.000 [0.000, 0.000] p=0.0299  twins, profiles not merged, same-connector pairs excluded
R8bd         n=   125 cl= 125 r=0.183 [0.025, 0.326] I_G=0.025 [0.000, 0.081] p=0.0165  authors' set: branch pieces with exactly two contacts
R8k {'n_pairs': 54, 'r': 0.0813181856570912, 'I_G': 0.0047858578390325476, 'KSG_corrected': -0.021366079771660076, 'KSG_p_perm': 0.5489021956087824, 'not_computed': None}
words: {
 "W1_R6": "distinguishable from zero",
 "WC1_R6": "in the fly larva twins share almost nothing",
 "WC2_R6": "one release site does not make the sizes of its contacts on different neurons more alike than random pairs",
 "W1_R6s": "not distinguished from zero",
 "W1_R6p": "distinguishable from zero",
 "W1_R6q": "not distinguished from zero",
 "W1_R7": "not distinguished from zero",
 "WC1_R7": "in the fly larva twins share almost nothing",
 "WC2_R7": "one release site does not make the sizes of its contacts on different neurons more alike than random pairs",
 "W1_R7s": "not distinguished from zero",
 "W1_R7p": "not distinguished from zero",
 "W1_R7q": "not distinguished from zero",
 "W1_R8": "not distinguished from zero",
 "WC1_R8": "in the fly larva twins share almost nothing",
 "WC2_R8": "contacts of one release site on different neurons are alike in size (0.007 bits); more alike than contacts of the same presynaptic neuron at different sites - the size reads the release site",
 "W1_R8s": "distinguishable from zero",
 "W1_R8p": "not distinguished from zero",
 "W1_R8q": "not distinguished from zero"
}
nice -n 15 python3 addendum_c.py  45.24s user 0.22s system 93% cpu 48.619 total
```

Skeleton files (CATMAID compact-detail, fetched 2026-12-09) and their SHA-256 are listed in `results/addendum_c.json` (`skeleton_sha256`); every PSD row was assigned to a branch piece (`rows_without_piece` 0 in both stages).

Notes on this run:
- **G4 (Barnes) fails**: R² 0.880 and slope 0.0156 µm² per contact (paper 0.905 and 0.014). The authors' own edge table in the same S1 File (`count_area.rda`, 80 edges, 540 contacts) gives exactly our numbers, so the reading of the file is not the cause; no other reading tried (weights 1/n², unweighted, through the origin) gives 0.014 with R² 0.905 (closest: through the origin, 0.0145 and uncentred R² 0.903). By rule C-d and kill (b) the D4 rows (R6…) stay in `results/` with `gate_passed: false` and are not used on the page. For the record only: R6 0.007 bits (0.000–0.041); one pair per connection (R6k) 0.13 bits (0.02–0.31), centring on circuit means (R6a) reduces the all-pairs estimate to 0.001 bits; the one-pair analysis also changes which contacts and connections receive weight.
- **G5a passes** (median ratio 0.8057202938985756 against 0.8057202938985757). **G5b passes on the notebook reading in both stages**: 25 pairs, r 0.190093, p 0.362747 (L1) and 125 pairs, r 0.184923, p 0.038963 (L3) — the saved notebook output to 15 digits. The paper's text (37 or 42 and 172 pairs; r 0.15 for L1) is not reproduced: the paper and its published code disagree; recorded, not resolved.
- Words: WC1 «in the fly larva twins share almost nothing» for R7 and R8 (upper ends 0.029 and 0.0003 < 0.0593). W1: neither primary row distinguishable (R8 p_perm 0.045 with 200 permutations, but its bootstrap interval of r reaches −0.002). WC2: L1 «one release site does not make…»; L3 «contacts of one release site on different neurons are alike in size (0.007 bits); more alike than contacts of the same presynaptic neuron at different sites».
- Variants with no wording rule: same-branch twins L3 0.025 bits (0.002–0.077, all 233 pairs) and 0.025 (0.0005–0.081, the authors' 125 pairs); L1 0.080 (0.000–0.337, 41 pairs) and 0.026 (0.000–0.285, 25). One pair per connection L3 (R8k): r 0.08 (−0.18–0.31), 0.005 bits (0.000–0.073), KSG −0.02 (p 0.55); L1 has 41 connections, below the 50-pair minimum for KSG. Unmerged profiles (R7u, R8u) change nothing.

## Q-086c — independent check (2026-12-09)

One pass, PASS_AFTER_FIXES (records kept in our working repository). All checked numbers match. Fixes applied (wording, rounding, registry authors, reader description); one factual finding confirmed by us and recorded as amendment C2: in 131 (L1) and 596 (L3) rows `node2_id` lies on another skeleton than the row's postsynaptic neuron, so 2/25 and 9/125 of the notebook's branch pairs join pieces of different neurons. No number changed; no re-run. Details: `docs/drafts/fact-check-log.md`.

# C09 — result: reproduced

**Run:** 2026-12-06, 22:05–22:09 (+03:00), Apple M1 Max, macOS, Python 3.12.13, MLX 0.32.5 (GPU), numpy 2.5.5 (`pip-freeze.txt`). Authors' code: github.com/gyujeongion/flyconnectome-nulls, commit 2f5683daa7a9 (tarball of `main`). Wall clock including setup ≈ 1 h, almost all of it downloads.

**Commands (from the repository root):**

```sh
for s in 0 1 2 3 4 5 6 7 8 9; do
  venv/bin/python evo_paper.py --homeo global --seed $s --gens 1 --probe_every 0 --probe_reps 8 \
    --ptox0 0.0 --probe_ptox 0.0 --pred_fixed 0.0 --gain_bad 0.25 --tox_curriculum 0 --migrate_every 0 \
    --run eco_P0.0_T0.0_s$s
done
venv/bin/python check_shortcuts.py
```

These are the arguments of `run_eco.sh` for the P0.0/T0.0 ecology, except `--gens 1` (only generation 0 is needed; the engine writes `elite_g000000.npz` at generation 0) and `--probe_every 0` (skips the common-garden probe, which does not touch the stored genomes).

**Patches:** none to the code. One input was missing: `evo_paper.py` reads `data/annotations.tsv`, which the repository does not ship (its README says the engines run with the included `data/brain.npz` alone). We used FlyWire's public `Supplemental_file1_neuron_annotations.tsv` from github.com/flyconnectome/flywire_annotations at commit a83b2776d60d (SHA-256 in `brain_npz.sha256`); the authors do not say which version they used. It only defines the blocks of the boundary-preserving nulls (N3 and later), not N1/N2.

**Numbers** (`shortcut_check_ours.txt` vs the repository's `shortcut_check_authors.txt`; share of olfactory receptor output weight that lands directly on descending-neuron groups, median over 10 seeds; 6-decimal values from `check_shortcuts_6dp.py`, which only changes the print format, saved as `shortcut_check_ours_6dp.txt`; per-seed values in `per_seed_smell_direct.csv`):

| Network | Paper (abstract) | Repository file | Our run |
|---|---|---|---|
| connectome (A) | 0.012 % | 0.0001 | 0.000125 (0.0125 %) |
| column shuffle (N1) | 10.6–10.7 % | 0.1070 | 0.1067 |
| degree-preserving swaps (N2) | 10.6–10.7 % | 0.1064 | 0.1065 |

**Verdict:** reproduced. N1 and N2 are within 0.3 % of the repository's values and inside the abstract's 10.6–10.7 %. For the connectome, our 0.0125 % is 4.2 % above the abstract's 0.012 % (the repository file prints only 0.0001, so a finer comparison with the authors' run is not possible); this is inside the 5 % tolerance. The other columns of the check differ in the third or fourth digit; N3 differs more (vision 0.2253 vs 0.2111, taste 0.0543 vs 0.0655), plausibly because of the annotation version. The README says generation 0 is reproduced exactly; our numbers are close but not identical. One likely reason: the ten stored elites of a seed are not identical, so which genome `check_shortcuts.py` reads (the first elite) depends on the generation-0 fitness ranking, which runs on the GPU. We did not investigate further.

"""The authors' own steps of funatlas_vs_correlations2.py / funatlas_vs_correlations_optimize_correlation.py
(pumpprobe 1dbc5e0) up to the kernel-derived correlations, run on their archive exported_data_full.tar.gz.

Usage: python authors_ck.py <exported_data_full folder> <out.npz> <file with the wild-type recording names> <funatlas.h5>
Saves the 300 neuron ids, q, occ1, occ3, the all-driven kernel-derived correlations after the authors'
post-processing (ck_all) and the per-driver correlation matrices D[j] = corrcoef(km[:, j])."""
import os
import pickle
import sys

import numpy as np
import pumpprobe as pp
import wormbrain as wormb

root, out = sys.argv[1].rstrip("/") + "/", sys.argv[2]

# The archive stores the lab's absolute paths. The authors' adjust_paths.py rewrites every file (about an hour);
# here the same remapping is done in memory, with no change to the analysis code.
_brains_from_file = wormb.Brains.from_file.__func__


def _brains(cls, folder, *a, **k):
    if not os.path.isdir(folder):
        folder = root + [p for p in folder.split("/") if p][-1] + "/"
    return _brains_from_file(cls, folder, *a, **k)


def _fconn(cls, folder, filename=None, verbose=True):
    with open(folder + (filename or cls.filename), "rb") as f:
        inst = pickle.load(f)
    inst.folder = folder
    inst.verbose = verbose
    inst.load_manually_located()
    bubble_stim = inst.get_bubble_stim()
    if bubble_stim is not None:
        inst.stim_neurons[bubble_stim:] = -2
    return inst


wormb.Brains.from_file = classmethod(_brains)
pp.Fconn.from_file = classmethod(_fconn)
with open(root + "funatlas_list.txt", "w") as f:
    for n in open(sys.argv[3]):
        if n.strip():
            f.write(root + n.strip() + "/# wt\n")

# q-values: Funatlas.get_kolmogorov_smirnov_q needs the lab's list of control recordings
# (/projects/LEIFER/Sophie/Lists/No_stim_list.txt), which is not public, and the authors' optimisation script
# itself reads q from a cache file. We take the q matrix the authors distribute in wormneuroatlas (funatlas.h5).
import h5py
with h5py.File(sys.argv[4]) as f:
    h5_ids = [n.decode() for n in f["neuron_ids"][:]]
    q = f["wt"]["q"][:]
    h5_occ1 = f["wt"]["occ1"][:]
funa = pp.Funatlas.from_datasets(root + "funatlas_list.txt", merge_bilateral=False, load_signal=False,
                                 enforce_stim_crosscheck=False, ds_tags=None, ds_exclude_tags="mutant",
                                 verbose=False)
print("loaded", len(funa.ds_list), "datasets", flush=True)
ids = [str(x) for x in funa.neuron_ids]
# same 300 ids in the same order; pumpprobe writes AWCL/AWCR where the package writes AWCOFF/AWCON
assert len(ids) == len(h5_ids) and all(a == b or (a, b) in (("AWCL", "AWCOF"), ("AWCR", "AWCON"))
                                       for a, b in zip(ids, h5_ids)), "id order"
ids = h5_ids
occ1, occ2 = funa.get_occurrence_matrix(req_auto_response=True)
occ3 = funa.get_observation_matrix(req_auto_response=True)
print("occ3 > 0:", int((occ3 > 0).sum()), "| q finite in package:", int(np.isfinite(q).sum()),
      "| both:", int(((occ3 > 0) & np.isfinite(q)).sum()), "| occ1 equal to package occ1:",
      int((occ1 == h5_occ1).sum()), "of", occ1.size, flush=True)
km = funa.get_kernels_map(occ2, occ3, filtered=True, include_flat_kernels=True)
km[q > 0.05] = np.nan
ck = funa.get_correlation_from_kernels_map(km, occ3, set_unknown_to_zero=False)
ck[q > 0.05] = np.nan
nanmask = np.isnan(ck) * np.isnan(ck.T)
ck = 0.5 * (np.nansum([ck, ck.T], axis=0))
ck[nanmask] = np.nan
N = funa.n_neurons
D = np.full((N, N, N), np.nan, dtype=np.float32)
for j in range(N):
    D[j] = np.corrcoef(km[:, j])
np.savez_compressed(out, ids=np.array(ids), q=q, occ1=occ1, occ3=occ3, ck_all=ck, D=D)
print("datasets", len(funa.ds_list), "neurons", N, "occ3>0", int((occ3 > 0).sum()), "q<=0.05", int((q <= 0.05).sum()),
      "ck entries", int((~np.isnan(ck)).sum()))

"""Inputs -> arrays for Q-084b (PROTOCOL.md sections 1 and 3): as Q-084, but labels are the authors' 2023 file and
are matched to traces through the registration in the 2023 processed HDF5 files (their get_list_match_dict). Written from the authors' rules as read in their
notebook "connectome analysis" and their packages NeuroPALData.jl and ConnectomePlot.jl; no code copied.

Units:
- a *class* is a NeuroPAL neuron class with dorsal/ventral kept where the class has D/V members and
  left/right merged (e.g. SMDD, SMDV, AVA, IL1, IL1D, IL1V);
- a *node* is a neuron of the Witvliet et al. (2021) adult connectome (left and right separate).
"""
import bz2
import csv
import json
import re
from pathlib import Path

import numpy as np

T_BASELINE = 1600  # time points used per baseline recording (the whole recording)
T_HEAT = 770       # heat recordings: the part before the heat stimulus
CONF_MIN = 2.5     # NeuroPAL label confidence threshold (theta_confidence_label)
MIN_SYN = 2        # an edge needs more than this many synapses summed over Witvliet datasets 7 and 8


# ---------------------------------------------------------------- names

def load_reference(path):
    """neuron name -> (class, DV, LR); 'missing' is read as 'undefined' (as NeuroPALData.jl does)."""
    ref = {}
    with open(path, newline="") as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            dv = "undefined" if row[2] == "missing" else row[2]
            lr = "undefined" if row[3] == "missing" else row[3]
            ref[row[0]] = (row[1], dv, lr)
    return ref


def dv_classes(ref):
    """Classes that have dorsal/ventral members."""
    return {c for c, dv, _ in ref.values() if dv != "undefined"}


def node_name(name, ref):
    """Normalised node name: class + D/V + L/R where defined; the raw name if the reference does not know it."""
    key = name.upper().split("-")[0].strip()
    if key not in ref:
        return name
    c, dv, lr = ref[key]
    return c + (dv if dv in ("D", "V") else "") + (lr if lr in ("L", "R") else "")


def node_class(node, ref):
    """Class (D/V kept, L/R merged) of a node, or None if the reference does not know the node."""
    key = node.upper()
    if key not in ref:
        return None
    c, dv, lr = ref[key]
    return _lr(c + dv if dv in ("D", "V") else c, lr)


# ---------------------------------------------------------------- recordings

DV_BY_ENCODING = ("SIA", "SMB")
LR_SPLIT = set()  # classes (D/V included) kept left/right separate; set by set_lr_split (protocol change 1)


def set_lr_split(classes):
    LR_SPLIT.clear()
    LR_SPLIT.update(classes)


def _lr(c, lr):
    """Append L/R for a class of LR_SPLIT; None if the side is unknown there."""
    if c is None or c not in LR_SPLIT:
        return c
    return c + lr if lr in ("L", "R") else None  # the authors classify D/V of these two classes from head-curvature tuning


def dv_from_encoding(idx, categorization):
    """D/V of trace `idx` (1-based) from the head-curvature categorization of the recording's time segments:
    'D' if dorsal in some segment and ventral in none, 'V' the reverse, None otherwise (the authors' rule)."""
    n_d = n_v = 0
    for seg in categorization.values():
        th = seg["θh"]
        if idx in th["all"]:
            n_d += idx in th["dorsal"]
            n_v += idx in th["ventral"]
    if n_d and not n_v:
        return "D"
    if n_v and not n_d:
        return "V"
    return None


def label_class(label, dvc, idx=None, categorization=None):
    """Class of one NeuroPAL label, or None if the label is not used (confidence, 'alt', unknown D/V).
    For SIA and SMB the D/V comes from `categorization` (if given) instead of the label."""
    if label["confidence"] < CONF_MIN or "alt" in label["label"]:
        return None
    c = label["neuron_class"]
    lr = label.get("LR")
    if c in DV_BY_ENCODING and categorization is not None:
        dv = dv_from_encoding(idx, categorization)
        return None if dv is None else _lr(c + dv, lr)
    if c in dvc:
        if label["DV"] in ("D", "V"):
            return _lr(c + label["DV"], lr)
        if label["DV"] == "undefined":  # e.g. IL1L in a class that also has IL1DL
            return _lr(c, lr)
        return None  # D/V could not be labelled
    return _lr(c, lr)


def time_range(uid, heat):
    return T_HEAT if uid in heat else T_BASELINE


def load_recording(path):
    d = json.load(bz2.open(path))
    traces = np.asarray(d["gcamp"]["trace_array"], float)
    return traces, d["label"], d["encoding"]["neuron_categorization"]


def class_members(labels, dvc, categorization=None):
    """class -> list of 0-based trace indices."""
    out = {}
    for k, lab in labels.items():
        c = label_class(lab, dvc, int(k), categorization)
        if c is not None:
            out.setdefault(c, []).append(int(k) - 1)
    return out


def animal_class_corr(traces, members, classes, t):
    """(C, C) matrix: mean Pearson correlation over all neuron pairs (i in class a, j in class b) of one
    animal, NaN where a class is absent. When a == b the diagonal i == j (correlation 1) is included, as in
    the authors' code."""
    x = traces[:, :t]
    r = np.corrcoef(x)
    C = len(classes)
    m = np.full((C, C), np.nan)
    idx = {c: i for i, c in enumerate(classes)}
    present = [(idx[c], v) for c, v in members.items() if c in idx]
    for a, ia in present:
        for b, ib in present:
            m[a, b] = r[np.ix_(ia, ib)].mean()
    return m


def presence(members, classes):
    """(C, C) matrix: 1 where both classes are present in the animal, NaN otherwise (no trace is read)."""
    v = np.array([c in members for c in classes], float)
    m = np.outer(v, v)
    m[m == 0] = np.nan
    return m


ROI_CONF_MIN = 2.0  # theta_confidence of the authors' match_roi


def match_roi(roi_ids, roi_match, roi_conf):
    """1-based trace index for a label's NeuroPAL ROIs: the ROI with the highest registration confidence wins;
    None unless it maps to a trace (roi_match > 0) with confidence >= ROI_CONF_MIN (the authors' match_roi)."""
    best, m = 0.0, 0
    for r in roi_ids:
        if roi_conf[r - 1] > best:
            best, m = roi_conf[r - 1], int(roi_match[r - 1])
    return m if m != 0 and best >= ROI_CONF_MIN else None


def class_members_2023(labels_by_class, roi_match, roi_conf, dvc, categorization=None):
    """class -> list of 0-based trace indices, from the 2023 labels of one recording."""
    out = {}
    for L in labels_by_class.values():
        for lab in L:
            if lab["confidence"] < CONF_MIN or "alt" in lab["label"]:
                continue
            idx = match_roi(lab["roi_id"], roi_match, roi_conf)
            if idx is None:
                continue
            c = label_class(lab, dvc, idx, categorization)
            if c is not None:
                out.setdefault(c, []).append(idx - 1)
    return out


def load_h5(path):
    import h5py
    with h5py.File(path, "r") as f:
        traces = f["gcamp/trace_array"][()].T  # neurons x time (stored column-major by Julia)
        rm = f["neuropal_registration/roi_match"][()]
        rc = f["neuropal_registration/roi_match_confidence"][()]
    return traces, rm, rc


def load_all_2023(h5_dir, labels_json, json_dir, uids, heat, ref_path, encoding_dv=True, presence_only=False,
                  allowed=None):
    """As load_all, from the 2023 files. The head-curvature categorization for SIA/SMB is read from the
    WormWideWeb JSON of the same recording (identical traces, PROTOCOL.md section 2)."""
    ref = load_reference(ref_path)
    dvc = dv_classes(ref)
    labels = json.loads(Path(labels_json).read_text())
    recs = []
    for uid in uids:
        traces, rm, rc = load_h5(Path(h5_dir) / f"{uid}-data.h5")
        cat = None
        if encoding_dv:
            cat = json.load(bz2.open(Path(json_dir) / f"{uid}.json.bz2"))["encoding"]["neuron_categorization"]
        members = class_members_2023(labels[uid], rm, rc, dvc, cat)
        if allowed is not None:  # protocol change 1: only classes with the authors' hierarchical-model fit
            members = {c: v for c, v in members.items() if c in allowed}
        recs.append((uid, traces, members))
    classes = sorted({c for _, _, m in recs for c in m})
    if presence_only:
        stack = np.stack([presence(m, classes) for _, _, m in recs])
    else:
        stack = np.stack([animal_class_corr(tr, m, classes, time_range(uid, heat)) for uid, tr, m in recs])
    return stack, classes, recs


def load_all(inputs, uids, heat, encoding_dv=True, presence_only=False):
    """Per-animal class correlation stack (A, C, C) and the class list (sorted). encoding_dv=False takes the
    D/V of SIA and SMB from the label instead of the head-curvature categorization."""
    ref = load_reference(Path(inputs) / "neuron_class_all.csv")
    dvc = dv_classes(ref)
    recs = []
    for uid in uids:
        traces, labels, cat = load_recording(Path(inputs) / "traces" / f"{uid}.json.bz2")
        recs.append((uid, traces, class_members(labels, dvc, cat if encoding_dv else None)))
    classes = sorted({c for _, _, m in recs for c in m})
    if presence_only:
        stack = np.stack([presence(m, classes) for _, _, m in recs])
    else:
        stack = np.stack([animal_class_corr(tr, m, classes, time_range(uid, heat)) for uid, tr, m in recs])
    return stack, classes, recs


def mean_abs_corr(stack, weights=None):
    """|mean over animals| of the per-animal class correlation, NaN where no animal has both classes.
    `weights` (A,) = multiplicity of each animal (bootstrap); None = each animal once."""
    w = np.ones(stack.shape[0]) if weights is None else np.asarray(weights, float)
    ok = ~np.isnan(stack)
    num = np.einsum("a,aij->ij", w, np.where(ok, stack, 0.0))
    den = np.einsum("a,aij->ij", w, ok.astype(float))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.abs(num / den)


# ---------------------------------------------------------------- connectome

def load_graph(paths, ref):
    """Directed chemical edge set, undirected electrical edge set (as ordered pairs both ways), node list.

    Synapse counts are summed per (pre, post, type) over the datasets; a pair is an edge if the sum is
    greater than MIN_SYN; self-pairs are dropped."""
    counts = {}
    nodes = set()
    for p in paths:
        for s in json.loads(Path(p).read_text()):
            a, b = node_name(s["pre"], ref), node_name(s["post"], ref)
            nodes.update((a, b))
            k = (a, b, "chem" if s["typ"] == 0 else "elec")
            counts[k] = counts.get(k, 0) + sum(s["syn"])
    chem, elec = set(), set()
    for (a, b, t), n in counts.items():
        if a == b or n <= MIN_SYN:
            continue
        if t == "chem":
            chem.add((a, b))
        else:
            elec.add((a, b))
            elec.add((b, a))
    return chem, elec, sorted(nodes)


def load_types(path):
    """Witvliet table S1: class -> cell type."""
    out = {}
    with open(path, newline="") as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            if len(row) >= 3:
                out[row[0]] = row[2]
    return out


MUSCLE_OR_UNKNOWN = {"CEPshD", "CEPshV", "GLRD", "GLRV", "NR_fragment", "vncfrag", "G1", "G2", "CAN", "VAn",
                     "Fragment", "pm5", "pm1", "pm4", "pm3", "pm6", "pm7", "mc3", "mc2", "pm2"}


def is_neuron_node(node, ref, types):
    """False for muscles and the authors' 'unknown' list (their get_neuron_type_wv)."""
    key = node.upper()
    base = ref[key][0] if key in ref else node
    t = types.get(base)
    if t is not None:
        return t not in ("muscle", "unknown")
    if base.startswith("BWM") or base in MUSCLE_OR_UNKNOWN or node in MUSCLE_OR_UNKNOWN:
        return False
    return True


# ---------------------------------------------------------------- positions

def load_atlas(path):
    """name -> (x, y, z) in µm from the Skuhersky atlas (headerless 'name,x,y,z' rows)."""
    pos = {}
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if len(row) >= 4:
                try:
                    xyz = np.array([float(v) for v in row[1:4]])
                except ValueError:
                    continue
                name = row[0].strip().upper()
                pos[name] = xyz
                m = re.fullmatch(r"([A-Z]+)(\d)", name)  # the atlas writes VB2 where NeuroPAL writes VB02
                if m:
                    pos[f"{m.group(1)}0{m.group(2)}"] = xyz
    return pos


def class_centroids(classes, ref, atlas):
    """class -> mean atlas position of its member neurons (members from the reference table); NaN if none."""
    members = {}
    for name, (c, dv, lr) in ref.items():
        cl = _lr(c + dv if dv in ("D", "V") else c, lr)
        if name.upper() in atlas:
            members.setdefault(cl, []).append(atlas[name.upper()])
    out = {}
    for c in classes:
        v = members.get(c)
        out[c] = np.mean(v, axis=0) if v else np.full(3, np.nan)
    return out

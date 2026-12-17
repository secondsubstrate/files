"""Loading for Q-077: connectome, cell classes, observed pairs, detected responses, positions.

Written from the Methods of Sale & Richardson (bioRxiv 10.64898/2026.11.03.762695) and the layout of the
public data files; the authors' repository has no licence file and none of its code is copied here.

Orientation everywhere: first index = stimulated / presynaptic neuron s, second = responding / postsynaptic r.
"""
import csv
import json
import re
from pathlib import Path

import numpy as np

MUSCLES_KEPT = ("anal", "sph")  # the preprint keeps the anal depressor and sphincter muscles (302 nodes)


def normalise_name(name):
    """Strip padding and zero-padded indices: 'AS01 ' -> 'AS1'."""
    name = str(name).strip()
    m = re.match(r"^([A-Za-z]+)0+([0-9]+)$", name)
    return m.group(1) + m.group(2) if m else name


def is_node(name):
    """Neurons are the names that start with an upper-case letter in the Cook edge list; every muscle,
    marginal cell, hypodermis and intestine entry starts lower-case. Two muscles are kept."""
    return name[:1].isupper() or name in MUSCLES_KEPT


def load_connectome(path):
    """A[s, r] = chemical synapses plus gap-junction entries from s to r, summed as listed; sorted node names."""
    edges = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            row = {k.strip(): v.strip() for k, v in row.items()}
            edges.append((normalise_name(row["Source"]), normalise_name(row["Target"]), float(row["Weight"] or 0)))
    nodes = sorted({n for s, t, _ in edges for n in (s, t) if is_node(n)})
    idx = {n: i for i, n in enumerate(nodes)}
    A = np.zeros((len(nodes), len(nodes)))
    for s, t, w in edges:
        if s in idx and t in idx:
            A[idx[s], idx[t]] += w
    return A, nodes


def load_classes(cells_json, nodes):
    """Cell class per node from the cell table distributed with the Randi et al. atlas; a node that is not
    in the table (the two muscles) is its own class. Returns integer codes and the class names."""
    table = {normalise_name(c["name"]): c["class"] for c in json.loads(Path(cells_json).read_text())}
    names = [table.get(n, n) for n in nodes]
    uniq = sorted(set(names))
    code = {c: i for i, c in enumerate(uniq)}
    return np.array([code[c] for c in names]), uniq


def observation_counts(folder, nodes):
    """O[s, r] = number of stimulations of s in recordings in which r was identified (s != r).

    Per recording i: <i>_labels.txt has one label per region of interest, <i>_stim_neurons.txt the region
    index of each stimulation. Labels are used only when they match a node name."""
    idx = {n: i for i, n in enumerate(nodes)}
    O = np.zeros((len(nodes), len(nodes)))
    folder = Path(folder)
    for lab_file in sorted(folder.glob("*_labels.txt")):
        stim_file = folder / lab_file.name.replace("_labels.txt", "_stim_neurons.txt")
        if not stim_file.exists():
            continue
        labels = [normalise_name(line) for line in lab_file.read_text().splitlines()]
        present = sorted({idx[v] for v in labels if v in idx})
        for line in stim_file.read_text().splitlines():
            if not line.strip():
                continue
            k = int(line)
            if 0 <= k < len(labels) and labels[k] in idx:
                s = idx[labels[k]]
                for r in present:
                    if r != s:
                        O[s, r] += 1
    return O


def load_hits(funconn_json, nodes):
    """Boolean matrix H[s, r]: a detected response of r to stimulation of s in the released atlas."""
    idx = {n: i for i, n in enumerate(nodes)}
    H = np.zeros((len(nodes), len(nodes)), bool)
    n_rows = 0
    for row in json.loads(Path(funconn_json).read_text()):
        n_rows += 1
        s, r = normalise_name(row["pre"]), normalise_name(row["post"])
        if s in idx and r in idx:
            H[idx[s], idx[r]] = True
    return H, n_rows


def load_positions(path, nodes):
    """(n, 3) positions in µm from a headerless 'name,x,y,z' file; NaN for nodes that are absent."""
    pos = {}
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if len(row) >= 4:
                try:
                    pos[normalise_name(row[0])] = [float(v) for v in row[1:4]]
                except ValueError:
                    continue
    return np.array([pos.get(n, [np.nan] * 3) for n in nodes], float)

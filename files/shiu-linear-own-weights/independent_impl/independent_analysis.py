"""Independent implementation of prereg.md. Run with .venv/bin/python independent_analysis.py."""
import csv
import hashlib
import json
import os
import pickle
from pathlib import Path

# The large sparse matrix has only two right-hand sides.
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigs
from scipy.stats import spearmanr

BASE = Path(__file__).resolve().parent
DATA = BASE / "inputs"
OUT = BASE / "out"
GRAPH = "2023_03_23_connectivity_630_final.parquet"
NEURONS = "2023_03_23_completeness_630_final.csv"
BOOK = "shiu2024_supplementary_tables.xlsx"
GROUPS = "sez_neurons.pickle"
HASHES = {
    GRAPH: "94db8c650533bc36ffa3223f2e62325d5648b8d6bd31c3a4e1c804628c7557b3",
    NEURONS: "e6b71e17671a9bdb05f55e4bc6774640a1418cb7a05125e0fc994ad40f9bfdfb",
    GROUPS: "2bc5a2a8289924f2de39a8e68bdc07025cb6d6c6c6ddc83a973c0cace7cec2ce",
    BOOK: "6922e16825aa0c92a28e2a634b073dcad7641e9c9283c4b9d8ee1e34e6d9b8d9",
    "model.py": "fc45837d7122c6ce2a7f3f2f23c515992e4b232aadb919efabb72337fac88e4e",
}
MN9 = [720575940645521262, 720575940660219265]
K = 11.0 / 1120.0
VARIANTS = ["L2_gain_quarter", "L2_gain_x4", "two_step_only"]
SCORES = ["model", "L1", "L2", *VARIANTS, "L3", "P2"]


def matrices(roots):
    graph = pq.ParquetFile(DATA / GRAPH)
    n = len(roots)
    size = graph.metadata.num_rows
    assert size == 14687178 and n == 127400
    pre, post = (np.empty(size, np.int32) for _ in range(2))
    contacts, signed = (np.empty(size, np.int64) for _ in range(2))
    offset = 0
    for batch in graph.iter_batches(batch_size=250_000):
        rows = slice(offset, offset + len(batch))
        for side, indices in [("Presynaptic", pre), ("Postsynaptic", post)]:
            idx = batch[side + "_Index"].to_numpy()
            if idx.min() < 0 or idx.max() >= n or not np.array_equal(
                roots[idx], batch[side + "_ID"].to_numpy()
            ):
                raise ValueError(f"{side} index and root ID disagree")
            indices[rows] = idx
        contacts[rows] = batch["Connectivity"].to_numpy()
        signed[rows] = batch["Excitatory x Connectivity"].to_numpy()
        assert np.array_equal(signed[rows], contacts[rows] * batch["Excitatory"].to_numpy())
        offset += len(batch)
    assert offset == size
    u = coo_matrix((signed, (pre, post)), shape=(n, n)).tocsr()
    total = np.bincount(post, weights=contacts, minlength=n)
    reciprocal = np.divide(1., total, where=total != 0, out=np.zeros_like(total))
    w = coo_matrix((signed * reciprocal[post], (pre, post)), shape=(n, n)).tocsr()
    return u, w


def all_lengths(u, motors):
    scaled = u.astype(np.float64)
    value = eigs(scaled, k=1, which="LM", tol=1e-12, maxiter=100000,
                 v0=np.random.default_rng(0).random(u.shape[0]), return_eigenvectors=False)
    radius = float(abs(value[0]))
    scaled.data *= 0.5 / radius
    term = np.zeros((u.shape[0], 2))
    term[motors, [0, 1]] = 1
    total = np.zeros_like(term)
    for length in range(1, 10001):
        term = scaled @ term
        total += term
        if np.abs(term).max() <= 1e-15 * max(np.abs(total).max(), 1e-300):
            return total.mean(axis=1), {"spectral_radius_U": radius, "l3_terms": length}
    raise RuntimeError("L3 failed to converge")


def compute_scores():
    table = pd.read_excel(DATA / BOOK, sheet_name="Sup Table 3 Predicted MN9 vs. o")
    names = table.iloc[:, 0].tolist()
    observed = table["MN9 Optogenetic Activation Rate"]
    rates = table[["50 Hz MN9_Left", "50 Hz MN9_Right"]].to_numpy(dtype=float)
    assert observed.notna().all() and np.isfinite(rates).all()
    labels = (observed > 0).astype(int)
    assert len(set(names)) == len(names) == 106 and labels.sum() == 14
    frame = pd.DataFrame({"type": names, "label": labels,
                          "model": [round(float((l + r) / 2), 12) for l, r in rates]})
    roots = pd.read_csv(DATA / NEURONS, usecols=[0], dtype=np.int64).iloc[:, 0].to_numpy()
    index = {int(root): i for i, root in enumerate(roots)}
    assert len(index) == len(roots)
    motors = [index[root] for root in MN9]
    with (DATA / GROUPS).open("rb") as file:
        memberships = {name.casefold(): ids for name, ids in pickle.load(file).items()}
    groups = [[index[root] for root in memberships[name.casefold()]] for name in names]
    assert sum(map(len, groups)) == 372
    u, w = matrices(roots)
    direct = np.asarray(u[:, motors].sum(axis=1)).ravel()
    indirect = u @ direct
    a1, a2 = (np.array([v[g].sum() for g in groups]) for v in (direct, indirect))
    frame["A1"], frame["A2"] = a1, a2
    frame["L1"] = np.round(a1 / 2, 12)
    for name, gain in zip(["L2", *VARIANTS[:2]], [K, K * 0.25, K * 4.0], strict=True):
        frame[name] = np.round((gain * a1 + gain * gain * a2) / 2, 12)
    frame["two_step_only"] = np.round(a2 / 2, 12)
    d = w[:, motors].toarray()
    p2 = (d + w @ d).mean(axis=1)
    del w
    recomputed = np.round([p2[g].sum() for g in groups], 12)
    with (BASE / "published_p2.csv").open() as file:
        reference = list(csv.DictReader(file))
    published = {row["type"]: float(row["P2"]) for row in reference}
    if len(reference) != len(names) or published.keys() != set(names):
        raise ValueError("Published P2 type coverage differs")
    for name, score in zip(names, recomputed, strict=True):
        if score != published[name]:
            raise ValueError(f"P2 mismatch for {name}: {score} vs {published[name]}")
    l3, info = all_lengths(u, motors)
    frame["L3"] = np.round([l3[g].sum() for g in groups], 12)
    frame["P2"] = recomputed
    return frame, info


def measures(scores, labels, counts):
    """One row of multiplicities per sample. Each threshold admits a whole tie group."""
    order = np.argsort(-scores, kind="stable")
    starts = np.r_[0, np.flatnonzero(np.diff(scores[order])) + 1]
    weights = counts[:, order]
    size = np.add.reduceat(weights, starts, axis=1)
    pos = np.add.reduceat(weights * labels[order], starts, axis=1)
    neg = size - pos
    seen, hits = size.cumsum(axis=1), pos.cumsum(axis=1)
    precision = np.divide(hits, seen, where=seen > 0, out=np.zeros(seen.shape))
    ap = (pos * precision).sum(axis=1) / hits[:, -1]
    wins = (neg * (hits - pos * 0.5)).sum(axis=1)
    auc = wins / (hits[:, -1] * neg.sum(axis=1))
    places = np.minimum(size, np.maximum(11 - (seen - size), 0))
    share = np.divide(places, size, where=size > 0, out=np.zeros(size.shape))
    return ap, auc, (pos * share).sum(axis=1) / 11


def bootstrap_counts(labels):
    pos, neg = (np.flatnonzero(labels == value) for value in (1, 0))
    rng = np.random.default_rng(20261211)
    counts = np.empty((10000, len(labels)), dtype=np.int16)
    for row in counts:
        sample = np.r_[pos[rng.integers(0, 14, 14)], neg[rng.integers(0, 92, 92)]]
        row[:] = np.bincount(sample, minlength=len(labels))
    return counts


def classify(lo, hi):
    if -0.10 < lo and hi < 0.10:
        return "equivalent in practice"
    if lo > 0:
        return "model better"
    if hi < 0:
        return "L2 better"
    return "not distinguishable on this sample"


def main():
    for name, digest in HASHES.items():
        with (DATA / name).open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                raise ValueError(f"Input hash mismatch: {name}")
    frame, info = compute_scores()
    labels = frame.label.to_numpy()
    metrics = {}
    for name in SCORES:
        values = measures(frame[name].to_numpy(), labels, np.ones((1, len(labels)), dtype=int))
        metrics[name] = dict(zip(["AP", "AUROC", "precision_top11"],
                                 (float(v[0]) for v in values), strict=True))
    boot = {}
    pairs = [("model", "L2"), ("model", "L1"), ("model", "L3"), ("L2", "P2")]
    for left, right in pairs + [("model", name) for name in VARIANTS]:
        counts = bootstrap_counts(labels)
        x, y = (measures(frame[name].to_numpy(), labels, counts) for name in (left, right))
        entry = {}
        for i, name in enumerate(["AP", "AUROC"]):
            key = "d" + name
            entry[key] = metrics[left][name] - metrics[right][name]
            entry[key + "_lo"], entry[key + "_hi"] = np.percentile(x[i] - y[i], [2.5, 97.5])
        boot[left + " - " + right] = entry
    primary = boot["model - L2"]
    verdict = {}
    for name in ("AP", "AUROC"):
        lo, hi = (primary["d" + name + s] for s in ("_lo", "_hi"))
        verdict[name] = classify(lo, hi)
        if verdict[name] == "equivalent in practice" and (lo > 0 or hi < 0):
            print(name, "small difference favours", "model" if lo > 0 else "L2")
    verdict["overall"] = (verdict["AP"] if verdict["AP"] == verdict["AUROC"]
                          else "not distinguishable on this sample")

    OUT.mkdir(exist_ok=True)
    with (OUT / "scores_by_type.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(frame.columns)
        for row in frame.itertuples(index=False, name=None):
            writer.writerow([repr(x) if isinstance(x, float) else x for x in row])
    for name, obj in [("metrics", metrics), ("bootstrap", boot), ("verdict", verdict), ("info", info)]:
        (OUT / (name + ".json")).write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")
    print("P2 exactly matches all 106 published scores.")
    print("L2 negative:", (frame.L2 < 0).sum(), "zero:", (frame.L2 == 0).sum())
    for name in ["P2", "model"]:
        print("Spearman L2 vs", name, float(spearmanr(frame.L2, frame[name]).statistic))
    for name in VARIANTS[:2]:
        delta = metrics[name]["AP"] - metrics["L2"]["AP"]
        print(name, "AP change", delta, "gain flag", abs(delta) > 0.10)
    ranks = frame.set_index("type")[["model", "L2", "P2"]].rank(ascending=False, method="average")
    print(ranks.to_string())


if __name__ == "__main__":
    main()

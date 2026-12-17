"""Run from the task directory with the supplied Python environment."""
import csv
import hashlib
import io
import json
import pickle
import pickletools
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from openpyxl import load_workbook
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigs

INPUT = Path("inputs")
OUTPUT = Path("out")
BOOK = "shiu2024_supplementary_tables.xlsx"
MAP = "sez_neurons.pickle"
IDS = "2023_03_23_completeness_630_final.csv"
EDGES = "2023_03_23_connectivity_630_final.parquet"
MN9 = [720575940645521262, 720575940660219265]


def verify_inputs():
    hashes = {
        BOOK: "6922e16825aa0c92a28e2a634b073dcad7641e9c9283c4b9d8ee1e34e6d9b8d9",
        MAP: "2bc5a2a8289924f2de39a8e68bdc07025cb6d6c6c6ddc83a973c0cace7cec2ce",
        IDS: "e6b71e17671a9bdb05f55e4bc6774640a1418cb7a05125e0fc994ad40f9bfdfb",
        EDGES: "94db8c650533bc36ffa3223f2e62325d5648b8d6bd31c3a4e1c804628c7557b3",
    }
    for name, expected in hashes.items():
        with (INPUT / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected SHA-256 for {name}")


def read_table():
    book = load_workbook(INPUT / BOOK, read_only=True, data_only=True)
    try:
        rows = iter(book["Sup Table 3 Predicted MN9 vs. o"].values)
        header = next(rows)
        rates = header[:header.index("Standard Deviation")]
        left, right = [rates.index(f"50 Hz MN9_{side}") for side in ("Left", "Right")]
        observed = header.index("MN9 Optogenetic Activation Rate")
        records = [(r[0], int(r[observed] > 0), round((r[left] + r[right]) / 2., 12))
                   for r in rows if r[0] is not None]
    finally:
        book.close()
    table = pd.DataFrame(records, columns=["type", "label", "model"])
    assert len(table) == table["type"].nunique() == 106 and table.label.sum() == 14
    table.insert(0, "table_order", np.arange(1, len(table) + 1))
    return table


def type_members(names, index):
    raw = (INPUT / MAP).read_bytes()
    # Only literal dictionary/list construction, integers and strings are needed.
    allowed = {"PROTO", "FRAME", "EMPTY_DICT", "MEMOIZE", "MARK", "SHORT_BINUNICODE",
               "EMPTY_LIST", "LONG1", "APPENDS", "APPEND", "SETITEMS", "STOP"}
    if any(op.name not in allowed for op, _, _ in pickletools.genops(raw)):
        raise ValueError("Unexpected pickle instruction")
    mapping = pickle.Unpickler(io.BytesIO(raw)).load()
    lookup = {name.casefold(): roots for name, roots in mapping.items()}
    assert len(lookup) == len(mapping)
    groups = [index.get_indexer(lookup[name.casefold()]) for name in names]
    flat = np.concatenate(groups)
    assert flat.min() >= 0 and len(flat) == 372 and len(np.unique(flat)) == 369
    return groups


def weight_matrix(index):
    parquet = pq.ParquetFile(INPUT / EDGES)
    nrows = parquet.metadata.num_rows
    assert nrows == 14_687_178
    src = np.empty(nrows, dtype=np.int32)
    dst = np.empty_like(src)
    values = np.empty(nrows, dtype=np.float64)
    total = np.zeros(len(index), dtype=np.float64)
    start = 0
    for batch in parquet.iter_batches(batch_size=262144, columns=[
        "Presynaptic_ID", "Postsynaptic_ID", "Connectivity", "Excitatory"
    ]):
        pre, post, counts, signs = [col.to_numpy() for col in batch.columns]
        rows = slice(start, start + len(pre))
        src[rows] = index.get_indexer(pre)
        dst[rows] = index.get_indexer(post)
        assert src[rows].min() >= 0 and dst[rows].min() >= 0
        total += np.bincount(dst[rows], weights=counts, minlength=len(index))
        values[rows] = counts.astype(np.float64) * signs
        start += len(pre)
    assert start == nrows
    inverse = np.divide(1., total, out=np.zeros_like(total), where=total != 0)
    values *= inverse[dst]
    return coo_matrix((values, (src, dst)), shape=(len(index), len(index))).tocsr()


def anatomical_scores(w, targets, groups):
    direct = w[:, targets].toarray()
    short = direct + w @ direct
    n = w.shape[0]
    eig = eigs(w, k=1, which="LM", tol=1e-12, maxiter=100000,
               v0=np.random.default_rng(0).random(n), return_eigenvectors=False)
    radius = float(abs(eig[0]))
    a = 0.5 / radius
    term = a * direct
    running = np.zeros_like(term)
    for length in range(1, 10001):
        running += term
        if np.abs(term).max() <= 1e-15 * max(np.abs(running).max(), 1e-300):
            break
        term = a * (w @ term)
    else:
        raise ArithmeticError("P3 exceeded the maximum series length")

    scores = {}
    for key, paths in zip(("P1", "P2", "P3"), (direct, short, running)):
        bilateral = paths.mean(axis=1)
        scores[key] = [np.round(sum(float(bilateral[i]) for i in group), 12)
                       for group in groups]
    return scores, {"spectral_radius": radius, "a": a, "number_of_terms": length}


def rank_metrics(labels, scores):
    order = np.argsort(-scores, kind="stable")
    y = labels[order]
    ends = np.r_[np.flatnonzero(np.diff(scores[order]) != 0) + 1, len(y)]
    tp = np.cumsum(y)[ends - 1]
    pos = np.diff(tp, prepend=0)
    fp = ends - tp
    neg = np.diff(fp, prepend=0)
    ap = np.sum((pos / tp[-1]) * (tp / ends))
    auc = np.sum(pos * (fp[-1] - fp + 0.5 * neg)) / (tp[-1] * fp[-1])
    k = 11
    g = np.searchsorted(ends, k)
    before = ends[g] - pos[g] - neg[g]
    at_k = tp[g] - pos[g] + (k - before) * pos[g] / (pos[g] + neg[g])
    return np.array([ap, auc, at_k / k])


def paired_bootstrap(labels, model, other, delta):
    pos, neg = np.flatnonzero(labels == 1), np.flatnonzero(labels == 0)
    rng = np.random.default_rng(20261211)
    draws = np.empty((10000, 2))
    for i in range(len(draws)):
        sample = np.r_[pos[rng.integers(0, 14, 14)], neg[rng.integers(0, 92, 92)]]
        y = labels[sample]
        draws[i] = (rank_metrics(y, model[sample]) - rank_metrics(y, other[sample]))[:2]
    lower, upper = np.percentile(draws, [2.5, 97.5], axis=0, method="linear")
    result = {}
    for j, metric in enumerate(("dAP", "dAUROC")):
        result.update({metric: delta[j], metric + "_lo": lower[j], metric + "_hi": upper[j]})
    return result


def metric_verdict(lo, hi):
    if lo > -0.10 and hi < 0.10:
        return "equivalent in practice", ("model higher" if lo > 0 else "P2 higher" if hi < 0 else "")
    if lo > 0:
        return "model better", ""
    if hi < 0:
        return "P2 better", ""
    return "not distinguishable on this sample", ""


def verdict(primary):
    result = {}
    categories = []
    for metric in ("AP", "AUROC"):
        category, note = metric_verdict(primary[f"d{metric}_lo"], primary[f"d{metric}_hi"])
        categories.append(category)
        result[metric] = f"{category} ({note})" if note else category
    result["overall"] = categories[0] if categories[0] == categories[1] else "not distinguishable on this sample"
    return result


def write_json(filename, payload):
    (OUTPUT / filename).write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")


def main():
    verify_inputs()
    table = read_table()
    index = pd.Index(pd.read_csv(INPUT / IDS, usecols=[0], dtype=np.int64).iloc[:, 0])
    assert index.is_unique
    groups = type_members(table["type"], index)
    targets = index.get_indexer(MN9)
    assert np.all(targets >= 0)
    scores, info = anatomical_scores(weight_matrix(index), targets, groups)
    for name, score in scores.items():
        table[name] = score
    labels = table.label.to_numpy()
    names = ("model", "P1", "P2", "P3")
    metrics = {k: rank_metrics(labels, table[k].to_numpy()) for k in names}
    comparisons = {k: paired_bootstrap(labels, table.model.to_numpy(), table[k].to_numpy(),
                                       metrics["model"] - metrics[k]) for k in ("P2", "P1", "P3")}
    OUTPUT.mkdir(exist_ok=True)
    with (OUTPUT / "scores_by_type.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(table.columns)
        for order, name, label, *values in table.itertuples(index=False, name=None):
            writer.writerow([order, name, label, *(repr(float(v)) for v in values)])
    write_json("metrics.json", {k: dict(zip(("AP", "AUROC", "precision_top11"), v))
                               for k, v in metrics.items()})
    write_json("bootstrap.json", comparisons)
    write_json("verdict.json", verdict(comparisons["P2"]))
    write_json("p3_info.json", info)


if __name__ == "__main__":
    main()

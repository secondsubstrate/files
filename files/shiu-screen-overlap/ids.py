"""FlyWire 630 root IDs of the screen (the model's IDs) -> FlyWire 783 root IDs (the synapse table's IDs).

Matched by `supervoxel_id`: a supervoxel does not change between releases, and both annotation tables of
flywire_annotations give each neuron's anchor supervoxel (Q-083, PROTOCOL.md section 1). The two tables are the
inputs of Q-083 (`../q-083-shiu-screen-distance/inputs.py`, SHA-256 checked there).
"""

import csv
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q032 = HERE.parent / "q-032-shiu-screen-baselines"
Q083 = HERE.parent / "q-083-shiu-screen-distance"
MN9_630 = (720575940645521262, 720575940660219265)  # left, right (Q-032 build_table.MN9)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def q083_inputs():
    return _load("q083_inputs", Q083 / "inputs.py")


def _int(v):
    """Exact integer from a table cell ("123", "123.0"); never through a float, which would round 17-digit
    supervoxel IDs (independent check of 2026-12-09)."""
    if v in ("", "nan", "NaN", None):
        return None
    v = v.strip()
    if "." in v:
        whole, frac = v.split(".", 1)
        if frac.strip("0"):
            raise ValueError(f"not an integer: {v}")
        v = whole
    return int(v)


def supervoxels(path, col="supervoxel_id"):
    """root_id -> value of `col` (supervoxel_id or nucleus_id) as int, rows without it left out."""
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            v = _int(r.get(col, ""))
            if v is not None:
                out[int(r["root_id"])] = v
    return out


def map_630_to_783(ids630, sv630, root783_by_sv, nuc630=None, root783_by_nuc=None):
    """Return ({id630: id783}, {id630: 'supervoxel' | 'nucleus'}, [unmatched id630]).
    First by supervoxel_id; a neuron whose supervoxel is not in the 783 table is matched by nucleus_id."""
    out, how, missing = {}, {}, []
    for i in ids630:
        sv = sv630.get(i)
        nuc = (nuc630 or {}).get(i)
        if sv is not None and sv in root783_by_sv:
            out[i], how[i] = root783_by_sv[sv], "supervoxel"
        elif nuc is not None and nuc in (root783_by_nuc or {}):
            out[i], how[i] = root783_by_nuc[nuc], "nucleus"
        else:
            missing.append(i)
    return out, how, missing


def load_rows():
    """The 106 screen types in table order, with label, model score, P2 and v630 root IDs (from Q-032)."""
    with open(Q032 / "data" / "screen_types.csv", newline="") as f:
        table = {r["type"]: r for r in csv.DictReader(f)}
    with open(Q032 / "results" / "scores_by_type.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r["table_order"]))
    for r in rows:
        r["root_ids"] = [int(x) for x in table[r["type"]]["root_ids"].split()]
    return rows


def build_map():
    """Map every screened neuron and both MN9 from v630 to v783. Returns (map, missing, rows)."""
    inp = q083_inputs()
    inp.fetch()
    a630, a783 = inp.path(inp.ANN630), inp.path(inp.ANN783)
    root783_by_sv = {v: rid for rid, v in supervoxels(a783).items()}
    root783_by_nuc = {v: rid for rid, v in supervoxels(a783, "nucleus_id").items()}
    rows = load_rows()
    ids = sorted({i for r in rows for i in r["root_ids"]} | set(MN9_630))
    m, how, missing = map_630_to_783(ids, supervoxels(a630), root783_by_sv,
                                     supervoxels(a630, "nucleus_id"), root783_by_nuc)
    return m, how, missing, rows


if __name__ == "__main__":
    m, how, missing, rows = build_map()
    print(len(m), "mapped;", len(missing), "unmatched:", missing,
          "; by nucleus:", [k for k, v in how.items() if v == "nucleus"])
    print("MN9 783:", [m.get(i) for i in MN9_630])
    print("changed IDs:", sum(1 for k, v in m.items() if k != v))

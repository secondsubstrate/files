"""Q-086c: readers for the two Drosophila larva data sets (protocol addendum C). Standard library only.

D4  Barnes, Bonnéry, Cardona, PLoS ONE 17:e0266064 (2022), S1 File (CC BY 4.0): allmicro.csv inside the zip.
D5  eLife reviewed preprint 108643 (2025), github.com/comp-neural-circuits/circuit-stability-development
    (MIT), l1_PSD_areas.pkl and l3_PSD_areas.pkl (pandas DataFrames).

The pickles are NOT loaded with pickle.load on the real classes: a pickle can run any code. The files are checked
against pinned SHA-256 first; `SafeFrameUnpickler` then maps the nine pickle globals these files use to local
stand-ins and refuses every other global (this is safe for these two pinned files, not a general sandbox for any
pickle). The stand-ins rebuild plain Python columns from the raw array bytes.
"""
from __future__ import annotations

import csv
import io
import json
import pickle
import struct
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FLY = HERE / "inputs" / "fly"

BARNES_URL = ("https://journals.plos.org/plosone/article/file?type=supplementary"
              "&id=10.1371/journal.pone.0266064.s001")
BARNES_SHA = "84b7ceaa192d8ff074216799bb17a2993f400ccc4acb706af653648cbb7f7eed"
BARNES_CSV = "Rpackage/inst/data/allmicro.csv"
BARNES_CSV_SHA = "10d165249b262110df6f9bb929dd493ebfaca695600c12c9975c4c3c04145126"

D5_COMMIT = "8c2482020262f9a3601443d9e75c09253c01a974"
D5_RAW = "https://raw.githubusercontent.com/comp-neural-circuits/circuit-stability-development/" + D5_COMMIT + "/"
D5_FILES = {"l1": ("l1_PSD_areas.pkl", "d92fdfd623f0c398a855af3332add71e17fadc4cadba53d24784ebe9a175a46e"),
            "l3": ("l3_PSD_areas.pkl", "ef6f5f5cacb05462fbcedb29f2958e0e36a61e36a5f5e425484e8c8c1b2899eb")}
# Public CATMAID servers the authors' notebook Fig3.ipynb reads the skeletons from (no token)
CATMAID = {"l1": ("https://l1em.catmaid.virtualflybrain.org", 1),
           "l3": ("https://l3vnc.catmaid.virtualflybrain.org", 2)}


def sha256(path: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, dest: Path, sha: str | None) -> Path:
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "q086c-reanalysis"})
        with urllib.request.urlopen(req, timeout=120) as r:
            dest.write_bytes(r.read())
    if sha is not None and sha256(dest) != sha:
        raise SystemExit(f"SHA-256 mismatch for {dest}")
    return dest


# ---------------------------------------------------------------- D4 Barnes

def load_barnes() -> list[dict]:
    z = fetch(BARNES_URL, FLY / "barnes_s1.zip", BARNES_SHA)
    with zipfile.ZipFile(z) as zf:
        raw = zf.read(BARNES_CSV)
    import hashlib
    if hashlib.sha256(raw).hexdigest() != BARNES_CSV_SHA:
        raise SystemExit("allmicro.csv hash mismatch")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    for r in rows:
        r["synaptic_area"] = float(r["synaptic_area"])
    return rows


# ---------------------------------------------------------------- D5 safe pickle reader

_DTYPES = {"u8": "Q", "i8": "q", "f8": "d", "u4": "I", "i4": "i", "f4": "f"}


class _Dtype:
    def __init__(self, code, *_):
        self.code = code
        self.order = "<"

    def __setstate__(self, state):
        self.order = state[1]


class _Array:
    """Stand-in for numpy.ndarray: keeps shape, dtype and the decoded values (flat, C order)."""

    def __init__(self):
        self.shape, self.dtype, self.values = None, None, None

    def __setstate__(self, state):
        _ver, shape, dtype, fortran, data = state
        if fortran:
            raise ValueError("Fortran-order arrays are not expected in these files")
        self.shape, self.dtype = tuple(shape), dtype
        n = 1
        for s in self.shape:
            n *= s
        if dtype.code.startswith("O"):
            self.values = list(data)
        else:
            fmt = _DTYPES[dtype.code]
            order = "<" if dtype.order in ("<", "|", "=") else ">"
            self.values = list(struct.unpack(f"{order}{n}{fmt}", data))
        if len(self.values) != n:
            raise ValueError("array size mismatch")

    def rows(self):
        """2-D array (k, n) -> list of k rows."""
        if len(self.shape) == 1:
            return [self.values]
        k, n = self.shape
        return [self.values[i * n:(i + 1) * n] for i in range(k)]


def _reconstruct(_cls, _shape, _typecode):
    return _Array()


class _Index:
    def __init__(self, data=None, name=None):
        self.data = data
        self.name = name


def _new_index(_cls, d):
    data = d.get("data")
    return _Index(data.values if isinstance(data, _Array) else data, d.get("name"))


class _Block:
    def __init__(self, values, placement, ndim):
        self.values, self.placement, self.ndim = values, placement, ndim


def _unpickle_block(values, placement, ndim):
    return _Block(values, placement, ndim)


class _BlockManager:
    def __init__(self, *args):
        self.args = args  # pandas 2.x pickles BlockManager(blocks, axes) by REDUCE
        self.state = None

    def __setstate__(self, state):
        self.state = state


class _Frame:
    def __init__(self, *args):
        self.state = None

    def __setstate__(self, state):
        self.state = state


class _Slice:
    def __init__(self, start, stop, step):
        self.start, self.stop, self.step = start, stop, step

    def indices(self):
        return list(range(self.start, self.stop, self.step or 1))


ALLOWED = {
    ("pandas.core.frame", "DataFrame"): _Frame,
    ("pandas.core.internals.managers", "BlockManager"): _BlockManager,
    ("pandas._libs.internals", "_unpickle_block"): _unpickle_block,
    ("numpy.core.multiarray", "_reconstruct"): _reconstruct,
    ("numpy", "ndarray"): _Array,
    ("numpy", "dtype"): _Dtype,
    ("builtins", "slice"): _Slice,
    ("pandas.core.indexes.base", "_new_Index"): _new_index,
    ("pandas.core.indexes.base", "Index"): _Index,
}


class SafeFrameUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        try:
            return ALLOWED[(module, name)]
        except KeyError:
            raise pickle.UnpicklingError(f"global {module}.{name} is not on the allowlist") from None


def frame_columns(raw: bytes) -> dict[str, list]:
    """Decodes a pickled pandas DataFrame (BlockManager layout) into {column: list of values}."""
    obj = SafeFrameUnpickler(io.BytesIO(raw)).load()
    if not isinstance(obj, _Frame):
        raise ValueError("not a DataFrame")
    mgr = obj.state["_mgr"]
    if len(mgr.args) == 2 and mgr.state is None:
        blocks, axes = mgr.args
    else:
        axes, blocks = _manager_parts(mgr.state)
    columns = list(axes[0].data)
    nrows = len(axes[1].data)
    out = {}
    for b in blocks:
        place = b.placement.indices() if isinstance(b.placement, _Slice) else list(b.placement.values)
        rows = b.values.rows()
        if len(rows) != len(place):
            raise ValueError("block shape does not match its placement")
        for col_pos, vals in zip(place, rows):
            if len(vals) != nrows:
                raise ValueError("column length mismatch")
            out[columns[col_pos]] = vals
    if set(out) != set(columns):
        raise ValueError("missing columns")
    return {c: out[c] for c in columns}


def _manager_parts(st):
    if isinstance(st, tuple) and len(st) >= 2 and isinstance(st[0], list) and isinstance(st[1], (list, tuple)):
        return st[0], st[1]
    if isinstance(st, tuple) and len(st) == 4 and isinstance(st[3], dict):
        d = st[3]["0.14.1"]
        return d["axes"], d["blocks"]
    raise ValueError(f"unknown BlockManager state layout: {type(st)}")


def load_d5(stage: str) -> list[dict]:
    fname, sha = D5_FILES[stage]
    p = fetch(D5_RAW + fname, FLY / fname, sha)
    cols = frame_columns(p.read_bytes())
    n = len(next(iter(cols.values())))
    return [{c: cols[c][i] for c in cols} for i in range(n)]


# ---------------------------------------------------------------- D5 skeletons (authors' branch definition)

def fetch_skeleton(stage: str, skid: int) -> Path:
    """Downloads the CATMAID compact skeleton of one neuron once (cached in inputs/fly/skeletons/)."""
    server, pid = CATMAID[stage]
    dest = FLY / "skeletons" / f"{stage}_{skid}.json"
    if not dest.exists():
        url = f"{server}/{pid}/skeletons/{skid}/compact-detail?with_connectors=true"
        fetch(url, dest, None)
    return dest


def skeleton_nodes(stage: str, skid: int) -> dict[int, int | None]:
    """{treenode id: parent id or None} of one skeleton."""
    d = json.loads(fetch_skeleton(stage, skid).read_text())
    nodes = d[0] if isinstance(d, list) else d["nodes"]
    return {int(n[0]): (None if n[1] is None else int(n[1])) for n in nodes}


def branch_segments(parents: dict[int, int | None]) -> dict[int, int]:
    """The authors' «split at all branchpoints» (Fig3.ipynb, split_neuron): every node whose parent has more than
    one child is cut from its parent; returns {node: segment label}. A segment is the set of nodes connected
    after those cuts; the label is the segment's top node (the cut node, or the root)."""
    children: dict = {}
    for n, p in parents.items():
        if p is not None:
            children.setdefault(p, []).append(n)
    cut = {c for p, cs in children.items() if len(cs) > 1 for c in cs}
    label: dict = {}
    for n in parents:
        if n in label:
            continue
        path = []
        x = n
        while x not in label and x not in cut and parents.get(x) is not None:
            path.append(x)
            x = parents[x]
        top = label[x] if x in label else x
        if x not in label:
            label[x] = top
        for y in path:
            label[y] = top
    return label

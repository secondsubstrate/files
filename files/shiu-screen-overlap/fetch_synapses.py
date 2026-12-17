"""Extract the synapses Q-083b needs from the FlyWire 783 synapse table, without downloading the whole file.

Source: `fafb_783_synapses.parquet` (2,043,922,885 bytes, 55,595,125 rows, 556 row groups of 100,000 rows) in the
public bucket of the Lee lab (Harvard), gs://lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/fafb_783/,
documented at github.com/sjcabs/fly_connectome_data_tutorial (data/dataset_documentation/fafb_data.md). One row per
link between a presynaptic site and one postsynaptic partner (`prepost` = 0 in every row), FlyWire 783 root IDs in
`pre` and `post`, the presynaptic point in `x`, `y`, `z` (nm), the presynaptic site in `connector_id`. The rows are
sorted by `pre`, so the row groups that hold a given presynaptic neuron are known from the footer statistics.

Only byte ranges of the needed column chunks are fetched (HTTP Range, several connections in parallel; our link gives
about 40 kB/s per connection). Steps:
  1. footer (about 1.6 MB) -> row-group statistics;
  2. column `post` of every row group (about 190 MB) -> row groups that hold inputs to MN9;
  3. columns pre, post, connector_id, x, y, z of the row groups that hold inputs to MN9 or outputs of a screened
     neuron -> rows kept: pre in the screened neurons (783 IDs) or post in MN9.
Output: `data/synapses_subset.csv.gz` (committed) and its SHA-256 in `data/synapses_subset.sha256`.
The remote file is identified by its size, MD5 (GCS `x-goog-hash`) and generation, checked before any read.
"""

import concurrent.futures as cf
import csv
import gzip
import hashlib
import io
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ids  # noqa: E402

URL = ("https://storage.googleapis.com/lee-lab_brain-and-nerve-cord-fly-connectome/"
       "compiled_data/fafb_783/fafb_783_synapses.parquet")
SIZE = 2_043_922_885
MD5_B64 = "qJUwkoDyQZKtpsys7Q7/Iw=="       # x-goog-hash md5 of the whole object
GENERATION = "1788202446221480"           # x-goog-generation (object version), 2026-08-31
COLUMNS = ["pre", "post", "connector_id", "x", "y", "z"]
OUT = HERE / "data" / "synapses_subset.csv.gz"
WORKERS = 12


def _get(start, end, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(URL, headers={"Range": f"bytes={start}-{end}"})
            with urllib.request.urlopen(req, timeout=300) as r:
                if r.status != 206:
                    raise IOError(f"status {r.status}")
                data = r.read()
            if len(data) != end - start + 1:
                raise IOError("short read")
            return data
        except Exception as e:  # noqa: BLE001  (network: retry)
            if k == tries - 1:
                raise
            time.sleep(2 + 3 * k)
            print("retry", start, end, e, flush=True)


def check_remote():
    req = urllib.request.Request(URL, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as r:
        h = r.headers
        size = int(h["Content-Length"])
        md5 = [v.split("=", 1)[1] for v in h.get_all("x-goog-hash") if v.startswith("md5=")]
        gen = h.get("x-goog-generation")
    if size != SIZE or md5 != [MD5_B64] or gen != GENERATION:
        raise SystemExit(f"remote file changed: size {size}, md5 {md5}, generation {gen}")
    return {"size": size, "md5_base64": MD5_B64, "generation": gen}


class RangeCache:
    """A read-only file for pyarrow backed by byte ranges fetched in advance."""

    def __init__(self):
        self.chunks = []  # (start, bytes)

    def add(self, start, data):
        self.chunks.append((start, data))

    def fetch(self, ranges):
        ranges = sorted(set(ranges))
        with cf.ThreadPoolExecutor(WORKERS) as ex:
            for (s, e), data in zip(ranges, ex.map(lambda se: _get(*se), ranges)):
                self.add(s, data)

    def drop(self):
        self.chunks = []

    def pyfile(self):
        cache = self

        class F(io.RawIOBase):
            pos = 0

            def readable(self):
                return True

            def seekable(self):
                return True

            def seek(self, off, whence=0):
                self.pos = off if whence == 0 else (self.pos + off if whence == 1 else SIZE + off)
                return self.pos

            def tell(self):
                return self.pos

            def readinto(self, b):
                # a read may span several fetched chunks that touch or overlap
                n, done = len(b), 0
                while done < n:
                    p = self.pos + done
                    for s, d in cache.chunks:
                        if s <= p < s + len(d):
                            k = min(n - done, s + len(d) - p)
                            b[done:done + k] = d[p - s:p - s + k]
                            done += k
                            break
                    else:
                        raise IOError(f"range {self.pos}+{n} not fetched (at {p})")
                self.pos += n
                return n

        return pa.PythonFile(F(), mode="r")


def chunk_range(rg, name):
    for i in range(rg.num_columns):
        c = rg.column(i)
        if c.path_in_schema == name:
            start = c.dictionary_page_offset if c.has_dictionary_page else c.data_page_offset
            return start, start + c.total_compressed_size - 1
    raise KeyError(name)


def span_ranges(rg, names):
    """Byte ranges covering the chunks of `names`, merged into one span per run of adjacent columns
    (pyarrow coalesces reads of neighbouring chunks, so the bytes between them must be present too)."""
    order = [rg.column(i).path_in_schema for i in range(rg.num_columns)]
    idx = sorted(order.index(n) for n in names)
    runs, cur = [], [idx[0]]
    for i in idx[1:]:
        if i - cur[-1] <= 2:  # adjacent, or one small column between
            cur.append(i)
        else:
            runs.append(cur)
            cur = [i]
    runs.append(cur)
    out = []
    for run in runs:
        lo = chunk_range(rg, order[run[0]])[0]
        hi = chunk_range(rg, order[run[-1]])[1]
        out.append((lo, hi))
    return out


def main():
    remote = check_remote()
    cache = RangeCache()
    tail = _get(SIZE - 8, SIZE - 1)
    assert tail[4:] == b"PAR1"
    flen = int.from_bytes(tail[:4], "little")
    cache.add(SIZE - 8 - flen, _get(SIZE - 8 - flen, SIZE - 1))
    pf = pq.ParquetFile(cache.pyfile())
    md = pf.metadata
    print("rows", md.num_rows, "row groups", md.num_row_groups, flush=True)

    m, how, missing, rows = ids.build_map()
    assert not missing
    mn9 = {str(m[i]) for i in ids.MN9_630}
    screened = {str(m[i]) for r in rows for i in r["root_ids"]}
    want_pre = screened | mn9

    def pre_groups():
        out = set()
        for g in range(md.num_row_groups):
            st = md.row_group(g).column(15).statistics  # 'pre'
            assert md.row_group(g).column(15).path_in_schema == "pre"
            if any(st.min <= p <= st.max for p in want_pre):
                out.add(g)
        return out

    g_pre = pre_groups()
    print("row groups with screened or MN9 presynapses:", len(g_pre), flush=True)

    # step 2: column 'post' everywhere, in batches of row groups
    g_post = set()
    groups = list(range(md.num_row_groups))
    gpost_file = HERE / "external" / "row_groups_with_mn9_inputs.txt"
    if gpost_file.exists():
        g_post = {int(x) for x in gpost_file.read_text().split()}
        groups = []
        print("row groups with MN9 inputs (cached from a previous scan):", len(g_post), flush=True)
    for b in range(0, len(groups), 48):
        batch = groups[b:b + 48]
        cache.fetch([chunk_range(md.row_group(g), "post") for g in batch])
        for g in batch:
            t = pf.read_row_group(g, columns=["post"])
            if pc.any(pc.is_in(t["post"], value_set=pa.array(sorted(mn9)))).as_py():
                g_post.add(g)
        cache.chunks = cache.chunks[:1]  # keep the footer
        print(f"post scanned {min(b + 48, len(groups))}/{len(groups)}; groups with MN9 inputs {len(g_post)}",
              flush=True)

    if groups:
        (HERE / "external").mkdir(exist_ok=True)
        gpost_file.write_text(" ".join(map(str, sorted(g_post))) + "\n")

    # step 3: the needed columns of the selected row groups
    sel = sorted(g_pre | g_post)
    kept = []
    for b in range(0, len(sel), 24):
        batch = sel[b:b + 24]
        cache.fetch([r for g in batch for r in span_ranges(md.row_group(g), COLUMNS)])
        for g in batch:
            t = pf.read_row_group(g, columns=COLUMNS)
            mask = pc.or_(pc.is_in(t["pre"], value_set=pa.array(sorted(want_pre))),
                          pc.is_in(t["post"], value_set=pa.array(sorted(mn9))))
            kept.append(t.filter(mask))
        cache.chunks = cache.chunks[:1]
        print(f"rows read {min(b + 24, len(sel))}/{len(sel)} groups", flush=True)

    t = pa.concat_tables(kept)
    order = np.lexsort((np.asarray(t["connector_id"].to_pylist(), dtype=object).astype(str),
                        np.asarray(t["post"].to_pylist(), dtype=object).astype(str),
                        np.asarray(t["pre"].to_pylist(), dtype=object).astype(str)))
    t = t.take(pa.array(order))
    OUT.parent.mkdir(exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNS)
    for row in zip(*[t[c].to_pylist() for c in COLUMNS]):
        w.writerow(row)
    raw = buf.getvalue().encode()
    with gzip.GzipFile(OUT, "wb", mtime=0) as f:
        f.write(raw)
    digest = hashlib.sha256(raw).hexdigest()
    (HERE / "data" / "synapses_subset.sha256").write_text(
        f"{digest}  synapses_subset.csv (uncompressed)\n"
        f"# source {URL}\n# size {remote['size']} md5(base64) {remote['md5_base64']} "
        f"generation {remote['generation']}\n# rows kept {t.num_rows}; row groups read: pre {len(g_pre)}, "
        f"MN9 inputs {len(g_post)}, union {len(sel)}\n")
    print("kept", t.num_rows, "rows; sha256", digest, flush=True)


if __name__ == "__main__":
    main()

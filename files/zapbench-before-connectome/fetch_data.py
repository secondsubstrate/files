#!/usr/bin/env python3
"""Download the ZAPBench inputs of Q-031 from the public bucket over HTTPS.

Fetches three things into data/ (not committed, not redistributed):
  * the trace matrix            volumes/20240930/traces/                    -> traces.npy
  * the stimulus-evoked response volumes/20240930/stimulus_evoked_response/ -> stimulus_evoked_response.npy
  * the authors' result dataframe dataframes/20250131/combined.json         -> combined.json

Both arrays are Zarr v3, float32 little-endian, uncompressed, chunks of 512 x 512, so they are
read here without a Zarr library: each chunk file is 512*512*4 bytes, row-major. A missing chunk
(HTTP 404) is the fill value 0.0, as Zarr defines.

A SHA-256 of each assembled array and of combined.json is written to raw/data_manifest.sha256.
About 4.6 GB of disk and of download. Usage: python3 fetch_data.py [--workers 16]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
BASE = "https://storage.googleapis.com/zapbench-release/"
ARRAYS = {
    "traces": "volumes/20240930/traces/",
    "stimulus_evoked_response": "volumes/20240930/stimulus_evoked_response/",
}
DATAFRAME = "dataframes/20250131/combined.json"
EXPECTED_META = {
    "shape": [7879, 71721],
    "data_type": "float32",
    "chunk_shape": [512, 512],
}


def get(url: str, tries: int = 6) -> bytes | None:
    """GET a URL; None on 404; retries on other errors."""
    err: Exception | None = None
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except Exception as e:  # noqa: BLE001 - network errors of any kind are retried
            err = e
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"failed after {tries} tries: {url}: {err}")


def get_required(url: str) -> bytes:
    raw = get(url)
    if raw is None:
        raise RuntimeError(f"not found: {url}")
    return raw


def check_meta(meta: dict) -> None:
    """Refuse to read an array whose layout is not the one this reader assumes."""
    assert meta["zarr_format"] == 3 and meta["node_type"] == "array", meta
    assert meta["shape"] == EXPECTED_META["shape"], meta["shape"]
    assert meta["data_type"] == EXPECTED_META["data_type"], meta["data_type"]
    assert meta["chunk_grid"]["configuration"]["chunk_shape"] == EXPECTED_META["chunk_shape"]
    assert meta["chunk_key_encoding"]["name"] == "default"
    codecs = meta["codecs"]
    assert len(codecs) == 1 and codecs[0]["name"] == "bytes", codecs
    assert codecs[0]["configuration"]["endian"] == "little"
    assert meta["fill_value"] == 0.0


def chunk_grid(shape: tuple[int, int], chunk: tuple[int, int]) -> list[tuple[int, int]]:
    return [(i, j) for i in range(-(-shape[0] // chunk[0])) for j in range(-(-shape[1] // chunk[1]))]


def place_chunk(out: np.ndarray, i: int, j: int, raw: bytes | None, chunk: tuple[int, int]) -> None:
    """Write one chunk (or the fill value) into its place; edge chunks are cropped."""
    r0, c0 = i * chunk[0], j * chunk[1]
    r1, c1 = min(r0 + chunk[0], out.shape[0]), min(c0 + chunk[1], out.shape[1])
    if raw is None:
        out[r0:r1, c0:c1] = 0.0
        return
    block = np.frombuffer(raw, dtype="<f4")
    assert block.size == chunk[0] * chunk[1], (i, j, block.size)
    out[r0:r1, c0:c1] = block.reshape(chunk)[: r1 - r0, : c1 - c0]


def fetch_array(name: str, workers: int) -> Path:
    dest = DATA / f"{name}.npy"
    if dest.exists():
        print(f"{name}: already present")
        return dest
    prefix = BASE + ARRAYS[name]
    meta = json.loads(get_required(prefix + "zarr.json"))
    check_meta(meta)
    (DATA / f"{name}.zarr.json").write_text(json.dumps(meta, indent=1))
    shape = tuple(meta["shape"])
    chunk = tuple(meta["chunk_grid"]["configuration"]["chunk_shape"])
    tmp = DATA / f"{name}.partial.npy"
    out = np.lib.format.open_memmap(tmp, mode="w+", dtype="<f4", shape=shape)
    grid = chunk_grid(shape, chunk)
    missing = 0
    with cf.ThreadPoolExecutor(workers) as pool:
        futs = {pool.submit(get, f"{prefix}c/{i}/{j}"): (i, j) for i, j in grid}
        for n, fut in enumerate(cf.as_completed(futs), 1):
            i, j = futs[fut]
            raw = fut.result()
            missing += raw is None
            place_chunk(out, i, j, raw, chunk)
            if n % 200 == 0 or n == len(grid):
                print(f"{name}: {n}/{len(grid)} chunks", flush=True)
    out.flush()
    del out
    tmp.rename(dest)
    print(f"{name}: done, {missing} chunks absent (fill value)")
    return dest


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()
    DATA.mkdir(exist_ok=True)
    paths = []
    df = DATA / "combined.json"
    if not df.exists():
        df.write_bytes(get_required(BASE + DATAFRAME))
    paths.append(df)
    for name in ARRAYS:
        paths.append(fetch_array(name, args.workers))
    lines = [f"{sha256(p)}  data/{p.name}  {p.stat().st_size}" for p in paths]
    (HERE / "raw").mkdir(exist_ok=True)
    (HERE / "raw" / "data_manifest.sha256").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

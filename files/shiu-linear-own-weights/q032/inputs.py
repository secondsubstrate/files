"""External inputs of Q-032: where they come from and their SHA-256.

`python3 inputs.py` downloads anything missing into external/ (not in git, not redistributed)
and checks every hash. The FlyWire-derived files are CC BY-NC 4.0 (FlyWire terms); the Shiu
model repository is MIT; the supplementary spreadsheet is CC BY 4.0 with the article; Ryan's
archive is CC BY 4.0 (data) and MIT (code).
"""

import hashlib
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTERNAL = HERE / "external"

SHIU_COMMIT = "91bdd1e7dcf193f3e7ca5a8933497fcef63b7960"
SHIU_RAW = "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/" + SHIU_COMMIT + "/"

FILES = {
    # name: (url, sha256)
    "2023_03_23_completeness_630_final.csv": (
        SHIU_RAW + "2023_03_23_completeness_630_final.csv",
        "e6b71e17671a9bdb05f55e4bc6774640a1418cb7a05125e0fc994ad40f9bfdfb"),
    "2023_03_23_connectivity_630_final.parquet": (
        SHIU_RAW + "2023_03_23_connectivity_630_final.parquet",
        "94db8c650533bc36ffa3223f2e62325d5648b8d6bd31c3a4e1c804628c7557b3"),
    "sez_neurons.pickle": (
        SHIU_RAW + "sez_neurons.pickle",
        "2bc5a2a8289924f2de39a8e68bdc07025cb6d6c6c6ddc83a973c0cace7cec2ce"),
    "model.py": (SHIU_RAW + "model.py",
                 "fc45837d7122c6ce2a7f3f2f23c515992e4b232aadb919efabb72337fac88e4e"),
    "utils.py": (SHIU_RAW + "utils.py",
                 "f378cf0b464f2ac5e1daf3609ba25fd51c7e34f294846281707ffe006c3e9ef1"),
    "shiu2024_supplementary_tables.xlsx": (
        "https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-024-07763-9/"
        "MediaObjects/41586_2024_7763_MOESM2_ESM.xlsx",
        "6922e16825aa0c92a28e2a634b073dcad7641e9c9283c4b9d8ee1e34e6d9b8d9"),
    "fly-real-conditions-v0.2.1.zip": (
        "https://zenodo.org/api/records/24580832/files/fly-real-conditions-v0.2.1.zip/content",
        "60ac16ba518e0093426f6286651dde924c0b3f6f0341b45969bd478ba808ad0b"),
}

HASHES_FILE = HERE / "data" / "input_hashes.txt"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def path(name):
    return EXTERNAL / name


def fetch(names=None):
    EXTERNAL.mkdir(exist_ok=True)
    out = {}
    for name, (url, expected) in FILES.items():
        if names and name not in names:
            continue
        p = path(name)
        if not p.exists():
            print("downloading", url, flush=True)
            tmp = p.with_suffix(p.suffix + ".part")
            urllib.request.urlretrieve(url, tmp)
            tmp.rename(p)
        digest = sha256(p)
        if expected and digest != expected:
            raise SystemExit(f"SHA-256 mismatch for {name}: {digest} != {expected}")
        out[name] = digest
    return out


def ryan_member(member):
    """Read one file from Ryan's archive without extracting it."""
    with zipfile.ZipFile(path("fly-real-conditions-v0.2.1.zip")) as z:
        return z.read("fly-real-conditions-v0.2.1/" + member)


def main():
    digests = fetch()
    HASHES_FILE.parent.mkdir(exist_ok=True)
    HASHES_FILE.write_text("".join(f"{d}  {n}\n" for n, d in sorted(digests.items())))
    print(HASHES_FILE.read_text(), end="")


if __name__ == "__main__":
    main()
    sys.exit(0)

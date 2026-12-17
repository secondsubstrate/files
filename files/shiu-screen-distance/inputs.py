"""External inputs of Q-083: where they come from and their SHA-256.

`python3 inputs.py` downloads anything missing into external/ (not in git, not redistributed) and checks every
hash. Both files come from github.com/flyconnectome/flywire_annotations (Schlegel et al. 2024); the repository has
no licence file, FlyWire data are CC BY-NC 4.0. raw.githubusercontent.com was slow from our machine (tens of kB/s);
if the download stalls, `git clone --filter=blob:none --no-checkout` of the repository and
`git checkout <commit> -- <path>` give the same bytes.
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTERNAL = HERE / "external"
RAW = "https://raw.githubusercontent.com/flyconnectome/flywire_annotations/"

ANN630 = "Supplemental_file1_annotations.tsv"
ANN783 = "Supplemental_file1_neuron_annotations.tsv"

FILES = {
    # tag v1.1.0 = commit df6bb136f5b3d91c3992df4e8de2642329e2a384; FlyWire segmentation 630 (the model's IDs)
    ANN630: (RAW + "df6bb136f5b3d91c3992df4e8de2642329e2a384/supplemental_files/" + ANN630,
             "55c99c61eecf8db6cc36f1a684b35e4c4208afbab02197d753ccc8dc2a6e2e76"),
    # commit of 29 Sep 2026; FlyWire 783 (used only to check coordinates)
    ANN783: (RAW + "a83b2776d60d5764cef36b927f5f9679c16c47a2/supplemental_files/" + ANN783,
             "b214970b55d2fbe0853bba536fdcb9e28730f4eb7ab06f600491df795da683cd"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def path(name):
    return EXTERNAL / name


def fetch():
    EXTERNAL.mkdir(exist_ok=True)
    out = {}
    for name, (url, expected) in FILES.items():
        p = path(name)
        if not p.exists():
            print("downloading", url, flush=True)
            tmp = p.with_suffix(p.suffix + ".part")
            urllib.request.urlretrieve(url, tmp)
            tmp.rename(p)
        digest = sha256(p)
        if digest != expected:
            raise SystemExit(f"SHA-256 mismatch for {name}: {digest} != {expected}")
        out[name] = digest
    return out


if __name__ == "__main__":
    for k, v in fetch().items():
        print(v, k)
    sys.exit(0)

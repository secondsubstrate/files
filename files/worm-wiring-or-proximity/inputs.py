"""Download the pinned inputs for Q-030 and check their SHA-256 (PROTOCOL.md, section 1).

Usage: python3 inputs.py   -> creates inputs/Creamer_LDS_2026 and inputs/atlas.csv
"""
import hashlib
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
REPO_URL = "https://github.com/Nondairy-Creamer/Creamer_LDS_2026"
REPO_COMMIT = "bba43302d50a4947804d98b01779856e648237cc"
# Models of the earlier release (repository state before commit 8c77b83, 11 May 2026): the v3 (92%) models.
V3_COMMIT = "ce99a4927e350f5d796157d59969d4347bf4258e"
V3_FILES = {
    "v3_models/connectome_constrained.pkl": "quick_start_examples/models/connectome_constrained.pkl",
    "v3_models/shuffled_constrained.pkl": "quick_start_examples/models/shuffled_constrained.pkl",
    "v3_models/fully_connected.pkl": "quick_start_examples/models/unconstrained.pkl",
    "v3_data/measured_stams.pkl": "quick_start_examples/data/measured_stams.pkl",
    "v3_data/measured_corr.pkl": "quick_start_examples/data/measured_corr.pkl",
}
ATLAS_URL = ("https://raw.githubusercontent.com/bluevex/elegans-atlas/"
             "65967d8abc38027ca69cdac18024052d168b8575/LowResAtlasWithHighResHeadsAndTails.csv")

HASHES = {
    "Creamer_LDS_2026/models/connectome_constrained.pkl": "1d2dbb1966794b2e3108de2dfaaad099d1e1989fcc432d65c7f669f3610f302d",
    "Creamer_LDS_2026/models/shuffled_constrained.pkl": "d59cdacc120b79c59ceffa8d14bbba4038c641cd50b2dea4867a3bb7003ee1c0",
    "Creamer_LDS_2026/models/fully_connected.pkl": "34c85c16317fc9105abe89575ed1a2660faae4e29ebfebbd6fbd9cd99012be3f",
    "Creamer_LDS_2026/data/measured_stams.pkl": "e6562954067ad5b84a2a33a434f92c5d21eece5ae56270bfd5d6fe5f8b17669a",
    "Creamer_LDS_2026/data/measured_corr.pkl": "b1f64846cd8136b43db5c96c33ea650619ad218c7e83551f4a3222268bd1f570",
    "v3_models/connectome_constrained.pkl": "26a9345843532296e9bd0dde11131101fb886902e96181a792dd5543493f11eb",
    "v3_models/shuffled_constrained.pkl": "0f3c3e80eca0c206ce16e81706183535d354550108b3ef23cf950dd29fa0a7b0",
    "v3_models/fully_connected.pkl": "e809cee770253a9b971c02560341060a8cbea8b770cd5cd26b60a840e216d1b5",
    "v3_data/measured_stams.pkl": "20e91dc425cd48efde9b680760aaf9620600d4e598363522820456d715a7a1ef",
    "v3_data/measured_corr.pkl": "ceb25e0ed35ed53d61f188842a4434673da96883d6c40491ea0a840d1d48bf44",
    "atlas.csv": "bb45477c58f1a6a920fb7a9dcf800bd1d0b2c0e347311fa6745eed6c923f49d7",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    INPUTS.mkdir(exist_ok=True)
    repo = INPUTS / "Creamer_LDS_2026"
    if not repo.exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", REPO_COMMIT], check=True)
    for rel, src in V3_FILES.items():
        out = INPUTS / rel
        if not out.exists():
            out.parent.mkdir(exist_ok=True)
            blob = subprocess.run(["git", "-C", str(repo), "show", f"{V3_COMMIT}:{src}"], check=True,
                                  capture_output=True).stdout
            out.write_bytes(blob)
    atlas = INPUTS / "atlas.csv"
    if not atlas.exists():
        urllib.request.urlretrieve(ATLAS_URL, atlas)
    bad = [rel for rel, h in HASHES.items() if sha256(INPUTS / rel) != h]
    if bad:
        sys.exit("hash mismatch: " + ", ".join(bad))
    print("inputs ok:", len(HASHES), "files checked")


if __name__ == "__main__":
    main()

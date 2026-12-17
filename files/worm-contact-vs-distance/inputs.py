"""Download the pinned inputs for Q-037 and check their SHA-256 (PROTOCOL.md, section 1).

Usage: python3 inputs.py
  -> inputs/Creamer_LDS_2026 (git clone at a pinned commit; measured STAMs and the model's connectome mask)
  -> inputs/atlas.csv        (Skuhersky et al. 2022 neuron-position atlas, as in Q-030)
  -> inputs/adjacency/adjacency_{l4,adult}.xml (Brittin et al. 2021 membrane contacts, Zenodo 4383277)
  -> inputs/funatlas.h5      (Randi et al. 2023 atlas from the wormneuroatlas 0.0.7.3 wheel)
  -> inputs/aconnectome/*.csv (synapse counts from the same wheel: Witvliet et al. 2021 datasets 7 and 8,
                               White et al. 1986 whole and L4; used by S8, PROTOCOL.md addendum)
Nothing from these is redistributed in our repository.
"""
import hashlib
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
REPO_URL = "https://github.com/Nondairy-Creamer/Creamer_LDS_2026"
REPO_COMMIT = "bba43302d50a4947804d98b01779856e648237cc"
ATLAS_URL = ("https://raw.githubusercontent.com/bluevex/elegans-atlas/"
             "65967d8abc38027ca69cdac18024052d168b8575/LowResAtlasWithHighResHeadsAndTails.csv")
ADJ_URL = "https://zenodo.org/api/records/4383277/files/adjacency.tar.bz2/content"
WNA_URL = ("https://files.pythonhosted.org/packages/b3/dc/634b2a009739f692bad83325e5c0f8fd5b1323ac1a9ce11df7d4c8ac40db/"
           "wormneuroatlas-0.0.7.3-py3-none-any.whl")

HASHES = {
    "Creamer_LDS_2026/models/connectome_constrained.pkl": "1d2dbb1966794b2e3108de2dfaaad099d1e1989fcc432d65c7f669f3610f302d",
    "Creamer_LDS_2026/data/measured_stams.pkl": "e6562954067ad5b84a2a33a434f92c5d21eece5ae56270bfd5d6fe5f8b17669a",
    "atlas.csv": "bb45477c58f1a6a920fb7a9dcf800bd1d0b2c0e347311fa6745eed6c923f49d7",
    "adjacency.tar.bz2": "06b19d6218e8d53b4b307140a3864a1051345cd1e3ba704b62703b704055935a",
    "wormneuroatlas-0.0.7.3-py3-none-any.whl": "166289031784c9565f6b9205e30dc718bafbc092db3b46f1aef73d93dc4d1325",
}


ACONN = ["witvliet_2020_7", "witvliet_2020_8", "white_1986_whole", "white_1986_L4"]  # S8 (PROTOCOL.md addendum)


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
    for name, url in [("atlas.csv", ATLAS_URL), ("adjacency.tar.bz2", ADJ_URL),
                      ("wormneuroatlas-0.0.7.3-py3-none-any.whl", WNA_URL)]:
        if not (INPUTS / name).exists():
            urllib.request.urlretrieve(url, INPUTS / name)
    bad = [rel for rel, h in HASHES.items() if sha256(INPUTS / rel) != h]
    if bad:
        sys.exit("hash mismatch: " + ", ".join(bad))
    if not (INPUTS / "adjacency" / "adjacency_adult.xml").exists():
        with tarfile.open(INPUTS / "adjacency.tar.bz2") as t:
            t.extractall(INPUTS, filter="data")
    if not (INPUTS / "funatlas.h5").exists():
        with zipfile.ZipFile(INPUTS / "wormneuroatlas-0.0.7.3-py3-none-any.whl") as z:
            (INPUTS / "funatlas.h5").write_bytes(z.read("wormneuroatlas/data/funatlas.h5"))
    (INPUTS / "aconnectome").mkdir(exist_ok=True)
    with zipfile.ZipFile(INPUTS / "wormneuroatlas-0.0.7.3-py3-none-any.whl") as z:
        for name in ACONN:
            out = INPUTS / "aconnectome" / f"{name}.csv"
            if not out.exists():
                out.write_bytes(z.read(f"wormneuroatlas/data/aconnectome_{name}.csv"))
    print("inputs ok:", len(HASHES), "files checked")


if __name__ == "__main__":
    main()

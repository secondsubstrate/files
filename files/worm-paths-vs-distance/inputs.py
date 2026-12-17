"""Download the pinned inputs for Q-077 and check their SHA-256 (PROTOCOL.md, section 1).

Usage: python3 inputs.py
  -> inputs/herm_full_edgelist.csv   Cook et al. 2019 adult hermaphrodite edge list (OpenWorm ConnectomeToolbox)
  -> inputs/randi_funconn_wildty.json, inputs/cells.json
                                     Randi et al. 2023 detected responses and cell table (funconn.princeton.edu API)
  -> inputs/exported_data.tar.gz     Randi et al. 2023 per-recording exports (OSF E2SYT), 523 MB;
     inputs/exported_data/           only *_labels.txt and *_stim_neurons.txt are extracted
  -> inputs/atlas.csv                Skuhersky et al. 2022 neuron-position atlas (as in Q-030)
  -> inputs/openworm_soma.csv        soma positions from the OpenWorm NeuroML cell files (derived, see below)
Nothing from these is redistributed in our repository.
"""
import hashlib
import re
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"

EDGELIST_URL = ("https://raw.githubusercontent.com/openworm/ConnectomeToolbox/"
                "ffe570268b7cffb9329cd009a1bb37d60db2d465/cect/data/herm_full_edgelist.csv")
FUNCONN_URL = "https://funconn.princeton.edu/api/download-connectivity?datasetId=randi_funconn_wildty"
CELLS_URL = "https://funconn.princeton.edu/api/cells"
OSF_URL = "https://osf.io/download/9mecf/"  # exported_data.tar.gz of OSF project E2SYT
ATLAS_URL = ("https://raw.githubusercontent.com/bluevex/elegans-atlas/"
             "65967d8abc38027ca69cdac18024052d168b8575/LowResAtlasWithHighResHeadsAndTails.csv")
NML_REPO = "https://github.com/openworm/CElegansNeuroML"
NML_COMMIT = "b36380a36d2a6dda0f03c946c433524b25ea2268"
NML_DIR = "CElegans/generatedNeuroML2"

HASHES = {
    # the first four hashes equal those in the preprint authors' data_manifest.sha256
    "herm_full_edgelist.csv": "142693f17556148d7f962835b18ac6dd5af18b7467eef61815ebc1dd5474c0ca",
    "randi_funconn_wildty.json": "c2b3668d17c378defad7cb6aba0c192e920aeb40bd4a734bbde2f84462eb0e1e",
    "cells.json": "377450f69955470aaeb6734ea5ac65d4062d281d67747e3487aab612107e2b10",
    "exported_data.tar.gz": "d6e7b3d93175b40b7ae17bde2182835e9c2144388142c522ee9be3832f6ce836",
    "atlas.csv": "bb45477c58f1a6a920fb7a9dcf800bd1d0b2c0e347311fa6745eed6c923f49d7",
    "openworm_soma.csv": "7251eb8b147e3f710e00b5400c77fa2d62c36219ceef7815a7100b606ee7448d",
}

SOMA_RE = re.compile(r'name="Seg0_soma_0">\s*<proximal x="([-\d.eE+]+)" y="([-\d.eE+]+)" z="([-\d.eE+]+)"')


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def soma_table(nml_dir):
    """CSV text 'name,x,y,z' (µm, NeuroML frame): proximal point of the soma segment of every cell file."""
    lines = []
    for f in sorted(Path(nml_dir).glob("*.cell.nml")):
        m = SOMA_RE.search(f.read_text())
        if m:
            lines.append(f"{f.name[:-len('.cell.nml')]},{m.group(1)},{m.group(2)},{m.group(3)}")
    return "\n".join(lines) + "\n"


def main():
    INPUTS.mkdir(exist_ok=True)
    for name, url in [("herm_full_edgelist.csv", EDGELIST_URL), ("randi_funconn_wildty.json", FUNCONN_URL),
                      ("cells.json", CELLS_URL), ("atlas.csv", ATLAS_URL), ("exported_data.tar.gz", OSF_URL)]:
        if not (INPUTS / name).exists():
            print("downloading", name)
            urllib.request.urlretrieve(url, INPUTS / name)
    if not (INPUTS / "openworm_soma.csv").exists():
        repo = INPUTS / "nml_repo"
        if not repo.exists():
            subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", NML_REPO, str(repo)],
                           check=True)
            subprocess.run(["git", "-C", str(repo), "sparse-checkout", "set", "--no-cone",
                            f"{NML_DIR}/*.cell.nml"], check=True)
        subprocess.run(["git", "-C", str(repo), "checkout", "-q", NML_COMMIT], check=True)
        (INPUTS / "openworm_soma.csv").write_text(soma_table(repo / NML_DIR))
    bad = [rel for rel, h in HASHES.items() if sha256(INPUTS / rel) != h]
    if bad:
        sys.exit("hash mismatch: " + ", ".join(bad))
    out = INPUTS / "exported_data"
    if not out.exists() or len(list(out.glob("*_labels.txt"))) != 113:
        with tarfile.open(INPUTS / "exported_data.tar.gz") as t:
            keep = [m for m in t.getmembers() if m.name.endswith(("_labels.txt", "_stim_neurons.txt"))]
            t.extractall(INPUTS, members=keep, filter="data")
    print("inputs ok:", len(HASHES), "files checked")


if __name__ == "__main__":
    main()

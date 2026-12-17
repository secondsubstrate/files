"""Download the pinned inputs for Q-075 and check their SHA-256 (PROTOCOL.md, section 1).

Usage: python3 inputs.py
  -> inputs/spont/{spont_data,spont_data_raw}/  two spontaneous-activity recordings of Randi et al. 2023, Fig. 6
                                                (OSF doi:10.17605/OSF.IO/E2SYT, files added there 2025-10-10)
  -> inputs/funatlas.h5, inputs/aconnectome_default.h5  from the wormneuroatlas 0.0.7.3 wheel (PyPI)
  -> inputs/atlas.csv        Skuhersky et al. 2022 neuron-position atlas, as in Q-030 and Q-037
Nothing from these is redistributed in our repository.
"""
import hashlib
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
URLS = {
    "spont_data_fig6.zip": "https://osf.io/download/36y7t/",
    "spont_data_fig6_raw.zip": "https://osf.io/download/h9dfg/",
    "atlas.csv": ("https://raw.githubusercontent.com/bluevex/elegans-atlas/"
                  "65967d8abc38027ca69cdac18024052d168b8575/LowResAtlasWithHighResHeadsAndTails.csv"),
    "wormneuroatlas-0.0.7.3-py3-none-any.whl":
        ("https://files.pythonhosted.org/packages/b3/dc/634b2a009739f692bad83325e5c0f8fd5b1323ac1a9ce11df7d4c8ac40db/"
         "wormneuroatlas-0.0.7.3-py3-none-any.whl"),
}
HASHES = {
    "spont_data_fig6.zip": "730dc2c6fd9a61754a7c109bf80f7cb8fd110fe11da633cc26f49b5b28510bbb",
    "spont_data_fig6_raw.zip": "3bee8f75f1c33629ebd3540ab63bf254c7ee087f8b417e9da2e450453194d26b",
    "atlas.csv": "bb45477c58f1a6a920fb7a9dcf800bd1d0b2c0e347311fa6745eed6c923f49d7",
    "wormneuroatlas-0.0.7.3-py3-none-any.whl": "166289031784c9565f6b9205e30dc718bafbc092db3b46f1aef73d93dc4d1325",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    INPUTS.mkdir(exist_ok=True)
    for name, url in URLS.items():
        if not (INPUTS / name).exists():
            req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
            with urllib.request.urlopen(req) as r:
                (INPUTS / name).write_bytes(r.read())
    bad = [name for name, h in HASHES.items() if sha256(INPUTS / name) != h]
    if bad:
        sys.exit("hash mismatch: " + ", ".join(bad))
    for name in ("spont_data_fig6.zip", "spont_data_fig6_raw.zip"):
        with zipfile.ZipFile(INPUTS / name) as z:
            for member in z.namelist():
                base = Path(member)
                if member.endswith(".txt") and not member.startswith("__MACOSX") and len(base.parts) == 2:
                    out = INPUTS / "spont" / base.parts[0] / base.name
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(z.read(member))
    with zipfile.ZipFile(INPUTS / "wormneuroatlas-0.0.7.3-py3-none-any.whl") as z:
        for name in ("funatlas.h5", "aconnectome_default.h5"):
            (INPUTS / name).write_bytes(z.read(f"wormneuroatlas/data/{name}"))
    print("inputs ok:", len(HASHES), "files checked")


if __name__ == "__main__":
    main()

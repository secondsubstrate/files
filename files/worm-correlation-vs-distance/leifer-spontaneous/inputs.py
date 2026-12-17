"""Download the pinned Leifer-lab spontaneous recordings for Q-084c (PROTOCOL.md section 1) and check SHA-256.
The other inputs are those of Q-084 and Q-084b (run their inputs.py first).

Usage: python3 inputs.py  -> inputs/spont/{spont_data,spont_data_raw}/{0,1}_{gcamp,labels}.txt
"""
import hashlib
import sys
import urllib.request
import zipfile
from pathlib import Path

INPUTS = Path(__file__).resolve().parent / "inputs"
FILES = {  # name: (url, size, sha256) — OSF doi:10.17605/OSF.IO/E2SYT, files added 2025-10-10 (as Q-075)
    "spont_data_fig6.zip": ("https://osf.io/download/36y7t/", 2402185,
                            "730dc2c6fd9a61754a7c109bf80f7cb8fd110fe11da633cc26f49b5b28510bbb"),
    "spont_data_fig6_raw.zip": ("https://osf.io/download/h9dfg/", 1114732,
                                "3bee8f75f1c33629ebd3540ab63bf254c7ee087f8b417e9da2e450453194d26b"),
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    INPUTS.mkdir(exist_ok=True)
    for name, (url, size, h) in FILES.items():
        p = INPUTS / name
        if not p.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "curl/8.7.1"})
            with urllib.request.urlopen(req, timeout=600) as r:
                p.write_bytes(r.read())
        if p.stat().st_size != size or sha256(p) != h:
            sys.exit(f"hash mismatch: {name}")
        with zipfile.ZipFile(p) as z:
            for m in z.namelist():
                parts = Path(m).parts
                if m.endswith(".txt") and not m.startswith("__MACOSX") and len(parts) == 2:
                    out = INPUTS / "spont" / parts[0] / parts[1]
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(z.read(m))
    print("inputs ok:", len(FILES), "files checked")


if __name__ == "__main__":
    main()

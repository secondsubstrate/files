"""Put downloaded copies of the six synapse tables where analysis.py looks for them.

Download the six .xls files of Zenodo record 10.5281/zenodo.6681172 into any folder, then run
    python3 place_data.py /path/to/that/folder
Each file is checked against the SHA-256 in data_files.csv and copied to the path given in the
last column of that table, under ~/second-substrate-kb/. Nothing is downloaded by this script.
"""
from __future__ import annotations

import csv
import hashlib
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB = Path.home() / "second-substrate-kb"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    source = Path(argv[1])
    bad = 0
    for row in csv.DictReader(open(HERE / "data_files.csv")):
        src = source / row["file"]
        if not src.is_file():
            print(f"missing   {src}")
            bad += 1
            continue
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        if digest != row["sha256"]:
            print(f"mismatch  {src}: sha256 {digest}, expected {row['sha256']}")
            bad += 1
            continue
        dest = KB / row["cache_path"].removeprefix("kb:")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            shutil.copyfile(src, dest)
        print(f"ok        {row['file']} -> {dest}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

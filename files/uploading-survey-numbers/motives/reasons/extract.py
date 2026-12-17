"""Q-107: build the blind coding sheet from the Thornton 2020 SPSS file.

Usage: python extract.py DATA.sav OUTDIR
Writes OUTDIR/coding_sheet.csv (row, text) and OUTDIR/key.csv (row, group).
Both stay outside the repository: they contain respondents' answer texts.
Prints only counts. Needs pyreadstat.
"""
import csv, hashlib, random, sys
from pathlib import Path

SHA256 = "332ab992c30a45a3200ac9d342b154119f30fb3ff6f4c87d54e2569c984bb227"
SEED = 20261212
KEEP = ["ResponseId", "Q6a", "Q6b"]


def main(path, outdir):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        sys.exit("hash mismatch")
    import pyreadstat
    df, meta = pyreadstat.read_sav(path, usecols=KEEP, apply_value_formats=True)
    rows = [(str(r.ResponseId), str(r.Q6a), (r.Q6b or "").strip()) for r in df.itertuples()]
    assert len(rows) == 82, len(rows)
    rows = [r for r in rows if r[2]]
    random.Random(SEED).shuffle(rows)
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "coding_sheet.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "text"])
        for i, r in enumerate(rows, 1):
            w.writerow([i, r[2]])
    with open(out / "key.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "group"])
        for i, r in enumerate(rows, 1):
            w.writerow([i, r[1]])
    groups = {}
    for r in rows:
        groups[r[1]] = groups.get(r[1], 0) + 1
    print("non-empty answers:", len(rows), "by group:", groups)
    for name in ("coding_sheet.csv", "key.csv"):
        print(name, hashlib.sha256((out / name).read_bytes()).hexdigest())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

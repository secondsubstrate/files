"""Check that every quotation in a Q-072 excerpts.csv is found verbatim in the saved copy it names.

  python3 check_excerpts.py [folder with excerpts.csv and texts/ ...]   (default: this folder)

Whitespace is collapsed on both sides; nothing else is normalised. Exit code 1 if a quotation is not found.
The saved copies are not published (they are other people's texts); without them the check reports that and passes.
"""
import csv, re, sys
from pathlib import Path

def norm(s): return re.sub(r"\s+", " ", s).strip()

def check(folder: Path) -> int:
    bad = 0
    rows = list(csv.DictReader(open(folder / "excerpts.csv", newline="", encoding="utf-8")))
    if not (folder / "texts").is_dir():
        print(f"{folder}: saved texts are not in this copy; {len(rows)} excerpts not checked"); return 0
    for r in rows:
        text = norm((folder / "texts" / r["file"]).read_text(encoding="utf-8"))
        for part in r["quote"].split(" [...] "):
            if norm(part) not in text:
                bad += 1; print(f"NOT FOUND {r['id']} in {r['file']}: {part[:80]}")
    print(f"{folder}: {len(rows)} excerpts, {bad} not found")
    return bad

if __name__ == "__main__":
    dirs = [Path(a) for a in sys.argv[1:]] or [Path(__file__).resolve().parent]
    sys.exit(1 if sum(check(d) for d in dirs) else 0)

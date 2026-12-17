#!/usr/bin/env python3
"""Q-064: search conference abstract volumes for first reports of connectome maps.

The rule is in ABSTRACT_SEARCH.md (committed before the search). This script only fetches, counts and cuts
passages; whether an abstract counts is decided by a reader and entered in data/build_inputs.py.

    python3 abstract_search.py fetch  CACHE [YEAR ...]   # download volumes, pdftotext -layout
    python3 abstract_search.py search CACHE [YEAR ...]   # counts -> abstract_search/log.csv, passages -> CACHE

Volumes are listed in abstract_search/volumes.tsv. Downloaded files are not kept in the repository (about
1 GB); their sizes and SHA-256 are written to abstract_search/files.csv. Standard library, curl and pdftotext.
"""
import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "abstract_search"
VOLUMES = OUT / "volumes.tsv"

# Names of maps (data/maps.csv). Short names: whole words, case-sensitive.
NAME_WORDS = {
    "FAFB": re.compile(r"\bFAFB\b"),
    "hemibrain": re.compile(r"hemibrain", re.I),
    "H01": re.compile(r"\bH01\b"),
    "MICrONS": re.compile(r"microns", re.I),
    "MANC": re.compile(r"\bMANC\b"),
    "FlyWire": re.compile(r"flywire", re.I),
    "male CNS": re.compile(r"(?<![A-Za-z])male\s*CNS", re.I),
    "BANC": re.compile(r"\bBANC\b"),
    "Fish Fire": re.compile(r"fish\s+fire", re.I),
    "FlyEM": re.compile(r"flyem", re.I),
}
# Deviation recorded in ABSTRACT_SEARCH.md: "microns" is also a unit of length, so passages are cut only for
# the project's spelling, or where "IARPA" precedes the word or "data", "program", "consortium", "explorer",
# "volume" or "project" follows it; the case-insensitive count stays in the log.
NAME_PASSAGE = dict(NAME_WORDS, MICrONS=re.compile(
    r"\bMICrONS\b|\bMICRONS\b|(?i:iarpa\s+microns|microns[\s-]+(?:data|program|consortium|explorer|volume|project))"))
OBJECT_WORDS = {
    "whole brain": re.compile(r"(whole|entire|full)[\s-]+brain", re.I),
    "central nervous system": re.compile(r"central\s+nervous\s+system", re.I),
    "nerve cord": re.compile(r"nerve\s+cord", re.I),
    "optic lobe": re.compile(r"optic\s+lobe", re.I),
    "cubic millimetre": re.compile(r"cubic\s+millimet|(?<![A-Za-z])mm\s?3\b|mm³", re.I),
    "zebrafish": re.compile(r"zebrafish", re.I),
}
METHOD = re.compile(r"connectom|wiring\s+diagram|electron\s+microscop|synaptic[\s-]+resolution|synapse[\s-]+resolution", re.I)
WINDOW = 20      # an object word counts if a method word is within 20 lines either side (a 40-line window)
CONTEXT = 30     # lines kept before and after a hit


def read_volumes():
    with open(VOLUMES, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


DASHES = str.maketrans({"\u2010": "-", "\u2011": "-", "\u00ad": "-", "\u00a0": " "})


def joined_lines(text):
    """Lines for matching. Each line gives a list of (string, own_length) variants: the line followed by the
    first words of the next lines (so that a term split by line breaks is still found), once with hyphens at
    line ends kept (whole-|brain -> whole-brain) and once with them removed (connec-|tome -> connectome).
    A match belongs to the line where it starts, so it must start before own_length. Non-breaking and soft
    hyphens count as hyphens, a non-breaking space as a space."""
    lines = [line.rstrip() for line in text.translate(DASHES).split("\n")]
    out = []
    for i, s in enumerate(lines):
        following = [x.strip() for x in lines[i + 1:i + 5] if x.strip()][:3]
        if not following:
            out.append([(s, len(s))])
            continue
        variants = []
        for keep in (True, False):
            cur, own_length = s, len(s)
            for nxt in following:
                words = " ".join(nxt.split()[:3])
                if cur.endswith("-"):
                    if cur is s and not keep:
                        own_length -= 1
                    cur = (cur if keep else cur[:-1]) + words
                else:
                    cur = cur + " " + words
                if len(nxt.split()) > 3:      # the borrowed words do not reach this line's end
                    break
            variants.append((cur, own_length))
        out.append(variants if variants[0] != variants[1] else variants[:1])
    return out


def own(pattern, joined, i):
    """True if a match on line i starts in the line's own text (not in the words borrowed from later lines)."""
    return any(m.start() < own_length for line, own_length in joined[i] for m in pattern.finditer(line))


def search_text(text):
    """Return (counts per word, sorted list of hit line numbers that get a passage)."""
    joined = joined_lines(text)
    n = len(joined)
    method_lines = [i for i in range(n) if own(METHOD, joined, i)]
    counts, hits = {}, set()
    for word, pat in NAME_WORDS.items():
        rows = [i for i in range(n) if own(pat, joined, i)]
        counts[word] = len(rows)
        hits.update(i for i in rows if own(NAME_PASSAGE[word], joined, i))
    counts["method words (connectom, wiring diagram, electron microscop, synaptic resolution)"] = len(method_lines)
    import bisect
    for word, pat in OBJECT_WORDS.items():
        rows = []
        for i in range(n):
            if not own(pat, joined, i):
                continue
            k = bisect.bisect_left(method_lines, i - WINDOW)
            if k < len(method_lines) and method_lines[k] <= i + WINDOW:
                rows.append(i)
        counts[word + " (with a method word within 20 lines)"] = len(rows)
        hits.update(rows)
    return counts, sorted(hits)


def passages(hit_lines, n_lines):
    """Merge hit ± CONTEXT lines into [start, end) ranges."""
    out = []
    for i in hit_lines:
        a, b = max(0, i - CONTEXT), min(n_lines, i + CONTEXT + 1)
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(p) for p in out]


def file_id(v):
    return re.sub(r"[^A-Za-z0-9]+", "_", f"{v['conference']}_{v['year']}_{v['url'].rsplit('/', 1)[-1]}").strip("_")


def selected(years):
    vols = read_volumes()
    return [v for v in vols if not years or v["year"] in years]


def fetch(cache, years):
    cache.mkdir(parents=True, exist_ok=True)
    rows = []
    for v in selected(years):
        pdf = cache / (file_id(v) + ".pdf")
        if not pdf.exists():
            subprocess.run(["curl", "-sSL", "-A", "Mozilla/5.0", "--retry", "3", "-o", str(pdf), v["url"]], check=True)
        data = pdf.read_bytes()
        if not data.startswith(b"%PDF"):
            raise SystemExit(f"not a PDF: {v['url']}")
        txt = pdf.with_suffix(".txt")
        if not txt.exists():
            subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], check=True)
        rows.append({"file": file_id(v), "url": v["url"], "bytes": len(data),
                     "sha256": hashlib.sha256(data).hexdigest(),
                     "text_lines": sum(1 for _ in open(txt, encoding="utf-8", errors="replace"))})
        print(rows[-1]["file"], rows[-1]["bytes"])
    merge_csv(OUT / "files.csv", rows, key="file")


def merge_csv(path, rows, key):
    """Rewrite path with rows replacing earlier rows that have the same key(s)."""
    keys = key if isinstance(key, tuple) else (key,)
    old = []
    if path.exists():
        with open(path, encoding="utf-8", newline="") as f:
            old = list(csv.DictReader(f))
    new_keys = {tuple(r[k] for k in keys) for r in rows}
    allrows = [r for r in old if tuple(r[k] for k in keys) not in new_keys] + rows
    allrows.sort(key=lambda r: tuple(str(r[k]) for k in keys))
    if not allrows:
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(allrows)


def search(cache, years):
    log = []
    for v in selected(years):
        fid = file_id(v)
        text = (cache / (fid + ".txt")).read_text(encoding="utf-8", errors="replace")
        counts, hits = search_text(text)
        lines = text.split("\n")
        ps = passages(hits, len(lines))
        with open(cache / (fid + ".passages.txt"), "w", encoding="utf-8") as f:
            for k, (a, b) in enumerate(ps, 1):
                f.write(f"\n===== PASSAGE {k} of {len(ps)} | {fid} | lines {a + 1}-{b} =====\n")
                f.write("\n".join(lines[a:b]) + "\n")
        for word, c in counts.items():
            log.append({"file": fid, "conference": v["conference"], "year": v["year"], "volume": v["volume_label"],
                        "word": word, "matching_lines": c, "passages_in_file": len(ps)})
        print(fid, "passages", len(ps), "passage lines", sum(b - a for a, b in ps))
    merge_csv(OUT / "log.csv", log, key=("file", "word"))


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("fetch", "search"):
        raise SystemExit(__doc__)
    {"fetch": fetch, "search": search}[sys.argv[1]](Path(sys.argv[2]), set(sys.argv[3:]))

"""Check that quoted evidence occurs in the saved source texts.

An evidence cell looks like:  r88: "verbatim words ... more verbatim words"; r77: "..."
(quotation marks inside a quoted passage are written as apostrophes)
Every double-quoted segment after a source id (r7, L3) must occur in sources/<id>.txt once whitespace, dashes and
quotation marks are normalised; " ... " inside a segment separates fragments that are checked one by one.
Text outside double quotes (for example a description of a table row) is not checked.
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
TRANS = str.maketrans({"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-",
                       "‘": "'", "’": "'", "“": '"', "”": '"', " ": " ", "ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff"})
_cache = {}


def norm(s):
    s = s.translate(TRANS)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\[ *\d+( *[-,] *\d+)* *\]", " ", s)       # numbered citations in running text
    s = re.sub(r"(\w)- ?(?=\w)", r"\1", s)                   # hyphens inside words (PDF line breaks split them differently)
    return re.sub(r"\s+", " ", s).replace(" ,", ",").replace(" .", ".").replace('"', "'").strip().lower()


def source(sid):
    if sid not in _cache:
        with open(os.path.join(HERE, "sources", sid + ".txt"), encoding="utf-8", errors="replace") as f:
            _cache[sid] = norm(f.read())
    return _cache[sid]


def segments(evidence):
    """Yield (source id, fragment) for every quoted fragment in an evidence cell.

    Quotation marks inside a quoted passage are written as apostrophes, so a double quote always opens or closes a passage.
    """
    sid = None
    for m in re.finditer(r'"([^"]*)"|\b([rL]\d+)\b', evidence):
        if m.group(2):
            sid = m.group(2)
        elif sid:
            for frag in re.split(r"\s*\.\.\.\s*", m.group(1)):
                if len(frag.strip()) >= 12:
                    yield sid, frag.strip()


def missing(evidence):
    return [(sid, frag) for sid, frag in segments(evidence) if norm(frag).strip("'") not in source(sid)]

"""Shared helpers: text normalisation and verbatim quote lookup in saved texts (texts/, sources/)."""
import os, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TRANS = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "−": "-",
                       "­": "", "‐": "-", "‑": "-", " ": " ", " ": " ", " ": " "})
OMIT = "[…]"


def norm(s):
    s = unicodedata.normalize("NFKC", s).translate(TRANS)  # NFKC also unfolds ligatures
    s = re.sub(r"[*_`#]", "", s)                            # markdown emphasis in saved pages
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)          # markdown links -> text
    s = re.sub(r"-\s*\n\s*", "-", s)                        # keep hyphen at PDF line breaks
    s = re.sub(r"\s+", " ", s).strip().lower()
    return re.sub(r"\s+([,.;:)])", r"\1", s)                # stray space before punctuation in stripped HTML


_cache = {}


def text(kind, ident):
    key = (kind, ident)
    if key not in _cache:
        p = os.path.join(HERE, kind, f"{ident}.txt")
        _cache[key] = norm(open(p, encoding="utf-8", errors="replace").read())
    return _cache[key]


def have(kind, ident):
    return os.path.exists(os.path.join(HERE, kind, f"{ident}.txt"))


def found(kind, ident, quote):
    """True if the quote occurs in the saved text after norm(). A quote may join passages of the same
    text with a marked omission "[…]"; then each part must occur, in order."""
    parts = [norm(p) for p in quote.split(OMIT)]
    if not all(parts):
        return False
    t, pos = text(kind, ident), 0
    for part in parts:
        i = t.find(part, pos)
        if i < 0:
            return False
        pos = i + len(part)
    return True

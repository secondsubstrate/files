"""Shared helpers: text normalisation and verbatim quote lookup in saved texts."""
import os, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TRANS = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-",
                       "−": "-", "­": "", "‐": "-", "‑": "-", " ": " ", " ": " ", " ": " "})


def norm(s):
    s = unicodedata.normalize("NFKC", s).translate(TRANS)  # NFKC also unfolds ligatures (ﬁ, ﬀ, ﬃ)
    s = re.sub(r"[*_`#]", "", s)  # markdown emphasis in saved pages
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)  # markdown links -> text
    return re.sub(r"\s+", " ", s).strip().lower()


def text_path(work_id):
    return os.path.join(HERE, "texts", f"{work_id}.txt")


_cache = {}


def text(work_id):
    if work_id not in _cache:
        _cache[work_id] = norm(open(text_path(work_id), encoding="utf-8", errors="replace").read())
    return _cache[work_id]


OMIT = "[…]"


def found(work_id, quote):
    """True if the quote occurs in the saved text after norm(); a quote may join passages of the
    same text with a marked omission "[…]", in which case each part must occur, in order."""
    parts = [norm(p) for p in quote.split(OMIT)]
    if not all(parts):
        return False
    t, pos = text(work_id), 0
    for part in parts:
        i = t.find(part, pos)
        if i < 0:
            return False
        pos = i + len(part)
    return True

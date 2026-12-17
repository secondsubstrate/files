"""Verbatim quote lookup in saved texts (texts/<ID>.txt) and in the essay snapshot.

Normalisation is that of Q-045 (whitespace, quote marks, dashes, ligatures, markdown), plus joining
words hyphenated at a line end, which the PDF text of X06 and X10 contains ("envi-\nsion").
A quotation may join passages of the same text with a marked omission "[…]".
"""
import importlib.util, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
# The Q-045 helper: next to this task in the project's working copy; in the published bundle, the copy q045_quotes.py.
_Q045 = os.path.join(HERE, "..", "q-045-right-to-leave-prior-work", "quotes.py")
if not os.path.exists(_Q045):
    _Q045 = os.path.join(HERE, "q045_quotes.py")
_spec = importlib.util.spec_from_file_location("q045_quotes", _Q045)
_q045 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_q045)
OMIT = _q045.OMIT


def norm(s):
    return _q045.norm(re.sub(r"(\w)-[ \t]*\n[ \t]*(\w)", r"\1\2", s))


_cache = {}


def text(source):
    """source: a work ID (X06 ...) or 'essay' (coding/essay_snapshot.md)."""
    if source not in _cache:
        path = (os.path.join(HERE, "coding", "essay_snapshot.md") if source == "essay"
                else os.path.join(HERE, "texts", f"{source}.txt"))
        _cache[source] = norm(open(path, encoding="utf-8", errors="replace").read())
    return _cache[source]


def found_in(haystack_norm, quote):
    parts = [norm(p) for p in quote.split(OMIT)]
    if not all(parts):
        return False
    pos = 0
    for part in parts:
        i = haystack_norm.find(part, pos)
        if i < 0:
            return False
        pos = i + len(part)
    return True


def found(source, quote):
    return found_in(text(source), quote)

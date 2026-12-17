"""Minimal reader of R .rda files (gzip, RDX2, XDR format 2), standard library only, data only (no R code is run).
Used by addendum_c.py for the post hoc diagnostic of gate G4 (data frames of the Barnes et al. 2022 R package).
Supports what data frames need: NULL, symbols, pairlists, character, logical, integer, double vectors, lists,
attributes and references."""
from __future__ import annotations

import gzip
import struct

NA_INT = -2147483648


class _R:
    def __init__(self, data: bytes):
        self.b, self.i, self.refs = data, 0, []

    def int(self):
        v = struct.unpack(">i", self.b[self.i:self.i + 4])[0]
        self.i += 4
        return v

    def read(self):
        flags = self.int()
        typ = flags & 0xFF
        has_attr = bool(flags & (1 << 9))
        has_tag = bool(flags & (1 << 10))
        if typ == 254:          # NILVALUE_SXP
            return None
        if typ == 242:          # EMPTYENV
            return None
        if typ == 255:          # REFSXP
            idx = flags >> 8
            if idx == 0:
                idx = self.int()
            return self.refs[idx - 1]
        if typ == 1:            # SYMSXP
            name = self.read()
            self.refs.append(name)
            return name
        if typ == 9:            # CHARSXP
            n = self.int()
            if n == -1:
                return None
            s = self.b[self.i:self.i + n].decode("utf-8", "replace")
            self.i += n
            return s
        if typ == 2:            # LISTSXP (pairlist)
            out = []
            while True:
                attr = self.read() if has_attr else None
                tag = self.read() if has_tag else None
                val = self.read()
                out.append((tag, val))
                nxt = self.int()
                t2 = nxt & 0xFF
                if t2 == 254:
                    return out
                if t2 != 2:
                    raise ValueError("unexpected pairlist tail")
                has_attr = bool(nxt & (1 << 9))
                has_tag = bool(nxt & (1 << 10))
        if typ in (10, 13):     # LGLSXP, INTSXP
            n = self.int()
            v = list(struct.unpack(f">{n}i", self.b[self.i:self.i + 4 * n]))
            self.i += 4 * n
            v = [None if x == NA_INT else x for x in v]
        elif typ == 14:         # REALSXP
            n = self.int()
            v = list(struct.unpack(f">{n}d", self.b[self.i:self.i + 8 * n]))
            self.i += 8 * n
        elif typ in (16, 19):   # STRSXP, VECSXP
            n = self.int()
            v = [self.read() for _ in range(n)]
        else:
            raise ValueError(f"SEXP type {typ} not supported")
        attrs = dict(self.read()) if has_attr else {}
        return RVec(v, attrs)


class RVec(list):
    def __init__(self, v, attrs):
        super().__init__(v)
        self.attrs = attrs


def read_rda(path) -> dict:
    data = gzip.decompress(open(path, "rb").read())
    if data[:5] != b"RDX2\n" or data[5:7] != b"X\n":
        raise ValueError("not an RDX2 XDR file")
    r = _R(data[7:])
    version = r.int()
    r.int()
    r.int()
    if version != 2:
        raise ValueError("only format version 2")
    return {tag: val for tag, val in r.read()}


def frame(vec: RVec) -> dict:
    """Data frame -> {column: list}; factors decoded to their levels."""
    names = vec.attrs["names"]
    out = {}
    for name, col in zip(names, vec):
        lv = col.attrs.get("levels") if isinstance(col, RVec) else None
        out[name] = [None if x is None else lv[x - 1] for x in col] if lv else list(col)
    return out

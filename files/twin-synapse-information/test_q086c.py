"""Known-answer tests for fly_data.py and addendum_c.py (Q-086c)."""
import io
import math
import pickle
import pickletools
import random
import struct
import unittest

import analysis as A
import addendum_c as C
import fly_data as F


def frame_pickle():
    """Hand-built pickle with the same layout as the authors' files (pandas 2 BlockManager by REDUCE)."""
    P = pickle
    out = io.BytesIO()
    w = out.write

    def glob(mod, name):
        w(P.SHORT_BINUNICODE + bytes([len(mod)]) + mod.encode())
        w(P.SHORT_BINUNICODE + bytes([len(name)]) + name.encode())
        w(P.STACK_GLOBAL)

    def s(x):
        b = x.encode()
        w(P.SHORT_BINUNICODE + bytes([len(b)]) + b)

    def array(code, shape, raw):
        glob("numpy.core.multiarray", "_reconstruct")
        glob("numpy", "ndarray")
        w(P.BININT1 + b"\x00" + P.TUPLE1 + P.SHORT_BINBYTES + b"\x01b" + P.TUPLE3 + P.REDUCE)
        w(P.MARK + P.BININT1 + b"\x01")
        for d in shape:
            w(P.BININT1 + bytes([d]))
        w(P.TUPLE2 if len(shape) == 2 else P.TUPLE1)
        glob("numpy", "dtype")
        s(code)
        w(P.NEWFALSE + P.NEWTRUE + P.TUPLE3 + P.REDUCE)
        w(P.MARK + P.BININT1 + b"\x03")
        s("<")
        w(P.NONE + P.NONE + P.NONE + P.BININT1 + b"\xff" + P.BININT1 + b"\xff" + P.BININT1 + b"\x00" + P.TUPLE + P.BUILD)
        w(P.NEWFALSE)
        w(P.BINBYTES + struct.pack("<I", len(raw)) + raw)
        w(P.TUPLE + P.BUILD)

    w(P.PROTO + b"\x04")
    glob("pandas.core.frame", "DataFrame")
    w(P.EMPTY_TUPLE + P.NEWOBJ + P.EMPTY_DICT + P.MARK)
    s("_mgr")
    glob("pandas.core.internals.managers", "BlockManager")
    w(P.MARK)
    # block 1: ints, columns 0 and 2 (rows: 2 columns x 3 values)
    glob("pandas._libs.internals", "_unpickle_block")
    array("i8", (2, 3), struct.pack("<6q", 1, 2, 3, 7, 8, 9))
    glob("builtins", "slice")
    w(P.BININT1 + b"\x00" + P.BININT1 + b"\x03" + P.BININT1 + b"\x02" + P.TUPLE3 + P.REDUCE)
    w(P.BININT1 + b"\x02" + P.TUPLE3 + P.REDUCE)
    # block 2: floats, column 1
    glob("pandas._libs.internals", "_unpickle_block")
    array("f8", (1, 3), struct.pack("<3d", 0.5, 1.5, 2.5))
    glob("builtins", "slice")
    w(P.BININT1 + b"\x01" + P.BININT1 + b"\x02" + P.BININT1 + b"\x01" + P.TUPLE3 + P.REDUCE)
    w(P.BININT1 + b"\x02" + P.TUPLE3 + P.REDUCE)
    w(P.TUPLE)
    # axes: columns (object Index) and row index
    w(P.MARK)
    glob("pandas.core.indexes.base", "_new_Index")
    glob("pandas.core.indexes.base", "Index")
    w(P.EMPTY_DICT + P.MARK)
    s("data")
    glob("numpy.core.multiarray", "_reconstruct")
    glob("numpy", "ndarray")
    w(P.BININT1 + b"\x00" + P.TUPLE1 + P.SHORT_BINBYTES + b"\x01b" + P.TUPLE3 + P.REDUCE)
    w(P.MARK + P.BININT1 + b"\x01" + P.BININT1 + b"\x03" + P.TUPLE1)
    glob("numpy", "dtype")
    s("O8")
    w(P.NEWFALSE + P.NEWTRUE + P.TUPLE3 + P.REDUCE)
    w(P.MARK + P.BININT1 + b"\x03")
    s("|")
    w(P.NONE + P.NONE + P.NONE + P.BININT1 + b"\xff" + P.BININT1 + b"\xff" + P.BININT1 + b"\x3f" + P.TUPLE + P.BUILD)
    w(P.NEWFALSE + P.EMPTY_LIST + P.MARK)
    s("a"); s("area"); s("c")
    w(P.APPENDS + P.TUPLE + P.BUILD)
    s("name"); w(P.NONE)
    w(P.SETITEMS + P.TUPLE2 + P.REDUCE)
    glob("pandas.core.indexes.base", "_new_Index")
    glob("pandas.core.indexes.base", "Index")
    w(P.EMPTY_DICT + P.MARK)
    s("data")
    array("i8", (3,), struct.pack("<3q", 0, 0, 0))
    s("name"); w(P.NONE)
    w(P.SETITEMS + P.TUPLE2 + P.REDUCE)
    w(P.LIST + P.TUPLE2 + P.REDUCE)
    w(P.SETITEMS + P.BUILD + P.STOP)
    return out.getvalue()


class TestFlyData(unittest.TestCase):
    def test_hand_frame(self):
        raw = frame_pickle()
        list(pickletools.genops(raw))  # well formed
        cols = F.frame_columns(raw)
        self.assertEqual(list(cols), ["a", "area", "c"])
        self.assertEqual(cols["a"], [1, 2, 3])
        self.assertEqual(cols["c"], [7, 8, 9])
        self.assertEqual(cols["area"], [0.5, 1.5, 2.5])

    def test_refuses_foreign_global(self):
        raw = pickle.dumps(print)  # builtins.print
        with self.assertRaises(pickle.UnpicklingError):
            F.SafeFrameUnpickler(io.BytesIO(raw)).load()
        evil = b"\x80\x04\x8c\x02os\x8c\x06system\x93\x8c\x04true\x85R."
        with self.assertRaises(pickle.UnpicklingError):
            F.SafeFrameUnpickler(io.BytesIO(evil)).load()


class TestAddendumC(unittest.TestCase):
    def test_cluster_sums_equal_sym_r(self):
        rng = random.Random(5)
        a = [rng.gauss(0, 1) for _ in range(40)]
        b = [x * 0.5 + rng.gauss(0, 1) for x in a]
        clusters = [list(range(i, min(i + 3, 40))) for i in range(0, 40, 3)]
        sums = C.cluster_sums(a, b, clusters)
        self.assertAlmostEqual(C.sym_r_from_sums(sums), A.sym_r(a, b), places=12)
        pick = [clusters[i] for i in (0, 0, 3, 5, 5, 5, 7)]
        idx = [i for c in pick for i in c]
        sub = [sums[i] for i in (0, 0, 3, 5, 5, 5, 7)]
        self.assertAlmostEqual(C.sym_r_from_sums(sub), A.sym_r([a[i] for i in idx], [b[i] for i in idx]), places=12)

    def test_merge(self):
        rows = [{"p": 1, "q": 2, "c": 10, "x": 1.0}, {"p": 1, "q": 2, "c": 10, "x": 2.0},
                {"p": 1, "q": 3, "c": 10, "x": 4.0}]
        m = C.merge_synapses(rows, "p", "q", "c", "x")
        self.assertEqual(sorted((s["post"], s["area"], s["n_rows"]) for s in m), [(2, 3.0, 2), (3, 4.0, 1)])
        with self.assertRaises(ValueError):
            C.merge_synapses(rows + [{"p": 9, "q": 2, "c": 10, "x": 1.0}], "p", "q", "c", "x")

    def test_pairs_by(self):
        syns = [{"g": 1, "k": 1}, {"g": 1, "k": 2}, {"g": 1, "k": 1}, {"g": 2, "k": 1}]
        pairs, cl = C.pairs_by(syns, lambda s: s["g"], lambda a, b: a["k"] != b["k"])
        self.assertEqual(sorted(pairs), [(0, 1), (1, 2)])
        self.assertEqual(len(cl), 1)

    def test_weighted_ls(self):
        xs = [1.0, 2.0, 3.0, 4.0]
        ys = [2.0, 4.1, 5.9, 8.2]
        ws = [1 / x for x in xs]
        slope, icpt, r2 = C.weighted_ls(xs, ys, ws)
        # hand computation
        sw = sum(ws); mx = sum(w * x for w, x in zip(ws, xs)) / sw; my = sum(w * y for w, y in zip(ws, ys)) / sw
        b = sum(w * (x - mx) * (y - my) for w, x, y in zip(ws, xs, ys)) / sum(w * (x - mx) ** 2 for w, x in zip(ws, xs))
        self.assertAlmostEqual(slope, b, places=12)
        self.assertAlmostEqual(icpt, my - b * mx, places=12)
        self.assertTrue(0.99 < r2 < 1)
        self.assertAlmostEqual(C.weighted_ls([1, 2, 3], [2, 4, 6], [1, 1, 1])[2], 1.0, places=12)

    def test_pearson_p(self):
        # t = 2.0 with 10 df: two-sided p = 0.07338803 (t tables)
        r = 2.0 / math.sqrt(2.0 ** 2 + 10)
        self.assertAlmostEqual(C.pearson_p(r, 12), 0.0733880347, places=6)
        self.assertAlmostEqual(C.pearson_p(0.0, 30), 1.0, places=9)

    def test_navis_pieces(self):
        # tree: 1 root; 1-2-3 ; 3 branches to 4-5 and 6 ; 4 branches? no. Node table order as listed.
        nodes = [(1, None), (2, 1), (3, 2), (4, 3), (5, 4), (6, 3), (7, 6), (8, 6)]
        # parents with >1 children: 3 (children 4, 6) and 6 (children 7, 8); cuts in table order: 4, 6, 7, 8
        links = [(t, 100 + t) for t, _ in nodes]
        pieces = C.navis_pieces(nodes, links)
        nodesets = [p[1] for p in pieces]
        # navis: cut 4 -> [ {4,5}, {1,2,3,6,7,8,4} ]; cut 6 in second -> [{4,5},{6,7,8},{1,2,3,4,6}];
        # cut 7 (in {6,7,8}) -> [{4,5},{7},{6,8,7},{1,2,3,4,6}]; cut 8 (first containing 8: {6,8,7}) ->
        # [{4,5},{7},{8},{6,7,8},{1,2,3,4,6}]
        self.assertEqual(nodesets, [{4, 5}, {7}, {8}, {6, 7, 8}, {1, 2, 3, 4, 6}])

    def test_words(self):
        row = {"I_G_ci": [0.0, 0.05]}
        self.assertEqual(C.words_wc1(row, 0.0593), "in the fly larva twins share almost nothing")
        self.assertEqual(C.words_wc1({"I_G_ci": [0.0, 0.07]}, 0.0593), "the fly data do not tell it apart from cortex")


if __name__ == "__main__":
    unittest.main()


class TestRda(unittest.TestCase):
    def test_xdr_frame(self):
        import gzip, os, tempfile
        import rda_read
        def i(v): return struct.pack(">i", v)
        def chars(s): return i(9 | (1 << 15) if False else 9) + i(len(s)) + s.encode()
        # data frame list(a = c(1L, 2L), b = c(0.5, 1.5)) with names attribute
        body = i(19 | (1 << 9)) + i(2)
        body += i(13) + i(2) + i(1) + i(2)
        body += i(14) + i(2) + struct.pack(">2d", 0.5, 1.5)
        body += i(2 | (1 << 10)) + i(1) + chars("names") + i(16) + i(2) + chars("a") + chars("b") + i(254)
        top = i(2 | (1 << 10)) + i(1) + chars("df") + body + i(254)
        raw = b"RDX2\nX\n" + i(2) + i(0) + i(0) + top
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "x.rda")
            open(p, "wb").write(gzip.compress(raw))
            d = rda_read.read_rda(p)
        self.assertEqual(rda_read.frame(d["df"]), {"a": [1, 2], "b": [0.5, 1.5]})

"""Tests of Q-083c on toy data. Run: python3 -m unittest test_q083c"""

import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "q-083b-shiu-screen-overlap"))

import overlap  # noqa: E402
import signed  # noqa: E402
import signs  # noqa: E402

M = (900, 901)


def toy():
    rows = [
        (1, 900, 0.0, 0.0, 0.0),    # neuron 1 -> MN9 (direct)
        (1, 500, 0.5, 0.0, 0.0),    # neuron 1, 0.5 µm from its direct synapse: excluded at 1 µm
        (1, 501, 3.0, 0.0, 0.0),    # neuron 1, 3 µm from the reference at the origin
        (2, 502, 2.0, 0.0, 0.0),    # neuron 2 (same type), 2 µm from the origin; excluded? 2 > 1: kept
        (2, 503, 30.0, 0.0, 0.0),   # neuron 2, far
        (7, 901, 0.0, 0.0, 0.0),    # other neuron -> MN9: reference point
    ]
    a = np.array(rows, dtype=float)
    return {"pre": a[:, 0].astype(np.int64), "post": a[:, 1].astype(np.int64),
            "conn": np.zeros(len(a), dtype=np.int64), "xyz": a[:, 2:5]}


class TestSigned(unittest.TestCase):
    def setUp(self):
        self.d = toy()
        self.ref = overlap.mn9_reference(self.d, M, exclude_pre={1, 2})

    def test_signed_frac(self):
        s = signed.signed_scores(self.d, {1: 1, 2: -1}, M, self.ref, (5.0,), 5.0, 1.0)
        # sites: n1 -> (3,0,0) [0.5 excluded]; n2 -> (2,0,0), (30,0,0); near within 5: n1 one, n2 one
        self.assertEqual(s["n_sites"], 3)
        self.assertAlmostEqual(s["S_frac_5"], (1 - 1) / 3)
        self.assertEqual(s["S_count_5"], 0.0)
        s = signed.signed_scores(self.d, {1: -1, 2: -1}, M, self.ref, (5.0,), 5.0, 1.0)
        self.assertAlmostEqual(s["S_frac_5"], -2 / 3)
        self.assertEqual((s["n_sites_neg"], s["n_sites_pos"]), (3, 0))

    def test_all_positive_equals_unsigned(self):
        s = signed.signed_scores(self.d, {1: 1, 2: 1}, M, self.ref, (5.0,), 5.0, 1.0)
        o = overlap.scores(overlap.type_sites(self.d, {1, 2}, M, exclude_um=1.0)["sites"], self.ref, (5.0,), 5.0)
        self.assertAlmostEqual(s["S_frac_5"], o["frac_5"])
        self.assertAlmostEqual(s["S_gauss_5"], o["gauss_5"])

    def test_zero_sign_counts_in_denominator(self):
        s = signed.signed_scores(self.d, {1: 0, 2: 1}, M, self.ref, (5.0,), 5.0, 1.0)
        self.assertAlmostEqual(s["S_frac_5"], 1 / 3)
        self.assertEqual(s["n_sites_zero"], 1)

    def test_empty_type(self):
        s = signed.signed_scores(self.d, {99: 1}, M, self.ref, (5.0,), 5.0, 1.0)
        self.assertEqual(s["S_frac_5"], 0.0)

    def test_neuron_signs_783(self):
        m = {10: 100, 11: 100, 12: 101, 13: 102}
        out = signed.neuron_signs_783([10, 11, 12, 13], m, {10: 1, 11: -1, 12: -1, 13: None})
        self.assertEqual(out, {100: 0, 101: -1, 102: 0})
        self.assertEqual(signed.neuron_signs_783([10, 11], m, {10: 1, 11: 1}), {100: 1})

    def test_nt_sign(self):
        self.assertEqual(signs.nt_sign("gaba"), -1)
        self.assertEqual(signs.nt_sign("Glutamate"), -1)
        self.assertEqual(signs.nt_sign("acetylcholine"), 1)
        self.assertEqual(signs.nt_sign("serotonin"), 1)
        self.assertIsNone(signs.nt_sign(""))


class TestRules(unittest.TestCase):
    def setUp(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("q083c_analysis", HERE / "analysis.py")
        self.a = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.a)  # this folder's analysis.py, not Q-083b's

    def b(self, ap, auc):
        return {"dAP_ci": ap, "dAUROC_ci": auc}

    def test_hypothesis(self):
        self.assertEqual(self.a.hypothesis(self.b((0.01, 0.3), (-1, 1)))[0], "supported")
        self.assertEqual(self.a.hypothesis(self.b((-0.3, -0.01), (-1, 1)))[0], "contradicted")
        self.assertEqual(self.a.hypothesis(self.b((-0.1, 0.3), (-1, 1)))[0], "not_shown")

    def test_verdict(self):
        self.assertEqual(self.a.verdict(self.b((-0.2, 0.05), (-0.1, 0.09)), self.b((0, 0), (0.1, 0.3)))[0], 1)
        self.assertEqual(self.a.verdict(self.b((0.1, 0.5), (0.01, 0.4)), self.b((0, 0), (-0.1, 0.1)))[0], 2)
        self.assertEqual(self.a.verdict(self.b((-0.1, 0.5), (0.01, 0.4)), self.b((0, 0), (0.02, 0.3)))[0], 3)
        self.assertEqual(self.a.verdict(self.b((-0.1, 0.5), (0.01, 0.4)), self.b((0, 0), (-0.02, 0.3)))[0], 4)


if __name__ == "__main__":
    unittest.main()

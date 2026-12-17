"""Tests of Q-083b on toy data (no real synapses). Run: python3 -m unittest test_q083b"""

import csv
import gzip
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ids  # noqa: E402
import overlap  # noqa: E402

M = (900, 901)  # toy MN9


def toy():
    # columns: pre, post, conn, x, y, z (µm here; load_subset converts nm -> µm, tested separately)
    rows = [
        (1, 900, 11, 0.0, 0.0, 0.0),    # type A -> MN9 (direct)
        (1, 500, 11, 0.0, 0.0, 0.0),    # same presynaptic point, other partner: excluded with the direct one
        (1, 501, 12, 1.0, 0.0, 0.0),    # type A, 1 µm from the direct site: kept at 0.5 µm, dropped at 2 µm
        (1, 502, 13, 20.0, 0.0, 0.0),   # type A, far from everything
        (2, 503, 14, 3.0, 0.0, 0.0),    # type B, 3 µm from the MN9 input of neuron 7
        (2, 504, 0, 3.0, 0.0, 0.0),     # type B, same point, no connector: one site
        (7, 901, 15, 0.0, 0.0, 0.0),    # other neuron -> MN9 (reference point at the origin)
        (8, 900, 16, 50.0, 0.0, 0.0),   # other neuron -> MN9 (reference point far away)
    ]
    a = np.array(rows, dtype=float)
    return {"pre": a[:, 0].astype(np.int64), "post": a[:, 1].astype(np.int64), "conn": a[:, 2].astype(np.int64),
            "xyz": a[:, 3:6]}


class TestExactIds(unittest.TestCase):
    """independent check 2026-12-09: 17-digit supervoxel IDs must not pass through a float."""

    def test_int_exact(self):
        self.assertEqual(ids._int("78112261444987077"), 78112261444987077)
        self.assertEqual(ids._int("78112261444987077.0"), 78112261444987077)
        self.assertNotEqual(int(float("78112261444987077")), 78112261444987077)  # the old bug
        self.assertEqual(ids._int("2453924.0"), 2453924)
        self.assertIsNone(ids._int(""))
        with self.assertRaises(ValueError):
            ids._int("1.5")


class TestOverlap(unittest.TestCase):
    def test_direct_and_nearby_excluded(self):
        s = overlap.type_sites(toy(), {1}, M, exclude_um=0.5)
        self.assertEqual(s["n_links"], 4)
        self.assertEqual(s["n_direct_links"], 1)
        self.assertEqual(s["n_sites_before"], 3)  # (0,0,0) via the link to 500, (1,0,0), (20,0,0)
        np.testing.assert_allclose(sorted(s["sites"][:, 0]), [1.0, 20.0])

    def test_wider_exclusion(self):
        s = overlap.type_sites(toy(), {1}, M, exclude_um=2.0)
        np.testing.assert_allclose(s["sites"][:, 0], [20.0])

    def test_no_exclusion_radius(self):
        s = overlap.type_sites(toy(), {1}, M, exclude_um=None)
        np.testing.assert_allclose(sorted(s["sites"][:, 0]), [0.0, 1.0, 20.0])

    def test_unique_sites(self):
        s = overlap.type_sites(toy(), {2}, M)
        self.assertEqual(s["n_sites"], 1)
        self.assertEqual(s["n_direct_links"], 0)

    def test_reference_leaves_type_out(self):
        ref_all = overlap.mn9_reference(toy(), M)
        self.assertEqual(len(ref_all), 2)  # (0,0,0) from neurons 1 and 7 is one point; (50,0,0)
        ref = overlap.mn9_reference(toy(), M, exclude_pre={7})
        np.testing.assert_allclose(sorted(ref[:, 0]), [0.0, 50.0])  # neuron 1 still gives the origin
        ref = overlap.mn9_reference(toy(), M, exclude_pre={7, 1})
        np.testing.assert_allclose(ref[:, 0], [50.0])

    def test_scores(self):
        d = toy()
        ref = overlap.mn9_reference(d, M, exclude_pre={2})
        s = overlap.scores(overlap.type_sites(d, {2}, M)["sites"], ref, (2.0, 5.0), sigma=5.0)
        self.assertEqual(s["frac_2"], 0.0)
        self.assertEqual(s["frac_5"], 1.0)
        self.assertEqual(s["count_5"], 1.0)
        expect = (np.exp(-9 / 100) + np.exp(-47 ** 2 / 100)) / 2
        self.assertAlmostEqual(s["gauss_5"], expect, places=12)
        self.assertAlmostEqual(s["median_nearest_um"], 3.0)

    def test_scores_type_a(self):
        d = toy()
        ref = overlap.mn9_reference(d, M, exclude_pre={1})  # origin from neuron 7, and 50
        s = overlap.scores(overlap.type_sites(d, {1}, M, exclude_um=0.5)["sites"], ref, (2.0, 5.0, 10.0), sigma=5.0)
        self.assertEqual(s["frac_2"], 0.5)   # site at 1 µm yes, site at 20 µm no
        self.assertEqual(s["frac_10"], 0.5)

    def test_empty(self):
        s = overlap.scores(np.zeros((0, 3)), np.zeros((1, 3)), (5.0,), sigma=5.0)
        self.assertEqual(s["frac_5"], 0.0)
        self.assertEqual(s["gauss_5"], 0.0)
        dmin, g = overlap.nearest_and_gauss(np.zeros((2, 3)), np.zeros((0, 3)), 5.0)
        self.assertTrue(np.all(np.isinf(dmin)))

    def test_chunking_matches_direct(self):
        rng = np.random.default_rng(1)
        p, q = rng.normal(size=(1100, 3)) * 10, rng.normal(size=(37, 3)) * 10
        d1, g1 = overlap.nearest_and_gauss(p, q, 5.0, chunk=7)
        d2 = np.sqrt(((p[:, None] - q[None]) ** 2).sum(2))
        np.testing.assert_allclose(d1, d2.min(1))
        np.testing.assert_allclose(g1, np.exp(-d2 ** 2 / 100).mean(1))

    def test_load_subset_nm_to_um(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "s.csv.gz"
            with gzip.open(p, "wt", newline="") as f:
                w = csv.writer(f)
                w.writerow(["pre", "post", "connector_id", "x", "y", "z"])
                w.writerow(["720575940600000001", "720575940600000002", "5", "1000", "2000", "40"])
                w.writerow(["720575940600000003", "720575940600000002", "", "0", "0", "0"])
            d = overlap.load_subset(p)
            np.testing.assert_allclose(d["xyz"][0], [1.0, 2.0, 0.04])
            self.assertEqual(d["pre"][0], 720575940600000001)
            self.assertEqual(d["conn"][1], 0)


class TestIds(unittest.TestCase):
    def test_map(self):
        sv630 = {10: 100, 11: 101, 12: 102}
        nuc630 = {12: 7}
        m, how, missing = ids.map_630_to_783([10, 11, 12, 13], sv630, {100: 20, 101: 11}, nuc630, {7: 22})
        self.assertEqual(m, {10: 20, 11: 11, 12: 22})
        self.assertEqual(how[12], "nucleus")
        self.assertEqual(missing, [13])


class TestVerdict(unittest.TestCase):
    def setUp(self):
        import analysis
        self.v = analysis.verdict

    def b(self, ap, auc):
        return {"dAP_ci": ap, "dAUROC_ci": auc}

    def test_rules(self):
        self.assertEqual(self.v(self.b((-0.2, 0.05), (-0.1, 0.09)), self.b((0, 0), (0.1, 0.3)))[0], 1)
        self.assertEqual(self.v(self.b((0.1, 0.5), (0.01, 0.4)), self.b((0, 0), (-0.1, 0.1)))[0], 2)
        self.assertEqual(self.v(self.b((-0.1, 0.5), (0.01, 0.4)), self.b((0, 0), (0.02, 0.3)))[0], 3)
        self.assertEqual(self.v(self.b((-0.1, 0.5), (0.01, 0.4)), self.b((0, 0), (-0.02, 0.3)))[0], 4)


if __name__ == "__main__":
    unittest.main()

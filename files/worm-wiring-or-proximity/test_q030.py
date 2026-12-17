"""Tests for stats.py (synthetic data; no downloads). Run: python3 -m unittest test_q030"""
import unittest

import numpy as np

import stats as st


class TestPearson(unittest.TestCase):
    def test_matches_numpy_and_ignores_nan(self):
        rng = np.random.default_rng(0)
        x, y = rng.normal(size=50), rng.normal(size=50)
        self.assertAlmostEqual(st.pearson(x, y), np.corrcoef(x, y)[0, 1], places=12)
        x2, y2 = np.append(x, np.nan), np.append(y, 3.0)
        self.assertAlmostEqual(st.pearson(x2, y2), np.corrcoef(x, y)[0, 1], places=12)

    def test_degenerate(self):
        self.assertTrue(np.isnan(st.pearson([1, 1, 1], [1, 2, 3])))
        self.assertTrue(np.isnan(st.pearson([1, 2], [1, 2])))

    def test_sums_formula_equals_pearson(self):
        rng = np.random.default_rng(1)
        x, y = rng.normal(size=40), rng.normal(size=40)
        r = st._r_from_sums(40, x.sum(), y.sum(), (x * x).sum(), (y * y).sum(), (x * y).sum())
        self.assertAlmostEqual(r, st.pearson(x, y), places=10)


class TestGeometryAndClasses(unittest.TestCase):
    def test_distance_and_bins(self):
        d = st.distance_matrix([[0, 0, 0], [3, 4, 0], [0, 0, 20]])
        self.assertAlmostEqual(d[0, 1], 5.0)
        self.assertEqual(list(st.bin_index(np.array([0, 9.99, 10, 14.9, 15, 24.9, 25, 39.9, 40, 1e3, np.nan]))),
                         [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, -1])

    def test_wiring_classes(self):
        # 0 -> 1 -> 2 ; mask[i, j] means j -> i
        m = np.zeros((4, 4), bool)
        m[1, 0] = m[2, 1] = True
        c = st.wiring_classes(m)
        self.assertEqual(c[1, 0], 0)   # direct
        self.assertEqual(c[2, 0], 1)   # two-step
        self.assertEqual(c[3, 0], 2)   # none
        self.assertEqual(c[0, 0], -1)


class TestBootstrap(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(2)
        self.n = 60
        self.target = rng.normal(size=(self.n, self.n))
        self.good = self.target + rng.normal(scale=1.0, size=(self.n, self.n))
        self.bad = rng.normal(size=(self.n, self.n))
        self.sub = ~np.eye(self.n, dtype=bool)

    def test_clear_difference_detected(self):
        est, lo, hi, ra, rb, npairs, ncl = st.cluster_bootstrap_diff(self.good, self.bad, self.target, self.sub,
                                                                    n_boot=300)
        self.assertGreater(lo, 0.5)
        self.assertLessEqual(lo, est)
        self.assertLessEqual(est, hi)
        self.assertEqual(npairs, self.n * (self.n - 1))
        self.assertEqual(ncl, self.n)

    def test_no_difference_interval_contains_zero(self):
        est, lo, hi, *_ = st.cluster_bootstrap_diff(self.bad, self.bad.T, self.target, self.sub, n_boot=300)
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)

    def test_subset_respected(self):
        sub = self.sub.copy()
        sub[:, 10:] = False
        *_, npairs, ncl = st.cluster_bootstrap_diff(self.good, self.bad, self.target, sub, n_boot=50)
        self.assertEqual(ncl, 10)
        self.assertEqual(npairs, 10 * (self.n - 1))

    def test_r_bootstrap(self):
        r, lo, hi = st.cluster_bootstrap_r(self.good, self.target, self.sub, n_boot=200)
        self.assertTrue(lo < r < hi)


class TestVerdict(unittest.TestCase):
    def test_rules(self):
        near_pos = (0.2, 0.1, 0.3)
        self.assertEqual(st.verdict(near_pos, (0.0, -0.03, 0.04)), "supported")
        self.assertEqual(st.verdict(near_pos, (0.1, 0.05, 0.15)), "refuted")
        self.assertTrue(st.verdict(near_pos, (0.02, 0.005, 0.04)).startswith("refuted (small"))
        self.assertTrue(st.verdict(near_pos, (0.0, -0.15, 0.15)).startswith("kill-c"))
        self.assertEqual(st.verdict((0.05, -0.01, 0.1), (0.0, -0.03, 0.04)), "inconclusive")


class TestEdgeSwap(unittest.TestCase):
    def test_preserves_degrees_and_distance_histogram(self):
        rng = np.random.default_rng(3)
        n = 40
        pos = rng.uniform(0, 60, size=(n, 3))
        dist = st.distance_matrix(pos)
        mask = (rng.uniform(size=(n, n)) < np.exp(-dist / 15)) & ~np.eye(n, dtype=bool)
        new = st.edge_swap_distance_preserving(mask, dist, n_attempts_per_edge=5, seed=1)
        self.assertTrue((new.sum(0) == mask.sum(0)).all())
        self.assertTrue((new.sum(1) == mask.sum(1)).all())
        b = st.bin_index(dist)
        self.assertEqual(np.bincount(b[mask], minlength=5).tolist(), np.bincount(b[new], minlength=5).tolist())
        self.assertFalse(np.diag(new).any())
        self.assertGreater((new != mask).sum(), 0)


if __name__ == "__main__":
    unittest.main()

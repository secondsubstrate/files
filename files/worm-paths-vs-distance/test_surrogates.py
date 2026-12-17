"""Tests of the surrogate connectomes (Addendum A) on toy graphs. python3 -m unittest test_surrogates"""
import unittest

import numpy as np

import surrogates as sg
import surrogate_analysis as sa


def toy(n=40, p=0.15, seed=0, missing=(0,)):
    rng = np.random.default_rng(seed)
    A = (rng.random((n, n)) < p) * rng.integers(1, 9, (n, n)).astype(float)
    pos = rng.random((n, 3)) * 100
    for m in missing:
        pos[m] = np.nan
    return A, pos


class Bands(unittest.TestCase):
    def test_equal_counts_and_fixed_cells(self):
        A, pos = toy()
        B = sg.band_matrix(pos, 5)
        self.assertTrue((np.diag(B) == -1).all())
        self.assertTrue((B[0] == -1).all() and (B[:, 0] == -1).all())
        counts = np.bincount(B[B >= 0])
        self.assertEqual(counts.sum(), 39 * 38)
        self.assertLessEqual(counts.max() - counts.min(), 2)
        self.assertTrue((B == B.T).all())

    def test_bands_ordered_by_distance(self):
        A, pos = toy()
        B, D = sg.band_matrix(pos, 5), sg.distance_matrix(pos)
        for k in range(4):
            self.assertLessEqual(D[B == k].max(), D[B == k + 1].min())


class S1(unittest.TestCase):
    def test_preserves_band_contents_and_fixed_cells(self):
        A, pos = toy()
        B = sg.band_matrix(pos, 5)
        S = sg.permute_within_bands(A, B, np.random.default_rng(1))
        self.assertFalse((S == A).all())
        self.assertTrue((S[B < 0] == A[B < 0]).all())
        for k in range(5):
            self.assertEqual(sorted(S[B == k]), sorted(A[B == k]))

    def test_does_not_modify_input(self):
        A, pos = toy()
        A0 = A.copy()
        sg.permute_within_bands(A, sg.band_matrix(pos, 5), np.random.default_rng(1))
        self.assertTrue((A == A0).all())


class Swaps(unittest.TestCase):
    def check(self, keep):
        A, pos = toy(n=60, p=0.2)
        B = sg.band_matrix(pos, 4)
        S, info = sg.swap_edges(A, B, np.random.default_rng(2), keep_bands=keep, batch=5000, max_batches=50)
        self.assertGreater(info["accepted_swaps"], 0)
        self.assertGreater(info["share_of_connections_moved"], 0.3)
        self.assertTrue((S[B < 0] == A[B < 0]).all())
        self.assertTrue(((S != 0).sum(1) == (A != 0).sum(1)).all())      # out-degree
        self.assertTrue(((S != 0).sum(0) == (A != 0).sum(0)).all())      # in-degree
        self.assertTrue(np.allclose(S.sum(1), A.sum(1)))                 # out-strength
        for a in range(len(A)):                                          # each neuron keeps its outgoing weights
            self.assertEqual(sorted(S[a][S[a] != 0]), sorted(A[a][A[a] != 0]))
        return A, B, S

    def test_degree_only(self):
        A, B, S = self.check(False)
        self.assertTrue(any(sorted(S[B == k]) != sorted(A[B == k]) for k in range(4)))

    def test_degree_and_bands(self):
        A, B, S = self.check(True)
        for k in range(4):
            self.assertEqual(sorted(S[B == k]), sorted(A[B == k]))
        # each neuron keeps the bands of its outgoing connections
        for a in range(len(A)):
            self.assertEqual(sorted(B[a][S[a] != 0]), sorted(B[a][A[a] != 0]))

    def test_no_edges(self):
        A, pos = toy()
        S, info = sg.swap_edges(np.zeros_like(A), sg.band_matrix(pos, 4), np.random.default_rng(0), True)
        self.assertEqual(info["accepted_swaps"], 0)
        self.assertFalse(S.any())


class Verdict(unittest.TestCase):
    def s(self, a1, a2, b2):
        return {"S1": {"auc_path": {"hi": a1}}, "S2": {"auc_path": {"hi": a2}, "strat_path": {"hi": b2}}}

    def test_rules_in_order(self):
        real = {"auc_path": 0.64, "strat_path": 0.555}
        self.assertTrue(sa.verdict(real, self.s(0.65, 0.60, 0.50)).startswith("a wiring diagram that keeps only"))
        self.assertTrue(sa.verdict(real, self.s(0.60, 0.64, 0.50)).startswith("distance and the neurons'"))
        self.assertTrue(sa.verdict(real, self.s(0.60, 0.62, 0.54)).startswith("the specific wiring adds"))
        self.assertTrue(sa.verdict(real, self.s(0.60, 0.62, 0.56)).startswith("the specific wiring raises"))

    def test_summary(self):
        draws = [dict(auc_path=x, strat_path=0.5, auc_direct=0.5, spearman_with_real_operator=0.1)
                 for x in (0.5, 0.6, 0.7, 0.8)]
        s = sa.summarise({"auc_path": 0.7, "strat_path": 0.6, "auc_direct": 0.5}, draws)
        self.assertAlmostEqual(s["auc_path"]["p_upper"], 3 / 5)
        self.assertAlmostEqual(s["auc_path"]["share_of_real_above_half"], 0.15 / 0.2)
        self.assertAlmostEqual(s["strat_path"]["p_upper"], 1 / 5)


if __name__ == "__main__":
    unittest.main()

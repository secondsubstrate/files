"""Tests of Q-093 (python -m unittest test_q093). Hand cases; no connectivity file needed."""

import unittest

import numpy as np

import analysis as Q


class TestQ093(unittest.TestCase):
    def test_build_sets_split_by_target(self):
        # bitter: rows (0 -> 10 inhibitory to MN9B), (1 -> 11 inhibitory to MN9A), (2 -> 12 excitatory to MN9B)
        paths = {"bitter": [(0, 10, 7, 5, -1), (1, 11, 8, 3, -1), (2, 12, 9, 2, 1)], "ir94e": [(3, 13, 7, 4, -1)],
                 "sugar": [(4, 14, 9, 1, 1)]}
        target = {10: Q.MN9B, 11: Q.MN9A, 12: Q.MN9B, 13: Q.MN9B, 14: Q.MN9A}
        s = Q.build_sets(paths, target)
        self.assertEqual(s["bitter_inh"][1], [(0, 10, 5), (1, 11, 3)])
        self.assertEqual(s["bitter_inh_mn9b"][1], [(0, 10, 5)])
        self.assertEqual(s["bitter_exc_mn9b"][1], [(2, 12, 2)])
        self.assertEqual(s["sugar_exc_mn9b"][1], [])

    def test_dedupe(self):
        sets = {"a": ("g", [(1, 2, 3)]), "b": ("g", [(1, 2, 3)]), "c": ("g", [(1, 4, 3)])}
        kept, dropped = Q.dedupe(["a", "b", "c"], sets)
        self.assertEqual(kept, ["a", "c"])
        self.assertEqual(dropped, {"b": "a"})

    def test_spearman_exact(self):
        x = np.arange(8.0)
        rho, p = Q.spearman_exact(x, x)
        self.assertAlmostEqual(rho, 1.0)
        self.assertAlmostEqual(p, 2 / 40320)  # only the identity and the reversal reach |rho| = 1
        rho, p = Q.spearman_exact(np.arange(4.0), np.array([0.0, 2, 1, 3]))
        self.assertAlmostEqual(rho, 0.8)
        # n = 4: count the orderings with |rho| >= 0.8 directly
        import itertools
        from scipy.stats import spearmanr
        cnt = sum(abs(spearmanr(range(4), q)[0]) >= 0.8 - 1e-12 for q in itertools.permutations(range(4)))
        self.assertAlmostEqual(p, cnt / 24)

    def test_rank_biserial_exact(self):
        r, p = Q.rank_biserial_exact(np.arange(8.0), [False] * 4 + [True] * 4)
        self.assertAlmostEqual(r, 2 * (6.5 - 2.5) / 8)
        self.assertAlmostEqual(p, 2 / 70)
        _, p = Q.rank_biserial_exact(np.arange(8.0), [False] * 6 + [True] * 2)
        self.assertAlmostEqual(p, 2 / 28)
        self.assertEqual(Q.rank_biserial_exact(np.arange(3.0), [True] * 3), (None, None))

    def test_mn9b_ratio(self):
        col = f"mn9_{Q.MN9B}"
        rows = [{"experiment": "P1", col: "10"}, {"experiment": "P1", col: "30"},
                {"experiment": "P2", col: "5"}, {"experiment": "P2", col: "5"},
                {"experiment": "P3", col: "20"}, {"experiment": "P3", col: "0"}]
        r, s = Q.mn9b_ratio(rows)
        self.assertEqual(s, 20)
        self.assertAlmostEqual(r["P2"], 0.25)
        self.assertAlmostEqual(r["P3"], 0.5)


if __name__ == "__main__":
    unittest.main()


class TestOosQ092(unittest.TestCase):
    def test_one_sided(self):
        import oos_q092 as O
        rho, p, n = O.spearman_one_sided(np.arange(8.0), np.arange(8.0))
        self.assertAlmostEqual(rho, 1.0)
        self.assertEqual(n, 40320)
        self.assertAlmostEqual(p, 1 / 40320)
        rho, p, _ = O.spearman_one_sided(np.arange(8.0), -np.arange(8.0))
        self.assertAlmostEqual(rho, -1.0)
        self.assertAlmostEqual(p, 1.0)

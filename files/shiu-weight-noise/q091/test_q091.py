"""Tests of Q-091 (python -m unittest test_q091). Hand cases; no connectivity file needed."""

import json
import unittest
from pathlib import Path

import numpy as np

import paths as P

HERE = Path(__file__).resolve().parent


class TestPaths(unittest.TestCase):
    def setUp(self):
        # g1, g2 -> X1 (inhibitory) -> T; g1 -> X2 (excitatory) -> T; g1 -> T directly in a second graph only
        self.pre = np.array([1, 2, 1, 10, 20, 30])
        self.post = np.array([10, 2_000, 20, 100, 100, 100])
        self.n = np.array([3, 5, 2, 4, 6, 1])
        self.exc = np.array([1, 1, 1, -1, 1, -1])

    def test_two_step(self):
        self.post[1] = 10
        paths, direct = P.two_step_paths(self.pre, self.post, self.n, self.exc, {"bitter": [1, 2]}, targets=(100,))
        got = sorted(paths["bitter"])
        self.assertEqual(got, [(0, 3, 10, 12, -1), (1, 3, 10, 20, -1), (2, 4, 20, 12, 1)])
        self.assertEqual(direct["bitter"], [])

    def test_direct_detected(self):
        self.post[1] = 100
        _, direct = P.two_step_paths(self.pre, self.post, self.n, self.exc, {"bitter": [1, 2]}, targets=(100,))
        self.assertEqual(direct["bitter"], [1])

    def test_select(self):
        ps = [(0, 0, 7, 50, -1), (0, 0, 8, 30, -1), (0, 0, 9, 20, -1), (0, 0, 6, 999, 1)]
        xs, ranked, total = P.select_intermediates(ps)
        self.assertEqual(total, 100)
        self.assertEqual(xs, [7, 8])  # 50% then 80% -> stop
        xs, _, _ = P.select_intermediates(ps, cover=0.99, max_x=2)
        self.assertEqual(xs, [7, 8])

    def test_measure(self):
        f = {0: 2.0, 1: 0.5, 2: 1.0, 3: 4.0}
        items = [(0, 1, 1), (2, 3, 3)]  # multipliers 1 and 4, weights 1 and 3
        L, ml = P.measure(f, items)
        self.assertAlmostEqual(L, np.log((1 * 1 + 3 * 4) / 4))
        self.assertAlmostEqual(ml, (0 + 3 * np.log(4)) / 4)

    def test_spearman(self):
        x = np.arange(19.0)
        rho, p = P.spearman_perm(x, x ** 3, n_perm=2000)
        self.assertAlmostEqual(rho, 1.0)
        self.assertLess(p, 0.001)
        rho, p = P.spearman_perm(x, -x, n_perm=2000)
        self.assertAlmostEqual(rho, -1.0)
        rng = np.random.default_rng(1)
        _, p = P.spearman_perm(rng.random(19), rng.random(19), n_perm=2000)
        self.assertGreater(p, 0.01)

    def test_rank_biserial(self):
        x = np.arange(10.0)
        kept = np.array([False] * 5 + [True] * 5)
        r, p = P.rank_biserial_perm(x, kept, n_perm=5000)
        self.assertAlmostEqual(r, 2 * (8 - 3) / 10)
        self.assertLess(p, 0.02)
        self.assertEqual(P.rank_biserial_perm(x, np.ones(10, bool)), (None, None))

    def test_neurons_and_runs(self):
        g = json.loads((P.Q089 / "data" / "neurons.json").read_text())["groups"]
        self.assertEqual([len(g[k]) for k in ("neu_sugar", "neu_bitter", "neu_ir94e")], [21, 21, 18])
        self.assertEqual(len(P.RUNS), 27)  # 19 of Q-080 + A9-A16 of Q-092 (PROTOCOL.md, change 2)
        self.assertEqual(P.noise.seed("A", 1), 20261208101)

    def test_cache_consistent(self):
        c = HERE / "results" / "path_multipliers.json"
        if not c.exists():
            self.skipTest("no cache yet")
        d = json.loads(c.read_text())
        self.assertEqual(sorted(d["factors"]), sorted(P.RUNS))
        self.assertFalse(any(d["direct"].values()))


if __name__ == "__main__":
    unittest.main()

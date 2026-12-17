"""Tests on toy graphs and hand-computed examples (python3 -m unittest test_q043)."""

import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Q032 = HERE / "q032" if (HERE / "q032").exists() else HERE.parent / "q-032-shiu-screen-baselines"
sys.path.insert(0, str(Q032))

import linear  # noqa: E402
import predictors  # noqa: E402  (Q-032)


def toy():
    # (pre, post, signed contacts); the 0->2 pair appears twice and must be summed
    rows = [(0, 2, 3), (0, 2, 1), (1, 2, -1), (2, 4, 2), (3, 4, -6), (0, 4, 2), (2, 5, 10), (1, 5, -3)]
    pre, post, v = zip(*rows)
    return linear.build_u(pre, post, np.array(v), 6)


class Weights(unittest.TestCase):
    def test_raw_signed_counts_no_normalisation(self):
        u = toy().toarray()
        self.assertEqual(u[0, 2], 4)
        self.assertEqual(u[1, 2], -1)
        self.assertEqual(u[3, 4], -6)
        self.assertEqual(u.dtype, np.int64)

    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            linear.build_u([0], [1], np.array([0.5]), 2)


class Paths(unittest.TestCase):
    def test_counts_by_hand(self):
        sets = [[0], [1], [3], [0, 1], [2], [5]]
        a1, a2 = linear.path_counts(toy(), sets, [4, 5])
        # direct: 0->4 = 2; 1->5 = -3; 3->4 = -6; 2->4 + 2->5 = 12
        np.testing.assert_array_equal(a1, [2, -3, -6, -1, 12, 0])
        # two-step: 0->2->{4,5} = 4*2 + 4*10 = 48; 1->2->{4,5} = -1*2 + -1*10 = -12
        np.testing.assert_array_equal(a2, [48, -12, 0, 36, 0, 0])

    def test_scores(self):
        a1 = np.array([2, -3, 0]); a2 = np.array([48, -12, 0])
        np.testing.assert_array_equal(linear.l1(a1), [1.0, -1.5, 0.0])
        g = 0.5
        np.testing.assert_allclose(linear.l2(a1, a2, g), [(0.5 * 2 + 0.25 * 48) / 2, (0.5 * -3 + 0.25 * -12) / 2, 0.0])
        self.assertEqual(linear.l2(a1, a2)[2], 0.0)  # no path: exactly zero, ties with other zeros

    def test_gain_from_model_parameters(self):
        self.assertAlmostEqual(linear.K, 0.275 * 5 / (20 * (-45 - -52)), places=15)
        self.assertEqual(linear.GAINS["L2_gain_x4"], 4 * linear.K)

    def test_small_gain_ranks_like_direct_large_like_two_step(self):
        a1 = np.array([1, 2, 0]); a2 = np.array([50, 0, 10])
        self.assertEqual(list(np.argsort(-linear.l2(a1, a2, 1e-6))), [1, 0, 2])
        self.assertEqual(list(np.argsort(-linear.l2(a1, a2, 1e3))), [0, 2, 1])

    def test_scale_does_not_change_l3(self):
        # L3 uses a = 0.5 / radius, so multiplying U by a constant leaves it unchanged
        u = toy().astype(float)
        sets = [[0], [1], [0, 1]]
        s1, _, _ = predictors.p3(u, sets, [4, 5], radius=20.0)
        s2, _, _ = predictors.p3(u * 3.0, sets, [4, 5], radius=60.0)
        np.testing.assert_allclose(s1, s2, atol=1e-12)
        # by hand for source 0: a=1/40: a*(2) + a^2*(48) = 0.05 + 0.03 = 0.08; halved over two targets
        np.testing.assert_allclose(s1[0], 0.04)

    def test_matches_q032_p2_when_inputs_are_equal(self):
        # if every neuron has the same total input C, W = U / C and P2 = L2 with gain 1/C
        rows = [(0, 2, 3), (1, 2, -1), (2, 3, 4), (0, 3, 0)]
        pre, post, v = zip(*rows)
        v = np.array(v)
        u = linear.build_u(pre, post, v, 4)
        w = predictors.build_w(pre, post, np.abs(v), np.where(v < 0, -1.0, 1.0), 4)
        sets = [[0], [1], [2]]
        _, p2 = predictors.p1_p2(w, sets, [3])
        a1, a2 = linear.path_counts(u, sets, [3])
        np.testing.assert_allclose(linear.l2(a1, a2, 0.25) * 2, p2, atol=1e-12)  # one target: no halving in P2


class Pipeline(unittest.TestCase):
    def test_scores_table_and_verdict_wording(self):
        import linear_analysis as analysis
        import build_table
        ids = [10, 11, 12, 13] + list(build_table.MN9)
        index = {fid: i for i, fid in enumerate(ids)}
        u = toy()
        v = u.tocoo()
        w = predictors.build_w(v.row, v.col, np.abs(v.data).astype(float), np.sign(v.data).astype(float), 6)
        rows = [{"root_ids": "10", "model_score": "5.0"}, {"root_ids": "11 13", "model_score": "0.0"}]
        s, a1, a2, info = analysis.scores_table(rows, index, u, w)
        np.testing.assert_array_equal(a1, [2, -9])
        np.testing.assert_array_equal(a2, [48, -12])
        self.assertEqual(s["L2"][0], round((linear.K * 2 + linear.K ** 2 * 48) / 2, 12))
        self.assertEqual(set(s), set(analysis.ROLES))
        self.assertAlmostEqual(info["l3_scale_a"] * info["spectral_radius_U"], 0.5)
        self.assertEqual(analysis.verdict(-0.5, -0.2), "L2 better")
        self.assertEqual(analysis.verdict(0.01, 0.05), "equivalent in practice (model slightly higher)")
        self.assertEqual(analysis.verdict(-0.05, -0.01), "equivalent in practice (L2 slightly higher)")
        self.assertEqual(analysis.verdict(-0.2, 0.3), "not distinguishable on this sample")

    def test_refuses_without_release(self):
        import linear_analysis as analysis
        if not analysis.RELEASE.exists():
            self.assertIn("no release manifest", analysis.released())


if __name__ == "__main__":
    unittest.main()

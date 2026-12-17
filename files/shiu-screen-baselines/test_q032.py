"""Tests on toy graphs and hand-computed examples (python3 -m unittest test_q032)."""

import unittest

import numpy as np

import metrics as m
import predictors as p


def toy_dag():
    # (pre, post, contacts, sign); the 0->2 pair appears twice and must be summed
    rows = [(0, 2, 3, 1), (0, 2, 1, 1), (1, 2, 1, -1), (2, 4, 2, 1), (3, 4, 6, -1), (0, 4, 2, 1)]
    pre, post, c, s = zip(*rows)
    return p.build_w(pre, post, c, s, 5)


class Weights(unittest.TestCase):
    def test_normalised_by_all_input_contacts(self):
        w = toy_dag().toarray()
        self.assertAlmostEqual(w[0, 2], 0.8)   # 4 of 5 contacts onto neuron 2
        self.assertAlmostEqual(w[1, 2], -0.2)  # inhibitory
        self.assertAlmostEqual(w[2, 4], 0.2)
        self.assertAlmostEqual(w[3, 4], -0.6)
        self.assertAlmostEqual(w[0, 4], 0.2)
        self.assertTrue(np.all(w[:, [0, 1, 3]] == 0))  # neurons without inputs: zero columns

    def test_rejects_bad_sign(self):
        with self.assertRaises(ValueError):
            p.build_w([0], [1], [1], [0], 2)


class PathPredictors(unittest.TestCase):
    def test_p1_p2_by_hand(self):
        w = toy_dag()
        sets = [[0], [1], [3], [0, 1], [2]]
        p1, p2 = p.p1_p2(w, sets, [4])
        np.testing.assert_allclose(p1, [0.2, 0.0, -0.6, 0.2, 0.2])
        # W^2[0,4] = 0.8*0.2 = 0.16; W^2[1,4] = -0.2*0.2 = -0.04
        np.testing.assert_allclose(p2, [0.36, -0.04, -0.6, 0.32, 0.2])

    def test_average_over_targets(self):
        w = toy_dag()
        p1, _ = p.p1_p2(w, [[0]], [2, 4])
        np.testing.assert_allclose(p1, [(0.8 + 0.2) / 2])

    def test_rounding_to_12_places(self):
        w = p.build_w([0], [1], [1], [1], 2) * (1 / 3)
        p1, _ = p.p1_p2(w.tocsr(), [[0]], [1])
        self.assertEqual(p1[0], round(1 / 3, 12))

    def test_p3_on_a_cycle(self):
        # 0 -> 1 -> 2 -> 0, each the only input of its target: W is a permutation, radius 1.
        # Paths 0 -> 2 have lengths 2, 5, 8, ...: sum 0.5^(2+3k) = 0.25 / (1 - 1/8) = 2/7.
        w = p.build_w([0, 1, 2], [1, 2, 0], [5, 5, 5], [1, 1, 1], 4)
        self.assertAlmostEqual(p.spectral_radius(w), 1.0, places=9)
        s, a, _ = p.p3(w, [[0], [1], [2], [3]], [2])
        self.assertAlmostEqual(a, 0.5, places=9)
        np.testing.assert_allclose(s, [2 / 7, 4 / 7, 1 / 7, 0.0], atol=1e-12)

    def test_p3_given_radius_matches_neumann_inverse(self):
        rng = np.random.default_rng(1)
        n = 30
        pre, post = np.nonzero(rng.random((n, n)) < 0.15)
        c = rng.integers(1, 9, len(pre))
        sign = np.where(rng.random(n) < 0.7, 1, -1)[pre]
        w = p.build_w(pre, post, c, sign, n)
        rho = p.spectral_radius(w)
        dense = w.toarray()
        self.assertAlmostEqual(rho, np.abs(np.linalg.eigvals(dense)).max(), places=8)
        a = 0.5 / rho
        full = np.linalg.inv(np.eye(n) - a * dense) - np.eye(n)
        sets = [[0, 1], [5], [7, 8, 9]]
        s, _, _ = p.p3(w, sets, [3, 4])
        expect = [np.round(full[np.ix_(S, [3, 4])].mean(axis=1).sum(), 12) for S in sets]
        np.testing.assert_allclose(s, expect, atol=1e-11)


class Metrics(unittest.TestCase):
    s = [3, 2, 2, 1]
    y = [1, 0, 1, 0]

    def test_ap_ties_as_one_threshold(self):
        self.assertAlmostEqual(m.average_precision(self.s, self.y), 0.5 * 1 + 0.5 * 2 / 3)

    def test_ap_perfect_and_all_tied(self):
        self.assertAlmostEqual(m.average_precision([2, 1, 0], [1, 0, 0]), 1.0)
        self.assertAlmostEqual(m.average_precision([0, 0, 0, 0], [1, 0, 0, 0]), 0.25)

    def test_auroc_ties_half(self):
        self.assertAlmostEqual(m.auroc(self.s, self.y), 3.5 / 4)
        self.assertAlmostEqual(m.auroc([0, 0, 0], [1, 0, 0]), 0.5)

    def test_precision_at_k_splits_ties(self):
        self.assertAlmostEqual(m.precision_at_k(self.s, self.y, 1), 1.0)
        self.assertAlmostEqual(m.precision_at_k(self.s, self.y, 2), 0.75)
        self.assertAlmostEqual(m.precision_at_k(self.s, self.y, 4), 0.5)

    def test_bootstrap_paired_and_reproducible(self):
        rng = np.random.default_rng(3)
        y = np.array([1] * 5 + [0] * 20)
        a = rng.random(25) + y
        d_ap, d_auc = m.paired_stratified_bootstrap(a, a, y, n_boot=200)
        self.assertTrue(np.all(d_ap == 0) and np.all(d_auc == 0))
        b = rng.random(25)
        r1 = m.paired_stratified_bootstrap(a, b, y, n_boot=200, seed=5)
        r2 = m.paired_stratified_bootstrap(a, b, y, n_boot=200, seed=5)
        np.testing.assert_array_equal(r1[0], r2[0])
        self.assertGreater(np.median(r1[1]), 0)

    def test_verdict_rules_in_order(self):
        self.assertEqual(m.verdict(-0.05, 0.08), "equivalent in practice")
        self.assertEqual(m.verdict(0.01, 0.08), "equivalent in practice (model slightly higher)")
        self.assertEqual(m.verdict(-0.09, -0.02), "equivalent in practice (P2 slightly higher)")
        self.assertEqual(m.verdict(0.02, 0.30), "model better")
        self.assertEqual(m.verdict(-0.30, -0.02), "P2 better")
        self.assertEqual(m.verdict(-0.20, 0.25), "not distinguishable on this sample")
        self.assertEqual(m.verdict(-0.10, 0.05), "not distinguishable on this sample")  # open interval

    def test_overall_verdict(self):
        self.assertEqual(m.overall_verdict("model better", "model better"), "model better")
        self.assertEqual(m.overall_verdict("equivalent in practice (model slightly higher)",
                                           "equivalent in practice"), "equivalent in practice")
        self.assertEqual(m.overall_verdict("model better", "not distinguishable on this sample"),
                         "not distinguishable on this sample")


class PowerHelpers(unittest.TestCase):
    def test_fast_metrics_equal_reference(self):
        import power
        rng = np.random.default_rng(7)
        for _ in range(50):
            a, b, y = power.draw(rng, 0.5, 2.0)
            for s in (a, b, np.round(b, 1)):
                self.assertAlmostEqual(power.fast_ap(s, y), m.average_precision(s, y), places=12)
                self.assertAlmostEqual(power.fast_auroc(s, y), m.auroc(s, y), places=12)

    def test_synthetic_model_matches_published_confusion_matrix(self):
        import power
        from scipy.stats import norm
        self.assertAlmostEqual(1 - norm.cdf(power.C_A), 1 / 92, places=9)
        self.assertAlmostEqual(1 - norm.cdf(power.C_A - power.MU_A), 10 / 14, places=9)


class PublishedTable(unittest.TestCase):
    """Checks on data/screen_types.csv (published labels and model rates only, no predictors)."""

    def setUp(self):
        import csv
        from pathlib import Path
        with open(Path(__file__).resolve().parent / "data" / "screen_types.csv", newline="") as f:
            self.rows = list(csv.DictReader(f))

    def matrix(self, positive):
        y = [int(r["label"]) for r in self.rows]
        return tuple(sum(1 for p, t in zip(positive, y) if (p, t) == cell)
                     for cell in ((True, 1), (True, 0), (False, 1), (False, 0)))

    def test_counts(self):
        self.assertEqual(len(self.rows), 106)
        self.assertEqual(sum(int(r["label"]) for r in self.rows), 14)

    def test_paper_matrix_and_literal_count(self):
        import positive_control as pc
        pub = [float(r["model_score"]) > 0 for r in self.rows]
        self.assertEqual(self.matrix(pub), (10, 3, 4, 89))  # literal: 99 of 106
        paper = [p and r["type"] not in pc.PAPER_ZERO for p, r in zip(pub, self.rows)]
        self.assertEqual(self.matrix(paper), pc.PAPER_MATRIX)  # the paper's 101 of 106


if __name__ == "__main__":
    unittest.main()

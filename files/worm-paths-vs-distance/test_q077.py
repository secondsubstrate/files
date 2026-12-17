"""Tests for stats.py and data.py on toy graphs and synthetic pairs (no downloads).
Run: python3 -m unittest test_q077"""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

import data
import stats as st


class TestPathOperator(unittest.TestCase):
    def test_equals_power_series(self):
        rng = np.random.default_rng(0)
        A = rng.integers(0, 4, size=(8, 8)).astype(float)
        np.fill_diagonal(A, 0)
        rho = np.max(np.abs(np.linalg.eigvals(A)))
        M = 0.1 * A / rho
        series = sum(np.linalg.matrix_power(M, k) for k in range(1, 60))
        np.testing.assert_allclose(st.path_operator(A), series, atol=1e-12)

    def test_chain_graph_by_hand(self):
        # 0 -> 1 -> 2 -> 0 (a 3-cycle): rho = 1, walks of length l from i to (i + l) mod 3
        A = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)
        R = st.path_operator(A, alpha=0.1)
        a = 0.1
        self.assertAlmostEqual(R[0, 1], a / (1 - a ** 3), places=12)       # lengths 1, 4, 7, ...
        self.assertAlmostEqual(R[0, 2], a ** 2 / (1 - a ** 3), places=12)  # lengths 2, 5, ...
        self.assertAlmostEqual(R[0, 0], a ** 3 / (1 - a ** 3), places=12)  # lengths 3, 6, ... (no length 0)

    def test_two_step_pair_scores_above_unconnected(self):
        # 0 -> 1 -> 2, and an isolated node 3
        A = np.zeros((4, 4))
        A[0, 1] = A[1, 2] = 3
        A[2, 0] = 1
        R = st.path_operator(A)
        self.assertGreater(R[0, 2], 0)
        self.assertEqual(R[0, 3], 0)
        self.assertEqual(A[0, 2], 0)

    def test_empty_graph(self):
        np.testing.assert_array_equal(st.path_operator(np.zeros((3, 3))), np.zeros((3, 3)))


class TestQuotient(unittest.TestCase):
    def test_equitable_partition_reproduces_class_sums(self):
        # two classes {0,1} and {2,3}; every member of a class sends the same total weight to each class
        A = np.array([[0, 1, 2, 0], [1, 0, 0, 2], [3, 0, 0, 1], [0, 3, 1, 0]], float)
        lab = np.array([0, 0, 1, 1])
        Q = st.quotient(A, lab)
        np.testing.assert_allclose(Q, [[1, 2], [3, 1]])
        H = np.eye(2)[lab]
        np.testing.assert_allclose(A @ H, H @ Q)  # equitable: A H = H Q
        # for an equitable partition the class-summed path weights are reproduced exactly
        R, RQ = st.path_operator(A), st.path_operator(Q)
        np.testing.assert_allclose(R @ H, H @ RQ, atol=1e-12)

    def test_class_level_operator_is_block_constant(self):
        rng = np.random.default_rng(1)
        A = rng.integers(0, 3, size=(6, 6)).astype(float)
        lab = np.array([0, 0, 1, 1, 2, 2])
        C = st.class_level_operator(A, lab)
        self.assertEqual(C.shape, (6, 6))
        self.assertAlmostEqual(C[0, 2], C[1, 3])
        self.assertAlmostEqual(C[4, 0], C[5, 1])

    def test_singleton_classes_give_full_operator(self):
        rng = np.random.default_rng(2)
        A = rng.integers(0, 3, size=(5, 5)).astype(float)
        np.testing.assert_allclose(st.class_level_operator(A, np.arange(5)), st.path_operator(A), atol=1e-12)


class TestAUC(unittest.TestCase):
    def test_matches_sklearn_with_ties(self):
        from sklearn.metrics import roc_auc_score
        rng = np.random.default_rng(3)
        y = rng.random(500) < 0.1
        s = rng.integers(0, 6, 500).astype(float)
        self.assertAlmostEqual(st.auc(y, s), roc_auc_score(y, s), places=12)

    def test_by_hand(self):
        self.assertAlmostEqual(st.auc([1, 0, 0], [3, 2, 1]), 1.0)
        self.assertAlmostEqual(st.auc([1, 0], [1, 1]), 0.5)
        self.assertTrue(np.isnan(st.auc([0, 0], [1, 2])))

    def test_stratified_equals_plain_with_one_stratum(self):
        rng = np.random.default_rng(4)
        y = rng.random(300) < 0.2
        s = rng.normal(size=300)
        self.assertAlmostEqual(st.stratified_auc(y, s, np.zeros(300)), st.auc(y, s), places=12)

    def test_stratified_by_hand(self):
        # stratum 0: pos 5 vs neg 1 -> concordant; stratum 1: pos 0 vs negs 2, 3 -> 0 of 2; total 1 of 3
        y = [1, 0, 1, 0, 0]
        s = [5, 1, 0, 2, 3]
        g = [0, 0, 1, 1, 1]
        self.assertAlmostEqual(st.stratified_auc(y, s, g), 1 / 3)

    def test_stratum_constant_predictor_scores_half(self):
        # a score that depends on the stratum only carries no within-stratum information
        rng = np.random.default_rng(5)
        g = rng.integers(0, 10, 2000)
        y = rng.random(2000) < 0.05 + 0.05 * g
        self.assertGreater(st.auc(y, g), 0.6)
        self.assertAlmostEqual(st.stratified_auc(y, g.astype(float), g), 0.5)


class TestDistance(unittest.TestCase):
    def test_zones(self):
        np.testing.assert_array_equal(st.zone_index([0.5, 9.99, 10, 14.9, 15, 700, np.nan]),
                                      [0, 0, 1, 1, 2, 2, -1])

    def test_strata_do_not_straddle_zones_and_cover_everything(self):
        rng = np.random.default_rng(6)
        d = rng.gamma(2.0, 12.0, 5000)
        code = st.distance_strata(d)
        z = st.zone_index(d)
        for c in np.unique(code):
            self.assertEqual(len(set(z[code == c])), 1)
        self.assertTrue((code >= 0).all())
        self.assertLessEqual(len(np.unique(code)), st.N_STRATA + 2)
        d2 = d.copy()
        d2[0] = np.nan
        self.assertEqual(st.distance_strata(d2)[0], -1)

    def test_pair_distance(self):
        pos = np.array([[0, 0, 0], [3, 4, 0], [0, 0, 1]], float)
        np.testing.assert_allclose(st.pair_distance(pos, [0, 1], [1, 2]), [5, np.sqrt(26)])

    def test_normal_scores_monotone(self):
        x = np.array([3.0, 1.0, 2.0, 10.0])
        z = st.normal_scores(x)
        self.assertTrue((np.argsort(z) == np.argsort(x)).all())
        self.assertAlmostEqual(z.sum(), 0, places=12)


class TestBootstrap(unittest.TestCase):
    def test_resamples_keep_clusters_whole_and_are_reproducible(self):
        clusters = np.array([0, 0, 1, 1, 1, 2])
        a = list(st.cluster_resamples(clusters, 20, seed=1))
        b = list(st.cluster_resamples(clusters, 20, seed=1))
        for x, y in zip(a, b):
            np.testing.assert_array_equal(x, y)
        for idx in a:
            counts = np.bincount(idx, minlength=6)
            self.assertEqual(counts[0], counts[1])
            self.assertEqual(counts[2], counts[3])
            self.assertEqual(counts[3], counts[4])

    def test_interval_covers_estimate_on_synthetic(self):
        rng = np.random.default_rng(7)
        clusters = np.repeat(np.arange(40), 50)
        x = rng.normal(size=2000)
        y = rng.random(2000) < 1 / (1 + np.exp(-(x - 2)))

        def fn(idx):
            sel = slice(None) if idx is None else idx
            return {"auc": st.auc(y[sel], x[sel])}

        est, lo, hi = st.bootstrap_table(fn, clusters, 200, seed=2)["auc"]
        self.assertTrue(lo < est < hi)
        self.assertGreater(lo, 0.5)


class TestModel(unittest.TestCase):
    def test_folds_keep_groups_together(self):
        groups = np.repeat(np.arange(23), 7)
        f = st.group_folds(groups)
        for g in range(23):
            self.assertEqual(len(set(f[groups == g])), 1)
        self.assertEqual(set(f), set(range(st.N_FOLDS)))

    def test_added_feature_is_detected_only_when_it_carries_information(self):
        rng = np.random.default_rng(8)
        n = 6000
        d = rng.gamma(2.0, 12.0, n)
        path_dup = -np.log1p(d) + rng.normal(scale=0.01, size=n)   # a "path" score that is distance in disguise
        path_new = rng.normal(size=n)                               # independent information
        groups = rng.integers(0, 60, n)
        folds = st.group_folds(groups)
        logit = -1.5 - 1.2 * (np.log1p(d) - 3) + 1.0 * path_new
        y = rng.random(n) < 1 / (1 + np.exp(-logit))
        base = st.auc(y, st.oof_logistic(y, [np.log1p(d)], [], folds))
        dup = st.auc(y, st.oof_logistic(y, [np.log1p(d)], [path_dup], folds))
        new = st.auc(y, st.oof_logistic(y, [np.log1p(d)], [path_new], folds))
        self.assertLess(abs(dup - base), 0.01)
        self.assertGreater(new - base, 0.03)
        # the unadjusted AUC of the disguised score is well above chance: this is the confound the task tests
        self.assertGreater(st.auc(y, path_dup), 0.6)
        self.assertLess(abs(st.stratified_auc(y, path_dup, st.distance_strata(d, 200)) - 0.5), 0.03)


class TestVerdict(unittest.TestCase):
    pos, zero, neg = (0.05, 0.01, 0.09), (0.01, -0.02, 0.04), (-0.05, -0.09, -0.01)

    def test_rules_in_order(self):
        v = st.verdict
        self.assertEqual(v(self.zero, self.zero, self.pos, self.pos, self.zero),
                         "distance does no worse than the path operator")
        self.assertEqual(v(self.neg, self.neg, self.pos, self.pos, self.zero),
                         "distance does no worse than the path operator")
        self.assertEqual(v(self.zero, self.pos, self.pos, self.zero, self.pos),
                         "the path operator adds only for nearby pairs")
        self.assertEqual(v(self.pos, self.pos, self.pos, self.pos, self.pos),
                         "the path operator adds for distant pairs too")
        self.assertEqual(v(self.zero, self.pos, self.zero, self.pos, self.zero),
                         "the path operator adds for distant pairs too")
        # near effect present, far effect unresolved, but near not shown to exceed far
        self.assertEqual(v(self.pos, self.pos, self.pos, self.zero, self.zero),
                         "not distinguishable on these data")
        self.assertEqual(v(self.pos, self.zero, self.zero, self.zero, self.zero),
                         "not distinguishable on these data")


class TestData(unittest.TestCase):
    def test_names_and_nodes(self):
        self.assertEqual(data.normalise_name("AS01 "), "AS1")
        self.assertEqual(data.normalise_name("VD10"), "VD10")
        self.assertEqual(data.normalise_name(" AVAL"), "AVAL")
        self.assertTrue(data.is_node("MCL") and data.is_node("anal") and data.is_node("sph"))
        self.assertFalse(data.is_node("mc1dl") or data.is_node("dBWML1") or data.is_node("hyp"))

    def test_toy_dataset_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "edges.csv").write_text(
                "Source,Target,Weight,Type\nAAL , BBR ,2,chemical\nAAL,BBR,1,electrical\n"
                "BBR,AAL,1,electrical\nBBR,CC01,4,chemical\nCC01,dBWML1,9,chemical\n")
            A, nodes = data.load_connectome(tmp / "edges.csv")
            self.assertEqual(nodes, ["AAL", "BBR", "CC1"])
            np.testing.assert_array_equal(A, [[0, 3, 0], [1, 0, 4], [0, 0, 0]])
            (tmp / "cells.json").write_text(json.dumps(
                [{"name": "AAL", "class": "AA"}, {"name": "BBR", "class": "BB"}]))
            codes, names = data.load_classes(tmp / "cells.json", nodes)
            self.assertEqual(names, ["AA", "BB", "CC1"])
            # recording 0: ROIs AAL, BBR, junk; AAL stimulated twice. recording 1: BBR, CC01; BBR and ROI 5 (invalid)
            rec = tmp / "rec"
            rec.mkdir()
            (rec / "0_labels.txt").write_text("AAL\nBBR\nmerge\n")
            (rec / "0_stim_neurons.txt").write_text("0\n0\n2\n")
            (rec / "1_labels.txt").write_text("BBR\nCC01\n")
            (rec / "1_stim_neurons.txt").write_text("0\n5\n")
            (rec / "2_labels.txt").write_text("AAL\n")   # no stimulation file: skipped
            O = data.observation_counts(rec, nodes)
            np.testing.assert_array_equal(O, [[0, 2, 0], [0, 0, 1], [0, 0, 0]])
            (tmp / "hits.json").write_text(json.dumps(
                [{"pre": "AAL", "post": "BBR", "synapses": 5}, {"pre": "ZZZ", "post": "AAL", "synapses": 1}]))
            H, n = data.load_hits(tmp / "hits.json", nodes)
            self.assertEqual(n, 2)
            self.assertTrue(H[0, 1] and H.sum() == 1)
            (tmp / "pos.csv").write_text("AAL,0,0,0\nBBR,3,4,0\n")
            P = data.load_positions(tmp / "pos.csv", nodes)
            self.assertAlmostEqual(st.pair_distance(P, [0], [1])[0], 5.0)
            self.assertTrue(np.isnan(P[2]).all())


if __name__ == "__main__":
    unittest.main()

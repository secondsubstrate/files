"""Unit tests for Q-084b on toy data (no downloads). Run: python3 -m unittest test_q084b"""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu

import data as D
import stats as S

REF = {"AVAL": ("AVA", "undefined", "L"), "AVAR": ("AVA", "undefined", "R"),
       "SMDDL": ("SMD", "D", "L"), "SMDVL": ("SMD", "V", "L"),
       "IL1L": ("IL1", "undefined", "L"), "IL1DL": ("IL1", "D", "L"),
       "RIML": ("RIM", "undefined", "L"), "RIMR": ("RIM", "undefined", "R"),
       "SIADL": ("SIA", "D", "L"), "SIAVL": ("SIA", "V", "L")}


class TestReproductionStats(unittest.TestCase):
    def test_hodges_lehmann_matches_brute_force(self):
        rng = np.random.default_rng(0)
        for nx, ny in [(31, 20), (30, 20), (7, 7)]:
            x, y = rng.normal(0.2, 1, nx), rng.normal(0, 1, ny)
            self.assertAlmostEqual(S.hodges_lehmann(x, y), float(np.median(np.subtract.outer(x, y))), places=9)

    def test_hodges_lehmann_with_ties(self):
        x, y = np.array([0.1, 0.1, 0.3]), np.array([0.1, 0.2])
        self.assertAlmostEqual(S.hodges_lehmann(x, y), float(np.median(np.subtract.outer(x, y))), places=9)

    def test_mann_whitney_matches_scipy(self):
        rng = np.random.default_rng(1)
        x, y = np.round(rng.normal(0.3, 1, 60), 1), np.round(rng.normal(0, 1, 45), 1)
        ours = S.mann_whitney(x, y)
        ref = mannwhitneyu(x, y, method="asymptotic", use_continuity=True)
        self.assertAlmostEqual(ours["U"], float(ref.statistic))
        self.assertAlmostEqual(ours["p"], float(ref.pvalue), places=10)


class TestAUC(unittest.TestCase):
    def test_auc_basic(self):
        self.assertEqual(S.auc([2, 3], [0, 1]), 1.0)
        self.assertEqual(S.auc([1], [1]), 0.5)
        self.assertAlmostEqual(S.auc([1, 3], [2]), 0.5)

    def test_stratified_auc_removes_confounding(self):
        # value depends only on the stratum; positives are concentrated in the high stratum
        value = np.array([0, 0, 0, 0, 1, 1, 1, 1], float)
        stratum = np.array([0, 0, 0, 0, 1, 1, 1, 1])
        pos = np.array([1, 0, 0, 0, 1, 1, 1, 0], bool)
        neg = ~pos
        self.assertGreater(S.auc(value[pos], value[neg]), 0.5)
        self.assertEqual(S.stratified_auc(value, pos, neg, stratum), 0.5)

    def test_stratified_auc_keeps_within_stratum_effect(self):
        value = np.array([1, 0, 0, 3, 2, 2], float)
        stratum = np.array([0, 0, 0, 1, 1, 1])
        pos = np.array([1, 0, 0, 1, 0, 0], bool)
        self.assertEqual(S.stratified_auc(value, pos, ~pos, stratum), 1.0)

    def test_quantile_strata_equal_counts(self):
        d = np.arange(100.0)
        st, edges = S.quantile_strata(d, 4)
        self.assertEqual(sorted(np.bincount(st)), [25, 25, 25, 25])


class TestPartial(unittest.TestCase):
    def test_partial_corr_near_zero_when_only_distance_matters(self):
        rng = np.random.default_rng(2)
        d = rng.uniform(1, 100, 4000)
        conn = rng.random(4000) < 1 / (1 + d / 10)       # connection falls with distance
        value = 1 / (1 + d / 10) + rng.normal(0, 0.05, 4000)  # correlation falls with distance only
        knots = np.percentile(d, S.KNOTS5)
        self.assertGreater(S.partial_rank_corr(value, conn, d, None), 0.2)
        self.assertLess(abs(S.partial_rank_corr(value, conn, d, knots)), 0.05)

    def test_partial_corr_keeps_direct_effect(self):
        rng = np.random.default_rng(3)
        d = rng.uniform(1, 100, 4000)
        conn = rng.random(4000) < 0.3
        value = conn * 0.5 + rng.normal(0, 0.2, 4000)
        knots = np.percentile(d, S.KNOTS5)
        self.assertGreater(S.partial_rank_corr(value, conn, d, knots), 0.5)


class TestVerdict(unittest.TestCase):
    def test_rules(self):
        self.assertTrue(S.verdict(0.01, 0.01, 0.05).startswith("1a"))
        self.assertTrue(S.verdict(0.01, -0.01, 0.05).startswith("1b"))
        self.assertTrue(S.verdict(-0.01, 0.01, 0.02).startswith("2"))
        self.assertTrue(S.verdict(-0.01, -0.01, 0.02).startswith("3"))
        self.assertTrue(S.verdict(-0.01, 0.01, -0.01).startswith("3"))


class TestData(unittest.TestCase):
    def test_label_class(self):
        dvc = D.dv_classes(REF)
        self.assertEqual(dvc, {"SMD", "IL1", "SIA"})
        lab = lambda c, dv, conf=4.0, name="X": {"neuron_class": c, "DV": dv, "confidence": conf, "label": name}
        self.assertEqual(D.label_class(lab("AVA", "undefined"), dvc), "AVA")
        self.assertEqual(D.label_class(lab("SMD", "D"), dvc), "SMDD")
        self.assertIsNone(D.label_class(lab("SMD", "missing"), dvc))
        self.assertEqual(D.label_class(lab("IL1", "undefined"), dvc), "IL1")
        self.assertIsNone(D.label_class(lab("AVA", "undefined", conf=2.0), dvc))
        self.assertEqual(D.label_class(lab("AVA", "undefined", conf=2.5), dvc), "AVA")
        self.assertIsNone(D.label_class(lab("AVA", "undefined", name="AVAL-alt"), dvc))

    def test_dv_from_encoding(self):
        cat = {"1": {"θh": {"all": [1, 2, 3], "dorsal": [1, 3], "ventral": [2, 3]}},
               "2": {"θh": {"all": [1, 4], "dorsal": [], "ventral": [4]}}}
        self.assertEqual(D.dv_from_encoding(1, cat), "D")
        self.assertEqual(D.dv_from_encoding(2, cat), "V")
        self.assertIsNone(D.dv_from_encoding(3, cat))  # both
        self.assertEqual(D.dv_from_encoding(4, cat), "V")
        self.assertIsNone(D.dv_from_encoding(5, cat))  # never categorised
        dvc = D.dv_classes(REF)
        lab = {"neuron_class": "SIA", "DV": "missing", "confidence": 4.0, "label": "SIA?L"}
        self.assertEqual(D.label_class(lab, dvc, 1, cat), "SIAD")
        self.assertIsNone(D.label_class(lab, dvc, 1, None))

    def test_animal_class_corr_includes_diagonal_for_same_class(self):
        rng = np.random.default_rng(4)
        tr = rng.normal(size=(3, 50))
        m = D.animal_class_corr(tr, {"AVA": [0, 1], "RIM": [2]}, ["AVA", "RIM", "SMDD"], 50)
        r = np.corrcoef(tr)
        self.assertAlmostEqual(m[0, 0], (2 + 2 * r[0, 1]) / 4)
        self.assertAlmostEqual(m[0, 1], (r[0, 2] + r[1, 2]) / 2)
        self.assertTrue(np.isnan(m[2, 2]) and np.isnan(m[0, 2]))

    def test_mean_abs_corr_weights(self):
        st = np.array([[[0.2, np.nan]], [[-0.6, 0.4]]])  # 2 animals, 1x2
        self.assertAlmostEqual(D.mean_abs_corr(st)[0, 0], 0.2)
        self.assertAlmostEqual(D.mean_abs_corr(st)[0, 1], 0.4)
        self.assertAlmostEqual(D.mean_abs_corr(st, [3, 1])[0, 0], abs((0.6 - 0.6) / 4))
        self.assertTrue(np.isnan(D.mean_abs_corr(st, [1, 0])[0, 1]))

    def test_load_graph_threshold_and_symmetry(self):
        syn = lambda a, b, t, n: {"pre": a, "post": b, "typ": t, "syn": [1] * n}
        d7 = [syn("AVAL", "RIML", 0, 2), syn("AVAL", "RIMR", 0, 1), syn("RIML", "AVAR", 2, 1)]
        d8 = [syn("AVAL", "RIML", 0, 1), syn("AVAL", "RIMR", 0, 1), syn("RIML", "AVAR", 2, 3), syn("AVAL", "AVAL", 0, 9)]
        with tempfile.TemporaryDirectory() as t:
            p7, p8 = Path(t) / "7.json", Path(t) / "8.json"
            p7.write_text(json.dumps(d7))
            p8.write_text(json.dumps(d8))
            chem, elec, nodes = D.load_graph([p7, p8], REF)
        self.assertEqual(chem, {("AVAL", "RIML")})              # 3 > 2 kept; 2 dropped; self dropped
        self.assertEqual(elec, {("RIML", "AVAR"), ("AVAR", "RIML")})
        self.assertEqual(nodes, ["AVAL", "AVAR", "RIML", "RIMR"])

    def test_node_class_and_centroid(self):
        self.assertEqual(D.node_class("SMDDL", REF), "SMDD")
        self.assertEqual(D.node_class("AVAR", REF), "AVA")
        self.assertIsNone(D.node_class("BWM-DL01", REF))
        atlas = {"AVAL": np.array([0.0, 0, 0]), "AVAR": np.array([2.0, 0, 0]), "RIML": np.array([0.0, 4, 0])}
        c = D.class_centroids(["AVA", "RIM", "SMDD"], REF, atlas)
        np.testing.assert_allclose(c["AVA"], [1, 0, 0])
        np.testing.assert_allclose(c["RIM"], [0, 4, 0])
        self.assertTrue(np.isnan(c["SMDD"]).all())


class TestMatch2023(unittest.TestCase):
    def test_match_roi_picks_most_confident_roi(self):
        rm = np.array([0, 5, 7, 9])
        rc = np.array([10.0, 3.0, 4.0, 1.5])
        self.assertEqual(D.match_roi([2, 3], rm, rc), 7)      # roi 3 more confident -> trace 7
        self.assertIsNone(D.match_roi([1], rm, rc))            # maps to no trace
        self.assertIsNone(D.match_roi([4], rm, rc))            # confidence below 2
        self.assertEqual(D.match_roi([4, 2], rm, rc), 5)

    def test_class_members_2023(self):
        dvc = D.dv_classes(REF)
        rm = np.array([3, 1, 2, 4])
        rc = np.array([5.0, 5.0, 5.0, 1.0])
        lab = lambda name, c, dv, roi, conf=4.0: {"label": name, "neuron_class": c, "DV": dv, "roi_id": roi,
                                                 "confidence": conf}
        labels = {"AVA": [lab("AVAL", "AVA", "undefined", [1]), lab("AVAR", "AVA", "undefined", [4])],
                  "SMD": [lab("SMDDL", "SMD", "D", [2]), lab("SMD?L", "SMD", "missing", [3])],
                  "RIM": [lab("RIML-alt", "RIM", "undefined", [3])]}
        m = D.class_members_2023(labels, rm, rc, dvc)
        self.assertEqual(m, {"AVA": [2], "SMDD": [0]})       # AVAR: roi confidence 1 < 2; SMD?: no D/V; alt dropped


class TestLRSplit(unittest.TestCase):
    def tearDown(self):
        D.set_lr_split(set())

    def test_split_classes_keep_side(self):
        D.set_lr_split({"IL1"})
        dvc = D.dv_classes(REF)
        lab = lambda c, dv, lr: {"neuron_class": c, "DV": dv, "LR": lr, "confidence": 4.0, "label": "X"}
        self.assertEqual(D.label_class(lab("IL1", "undefined", "L"), dvc), "IL1L")
        self.assertEqual(D.label_class(lab("IL1", "D", "L"), dvc), "IL1D")      # IL1D is not split
        self.assertIsNone(D.label_class(lab("IL1", "undefined", "missing"), dvc))
        self.assertEqual(D.label_class(lab("AVA", "undefined", "L"), dvc), "AVA")
        self.assertEqual(D.node_class("IL1L", REF), "IL1L")
        self.assertEqual(D.node_class("IL1DL", REF), "IL1D")


if __name__ == "__main__":
    unittest.main()

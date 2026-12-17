"""Tests of Q-083 on toy data (no real distances). Run: python3 -m unittest test_q083"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "q-032-shiu-screen-baselines"))

import distance  # noqa: E402
import metrics  # noqa: E402  (Q-032)

M1, M2 = distance.MN9


def toy_ann():
    um = lambda x, y, z: np.array([x, y, z], dtype=float)
    return {
        M1: {"soma": um(0, 0, 0), "pos": um(0, 0, 0)},
        M2: {"soma": um(10, 0, 0), "pos": um(10, 0, 0)},
        1: {"soma": um(3, 4, 0), "pos": um(1, 0, 0)},     # 5 from M1
        2: {"soma": um(10, 0, 12), "pos": um(10, 0, 1)},  # 12 from M2
        3: {"soma": None, "pos": um(0, 2, 0)},
        4: {"soma": None, "pos": um(13, 4, 0)},           # 5 from M2
    }


class TestDistance(unittest.TestCase):
    def test_voxel_scaling(self):
        p = distance._point({"soma_x": "1000", "soma_y": "500", "soma_z": "100"}, "soma")
        np.testing.assert_allclose(p, [4.0, 2.0, 4.0])
        self.assertIsNone(distance._point({"soma_x": "", "soma_y": "1", "soma_z": "1"}, "soma"))
        self.assertIsNone(distance._point({"soma_x": "nan", "soma_y": "1", "soma_z": "1"}, "soma"))

    def test_pair_distances(self):
        d = distance.pair_distances([[0, 0, 0], [3, 4, 0]], [[0, 0, 0]])
        np.testing.assert_allclose(d.ravel(), [0, 5])

    def test_type_min_mean(self):
        t = distance.type_distances([1, 2], toy_ann())
        self.assertAlmostEqual(t["D_min"], 5.0)
        # soma pairs: 1-M1 5, 1-M2 sqrt(49+16)=8.062, 2-M1 sqrt(100+144)=15.620, 2-M2 12
        exp = (5 + np.sqrt(65) + np.sqrt(244) + 12) / 4
        self.assertAlmostEqual(t["D_mean"], exp)
        self.assertFalse(t["soma_fallback"])
        self.assertEqual(t["n_soma"], 2)
        self.assertAlmostEqual(t["A_min"], 1.0)

    def test_partial_soma_uses_soma_only(self):
        t = distance.type_distances([1, 3], toy_ann())
        self.assertEqual(t["n_soma"], 1)
        self.assertAlmostEqual(t["D_min"], 5.0)
        self.assertAlmostEqual(t["A_min"], 1.0)

    def test_fallback_to_anchor(self):
        t = distance.type_distances([3, 4], toy_ann())
        self.assertTrue(t["soma_fallback"])
        self.assertAlmostEqual(t["D_min"], 2.0)
        self.assertEqual(t["D_min"], t["A_min"])
        self.assertEqual(t["D_mean"], t["A_mean"])

    def test_missing_mn9(self):
        ann = toy_ann()
        ann[M2] = {"soma": None, "pos": ann[M2]["pos"]}
        with self.assertRaises(ValueError):
            distance.type_distances([1], ann)

    def test_load_annotations(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.tsv"
            with open(p, "w", newline="") as f:
                w = csv.writer(f, delimiter="\t")
                w.writerow(["supervoxel_id", "root_id", "pos_x", "pos_y", "pos_z", "soma_x", "soma_y", "soma_z"])
                w.writerow(["7", "11", "10", "10", "10", "250", "0", "0"])
                w.writerow(["8", "12", "10", "10", "10", "", "", ""])
            a = distance.load_annotations(p)
            np.testing.assert_allclose(a[11]["soma"], [1.0, 0, 0])
            self.assertIsNone(a[12]["soma"])
            self.assertEqual(a[12]["supervoxel_id"], 8)

    def test_spearman(self):
        self.assertAlmostEqual(distance.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(distance.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        # ties: ranks (1.5, 1.5, 3) vs (1, 2, 3) -> 0.8660
        self.assertAlmostEqual(distance.spearman([1, 1, 2], [1, 2, 3]), np.sqrt(3) / 2)


class TestChanceComparison(unittest.TestCase):
    """Section 4: comparing a score with a constant gives AUROC - 0.5 and AP - positive share."""

    def test_constant_baseline(self):
        y = np.array([1, 0, 1, 0, 0, 0, 1, 0])
        s = np.array([0.9, 0.1, 0.8, 0.3, 0.2, 0.4, 0.7, 0.6])
        c = np.zeros(len(y))
        self.assertAlmostEqual(metrics.auroc(c, y), 0.5)
        self.assertAlmostEqual(metrics.average_precision(c, y), y.mean())
        d_ap, d_auc = metrics.paired_stratified_bootstrap(s, c, y, n_boot=50, seed=1)
        self.assertTrue(np.allclose(d_auc, 0.5))  # s separates perfectly in every resample
        self.assertTrue(np.allclose(d_ap, 1 - y.mean()))

    def test_negated_distance_direction(self):
        y = np.array([1, 1, 0, 0])
        dist = np.array([1.0, 2.0, 3.0, 4.0])  # positives closest
        self.assertEqual(metrics.auroc(-dist, y), 1.0)


if __name__ == "__main__":
    unittest.main()

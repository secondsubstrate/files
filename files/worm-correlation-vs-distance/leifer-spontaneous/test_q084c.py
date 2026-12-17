"""Unit tests on toy data for the Q-084c additions (the Q-084b code has its own 19 tests)."""
import unittest

import numpy as np

import analysis as A


class TestLabels(unittest.TestCase):
    REF = {"VB02": ("VB", "undefined", "undefined"), "AVAL": ("AVA", "undefined", "L"),
           "AVAR": ("AVA", "undefined", "R"), "SMDDL": ("SMD", "D", "L"), "ASEL": ("ASE", "undefined", "L")}

    def setUp(self):
        A.D.set_lr_split({"ASE"})

    def test_norm(self):
        self.assertEqual(A.norm_label(" vb2 "), "VB02")
        self.assertEqual(A.norm_label("AVAL"), "AVAL")
        self.assertEqual(A.norm_label("VB11"), "VB11")

    def test_members_merge_lr_and_drop_duplicates_and_unknown(self):
        labels = ["AVAL", "AVAR", "", "SMDDL", "SMDDL", "AMSoR", "VB2", "ASEL"]
        m = A.leifer_members(labels, self.REF, None)
        self.assertEqual(m["AVA"], [0, 1])
        self.assertNotIn("SMDD", m)          # labelled twice in the recording
        self.assertEqual(m["VB"], [6])
        self.assertEqual(m["ASEL"], [7])     # L/R split class keeps its side

    def test_members_allowed(self):
        m = A.leifer_members(["AVAL", "VB2"], self.REF, {"AVA"})
        self.assertEqual(set(m), {"AVA"})


class TestV2(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(A.v2("2: x", "1a: y", 0.01, 0.02), ("data", "distance accounts for more of the difference in the Leifer recordings"))
        self.assertEqual(A.v2("1b: x", "1a: y", -0.01, 0.02), ("method", None))
        self.assertEqual(A.v2("3: x", "1a: y", -0.01, -0.001)[0], "not distinguishable")
        self.assertEqual(A.v2("2: x", "3: y", -0.01, 0.01)[0], "not distinguishable")


class TestClassBoot(unittest.TestCase):
    def test_point_estimate_and_interval(self):
        rng = np.random.default_rng(0)
        C = 12
        stack = rng.uniform(-1, 1, (2, C, C))
        stack = (stack + stack.transpose(0, 2, 1)) / 2
        ia, ib = np.array([(i, j) for i in range(C) for j in range(C) if i != j]).T
        conn = rng.random(len(ia)) < 0.3
        rows = dict(ia=ia, ib=ib, chem=conn, uni=conn, bi_c=np.zeros_like(conn), elec=np.zeros_like(conn),
                    d=rng.uniform(1, 50, len(ia)))
        res, draws, info = A.run_class_boot({"stack": stack}, rows, "t", n_strata=4, groups=("any",), n_boot=50)
        est = {r["quantity"]: r for r in res}
        v = A.D.mean_abs_corr(stack)[ia, ib]
        self.assertAlmostEqual(est["auc_raw"]["estimate"], A.S.auc(v[conn], v[~conn]))
        self.assertLessEqual(est["auc_raw"]["ci_lo"], est["auc_raw"]["ci_hi"])
        self.assertEqual(len(draws[("t", "any", "auc_raw")]), 50)
        self.assertEqual(est["auc_raw"]["n_classes"], C)

    def test_repetition_equals_weights(self):
        # a row repeated w times counts w times in the AUC
        v = np.array([0.1, 0.5, 0.3])
        pos = np.array([True, False, False])
        self.assertAlmostEqual(A.S.auc(v[pos], np.repeat(v[~pos], [2, 1])), 0.0)
        self.assertAlmostEqual(A.S.auc(np.repeat(v[[2]], 3), v[[0, 1]]), 0.5)


if __name__ == "__main__":
    unittest.main()

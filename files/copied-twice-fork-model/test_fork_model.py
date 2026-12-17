"""Tests for fork_model.py (the tests fixed before the calculation; RULE.en.md). Run: python3 test_fork_model.py (unittest; numpy only)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fork_model as fm  # noqa: E402


def fixed(n_branches, r, shut_original=False, n=100000, seed=1):
    return fm.Forks(n, seed, n_branches=n_branches, r_fixed=r, p_reset=0.0,
                    p_shut=0.0, shut_original=shut_original)


class MinimalCase(unittest.TestCase):
    """Test 1: two branches with R = 1."""

    def test_nobody_shut(self):
        fk = fixed(2, 1.0, n=2000)
        self.assertEqual(fm.rule_copy_all(fk, "a")["twice"], 100.0)
        o = fm.rule_original(fk, "a", "a")
        self.assertEqual((o["twice"], o["missed"]), (0.0, 0.0))
        l = fm.rule_ledger(fk, "a")
        self.assertEqual((l["twice"], l["missed"]), (0.0, 0.0))

    def test_old_server_shut(self):
        fk = fixed(2, 1.0, shut_original=True, n=2000)
        c = fm.rule_copy_all(fk, "a")
        self.assertEqual((c["twice"], c["missed"]), (0.0, 0.0))
        self.assertEqual(fm.rule_original(fk, "a", "a")["missed"], 100.0)
        l = fm.rule_ledger(fk, "a")
        self.assertEqual((l["twice"], l["missed"]), (0.0, 0.0))


class PageFormulas(unittest.TestCase):
    """Test 2: the page script's formulas reproduce the printed three-decimal numbers."""
    CASES = [
        ("COPY", 3, 0.8, False, 0.896, 0.008),
        ("ORIGINAL", 3, 0.8, False, 0.000, 0.200),
        ("COPY", 3, 0.8, True, 0.640, 0.040),
        ("ORIGINAL", 3, 0.8, True, 0.000, 1.000),
        ("COPY", 3, 0.29, False, 0.204, 0.358),
        ("LEDGER", 3, 0.29, False, 0.000, 1.000),
        ("LEDGER", 3, 0.30, False, 0.000, 0.000),
        ("COPY", 2, 1.0, False, 1.000, 0.000),
    ]

    def test_cases(self):
        for rule, n, r, term, pd, pz in self.CASES:
            with self.subTest(rule=rule, n=n, r=r, term=term):
                got = fm.single(rule, n, r, term, False)
                self.assertAlmostEqual(round(got[0], 3), pd, places=9)
                self.assertAlmostEqual(round(got[1], 3), pz, places=9)


class SimulationVsFormulas(unittest.TestCase):
    """Test 3: simulation with fixed R within 0.01 of the formulas (100 000 forks)."""

    def test_fixed_r(self):
        for r, term in [(0.8, False), (0.8, True), (0.29, False), (0.5, False)]:
            with self.subTest(r=r, term=term):
                fk = fixed(3, r, shut_original=term)
                c = fm.rule_copy_all(fk, "a")
                pd, pz = fm.single("COPY", 3, r, term, False)
                self.assertLess(abs(c["twice"] / 100 - pd), 0.01)
                self.assertLess(abs(c["missed"] / 100 - pz), 0.01)
                o = fm.rule_original(fk, "a", "a")
                self.assertLess(abs(o["missed"] / 100 - fm.single("ORIGINAL", 3, r, term, False)[1]), 0.01)
                l = fm.rule_ledger(fk, "a")
                self.assertLess(abs(l["missed"] / 100 - fm.single("LEDGER", 3, r, term, False)[1]), 0.01)

    def test_threshold_exact_030(self):
        fk = fixed(3, 0.30)
        l = fm.rule_ledger(fk, "a")
        self.assertEqual((l["twice"], l["missed"]), (0.0, 0.0))
        c = fm.rule_copy_all(fk, "a")
        pd, pz = fm.single("COPY", 3, 0.30, False, False)
        self.assertLess(abs(c["twice"] / 100 - pd), 0.01)
        self.assertLess(abs(c["missed"] / 100 - pz), 0.01)

    def test_ledger_full_partition(self):
        self.assertEqual(fm.rule_ledger(fixed(3, 0.8), "a", p=1.0)["twice"], 100.0)


class OurRules(unittest.TestCase):
    """Tests 4 and 5."""

    def test_minimal(self):
        fk = fixed(2, 1.0)
        for a in (0.25, 0.5, 1.0):
            with self.subTest(a=a):
                r1 = fm.ours_R1(fk, a)
                self.assertLess(abs(r1["twice"] / 100 - a * a), 0.01)
                self.assertLess(abs(r1["not_on_time"] / 100 - (1 - a) ** 2), 0.01)
                self.assertEqual(r1["missed"], 0.0)
                rec = fm.ours_R1(fk, a, record=True)
                self.assertEqual((rec["twice"], rec["missed"]), (0.0, 0.0))
                self.assertLess(abs(rec["not_on_time"] / 100 - (1 - a) ** 2), 0.01)
                r2 = fm.ours_R2(fk)
                self.assertEqual((r2["twice"], r2["missed"]), (0.0, 0.0))

    def test_record_full_partition_equals_R1(self):
        fk = fm.Forks(20000, 5)
        for a in (0.25, 1.0):
            self.assertEqual(fm.ours_R1(fk, a, record=True, p=1.0)["twice"], fm.ours_R1(fk, a)["twice"])

    def test_R1_a1_equals_copy_all(self):
        fk = fm.Forks(20000, 7)
        self.assertEqual(fm.ours_R1(fk, 1.0)["twice"], fm.rule_copy_all(fk, "a")["twice"])
        # before the creditor's claim R1 at a = 1 misses exactly when copy all misses (R2' = copy all)
        self.assertEqual(fm.ours_R1(fk, 1.0)["not_on_time"], fm.rule_copy_all(fk, "a")["missed"])

    def test_no_surviving_debtor(self):
        fk = fixed(1, 1.0, shut_original=True, n=1000)
        self.assertEqual(fm.ours_R1(fk, 1.0)["missed"], 100.0)
        self.assertEqual(fm.ours_R2(fk)["missed"], 100.0)

    def test_record_holder_shut_down(self):
        # two copies, R = 1, a = 1, the old one is always shut down: whenever it reaffirmed first,
        # nobody pays on time (no handover) and the creditor collects; about half the payments
        fk = fixed(2, 1.0, shut_original=True, n=50000)
        rec = fm.ours_R1(fk, 1.0, record=True)
        self.assertLess(abs(rec["not_on_time"] / 100 - 0.5), 0.01)
        self.assertEqual((rec["twice"], rec["missed"]), (0.0, 0.0))


class Generator(unittest.TestCase):
    def test_reset_never_original_under_M1b(self):
        fk = fm.Forks(20000, 3, m1="b")
        self.assertFalse(np.any(fk.R[:, 0] == fm.R_RESET))

    def test_shutdown_never_reset_under_M2b(self):
        fk = fm.Forks(20000, 3, m1="a", m2="b")
        self.assertFalse(np.any((~fk.live) & (fk.R == fm.R_RESET)))

    def test_at_most_one_shut_and_one_reset(self):
        fk = fm.Forks(20000, 3, m1="a", m2="a")
        self.assertEqual((~fk.live).sum(1).max(), 1)
        self.assertEqual((fk.R == fm.R_RESET).sum(1).max(), 1)

    def test_M2b_without_reset_is_uniform(self):
        fk = fm.Forks(300000, 11, m1="b", m2="b", p_reset=0.0, p_shut=1.0)
        counts = (~fk.live).sum(0) / fk.F
        for c in counts:
            self.assertLess(abs(c - 1 / 3), 0.01)

    def test_random_control_wrong_is_assignment(self):
        # three branches: branch 1 is a reset (R 0.05) and shut down in every fork; a payment assigned to it
        # is missed, but still counts as assigned to a non-continuer ("wrong"), not as "wrong_paid"
        fk = fm.Forks(50000, 13, m1="b", m2="a", p_reset=0.0, p_shut=0.0)
        fk.R[:, 1] = fm.R_RESET
        fk.live[:, 1] = False
        r = fm.rule_random(fk, "a", "a", "a")
        self.assertLess(abs(r["wrong"] / 100 - 0.5), 0.01)       # stranger 1/4 + reset branch 1/4
        self.assertLess(abs(r["wrong_paid"] / 100 - 0.25), 0.01)  # only the stranger pays
        self.assertLess(abs(r["missed"] / 100 - 0.25), 0.01)

    def test_creditor_picks_live_copy(self):
        fk = fm.Forks(20000, 9)
        pick, ok = fk.creditor_pick()
        self.assertTrue(ok.all())
        self.assertTrue(fk.live[np.arange(fk.F)[:, None], pick].all())


if __name__ == "__main__":
    unittest.main()

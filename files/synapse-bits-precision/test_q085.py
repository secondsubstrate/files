"""Known-answer tests for analysis.py (no network, no data files)."""
import math
import random
import statistics as st
import tempfile
import unittest
from pathlib import Path

import analysis as A


class Formula(unittest.TestCase):
    def test_z(self):
        self.assertAlmostEqual(A.Z69, 1.0152, places=4)
        self.assertAlmostEqual(math.erf(A.erfinv(0.69)), 0.69, places=12)

    def test_paper_numbers(self):
        n = A.n_levels(60, 0.083)
        self.assertAlmostEqual(n, 26.3, places=1)            # Bartol et al., Methods: N = 26.3
        self.assertAlmostEqual(A.bits(n), 4.72, places=2)    # bits = 4.72

    def test_bromer_2018_numbers(self):
        # Bromer et al. PNAS 2018 with the same formula: CV 0.46, range 73.3 -> 6.5 levels; CV 0.26, range 236.2 -> 12.9
        self.assertAlmostEqual(A.n_levels(73.3, 0.46), 6.5, places=1)
        self.assertAlmostEqual(A.n_levels(236.2, 0.26), 12.9, places=1)

    def test_log_variant_matches_for_small_cv(self):
        self.assertAlmostEqual(A.n_levels(60, 0.001) / A.n_levels_log(60, 0.001), 1, places=2)

    def test_pair_cv(self):
        self.assertAlmostEqual(A.pair_cv([1, 3]), 0.5)        # |a-b|/(a+b)
        self.assertAlmostEqual(A.pair_cv([2, 2, 2]), 0.0)


class Stats(unittest.TestCase):
    def test_percentile_numpy_linear(self):
        xs = [1, 2, 3, 4, 5]
        self.assertEqual(A.percentile(xs, 50), 3)
        self.assertAlmostEqual(A.percentile(xs, 10), 1.4)
        self.assertEqual(A.percentile(xs, 100), 5)

    def test_orderstat_coverage(self):
        self.assertAlmostEqual(A.median_ci_orderstat(10, 2), 1 - 22 / 1024)
        self.assertAlmostEqual(A.median_ci_orderstat(10, 3), 1 - 112 / 1024)

    def test_chi2(self):
        self.assertAlmostEqual(A.chi2_ppf(0.025, 9), 2.7004, places=3)
        self.assertAlmostEqual(A.chi2_ppf(0.975, 9), 19.0228, places=3)
        self.assertAlmostEqual(A.chi2_ppf(0.5, 2), 2 * math.log(2), places=6)

    def test_bootstrap_brackets_median(self):
        xs = [0.02, 0.04, 0.05, 0.06, 0.08, 0.09, 0.12, 0.13, 0.26, 0.70]
        lo, hi = A.bootstrap_median(xs, random.Random(1), nboot=2000)
        self.assertLess(lo, st.median(xs))
        self.assertGreater(hi, st.median(xs))
        self.assertGreaterEqual(lo, min(xs))
        self.assertLessEqual(hi, max(xs))


class Parsing(unittest.TestCase):
    def test_axon_regions(self):
        blob = (b"\x00\x01OBa001\x00regions\x00d000p_axb127\x00d000p_sy127\x00d004p_sy071\x00"
                b"OBd000p_sy127\x00d000p_sy127\x00"          # spine object: its own name is not an axon region
                b"OBa002\x00\x02d000p_sy128PM\x00MEa002\x00d000p_sy999\x00")
        m = A.axon_of_synapse(blob)
        self.assertEqual(m["d000p_sy127"], {"a001"})
        self.assertEqual(m["d004p_sy071"], {"a001"})
        self.assertEqual(m["d000p_sy128PM"], {"a002"})
        self.assertNotIn("d000p_sy999", m)

    def test_groups_and_pairs(self):
        syn2ax = {"d000p_sy001": {"a001"}, "d000p_sy002": {"a001"}, "d001p_sy003": {"a001"},
                  "d000p_sy010": {"a002"}, "d000p_sy011": {"a002"}}
        g = A.find_groups(syn2ax)
        self.assertEqual(g, {("a001", "d000p"): ["d000p_sy001", "d000p_sy002"],
                             ("a002", "d000p"): ["d000p_sy010", "d000p_sy011"]})
        t = {"d000p_sy001": (0.01, False), "d000p_sy002": (0.012, False),
             "d000p_sy010": (0.02, False), "d000p_sy011": (0.0, True)}
        pairs, trip, dropped = A.select_pairs(g, [t, t, t, t])
        self.assertEqual(pairs, [("a001", ("d000p_sy001", "d000p_sy002"))])
        self.assertEqual(dropped, [("a002", ["d000p_sy010", "d000p_sy011"], ["d000p_sy011"])])

    def test_read_trial(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.dat"
            p.write_text("# sy pre_post spine_vol head_vol exclude\nd000p_sy002 True 0.03 0.028 False\n"
                         "d000p_sy131P True 0.1 -0.0498 True\n")
            t = A.read_trial(p)
            self.assertEqual(t["d000p_sy002"], (0.028, False))
            self.assertEqual(t["d000p_sy131P"], (-0.0498, True))

    def test_sha_check(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x"
            p.write_bytes(b"abc")
            self.assertEqual(A.sha256(p), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
            with self.assertRaises(SystemExit):
                A.fetch("http://invalid.invalid/", p, "0" * 64)


if __name__ == "__main__":
    unittest.main()

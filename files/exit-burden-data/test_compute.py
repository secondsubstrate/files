#!/usr/bin/env python3
"""Tests for compute.py: python3 -I test_compute.py (run from this folder)."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compute


class T(unittest.TestCase):
    def test_slope_exact_line(self):
        self.assertAlmostEqual(compute.ols_slope([1, 2, 3, 4], [10, 12, 14, 16]), 2.0)

    def test_slope_negative(self):
        self.assertAlmostEqual(compute.ols_slope([2020, 2021, 2022], [60, 50, 40]), -10.0)

    def test_slope_errors(self):
        with self.assertRaises(ValueError):
            compute.ols_slope([1], [1])
        with self.assertRaises(ValueError):
            compute.ols_slope([1, 1], [1, 2])

    def test_summary_tail(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as fh:
            fh.write("state,year,burden_pct\n")
            for y in range(2000, 2010):
                fh.write(f"X,{y},{10 + 2 * (y - 2000) if y < 2004 else 40 - (y - 2004)}\n")
        s = compute.summarise(compute.load(fh.name))[0]
        os.unlink(fh.name)
        self.assertEqual(s["n_years"], 10)
        self.assertEqual(s["tail_years"], "2004-2009")
        self.assertAlmostEqual(s["slope_tail"], -1.0)
        self.assertGreater(s["slope_all"], 0)

    def test_real_table_if_present(self):
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "table.csv")
        if not os.path.exists(p):
            self.skipTest("table.csv absent")
        ser = compute.load(p)
        self.assertEqual(len(ser["Oregon"]), 28)
        self.assertEqual(len(ser["Washington"]), 16)
        self.assertEqual(dict(ser["Oregon"])[2000], 63.0)


if __name__ == "__main__":
    unittest.main()

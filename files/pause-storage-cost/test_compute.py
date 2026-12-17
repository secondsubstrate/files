import math
import unittest

import compute


class T(unittest.TestCase):
    def test_units(self):
        self.assertEqual(compute.to_tb("2", "PB"), 2000)
        self.assertEqual(compute.to_tb("1.4", "ZB"), 1.4e9)
        self.assertEqual(compute.to_tb("10", "EB"), 1e7)
        self.assertIsNone(compute.to_tb("", ""))

    def test_year_cost(self):
        # 1 TB at $0.00099/GB-month: 1000 * 0.00099 * 12 = $11.88 per year
        self.assertAlmostEqual(compute.usd_per_year(1), 11.88)
        # Binder's check: 10 EB at ~$20/TB-month for one year ~ $2.4B
        self.assertAlmostEqual(compute.usd_per_year(1e7, 0.020), 2.4e9)
        # Collins et al.: 205.7 EB at $11/TB (one-time) ~ $2,262,700,000
        self.assertAlmostEqual(205.7e6 * 11, 2_262_700_000)

    def test_ai_impacts_hourly(self):
        # $300-$3000 over five years of hours: $0.007-$0.07 per hour (footnote 1)
        h = 5 * 365 * 24
        self.assertAlmostEqual(300 / h, 0.00685, places=4)
        self.assertAlmostEqual(3000 / h, 0.0685, places=3)

    def test_orders(self):
        self.assertAlmostEqual(compute.orders(10, 1.4e9), math.log10(1.4e8))

    def test_main_runs(self):
        res = compute.main()
        self.assertEqual(len(res), 20)


if __name__ == "__main__":
    unittest.main()

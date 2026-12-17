import unittest
from compare import main_measure, other_measures, within, read, check


class T(unittest.TestCase):
    def test_within(self):
        self.assertTrue(within(1.04, 1.0)); self.assertFalse(within(1.06, 1.0))

    def test_main_measure_synthetic(self):
        rows = [dict(source="synapse detector", comparison="FlyWire unfiltered vs Buhmann", map_distance="0.05"),
                dict(source="synapse detector", comparison="FlyWire Princeton vs Buhmann", map_distance="0.1"),
                dict(source="between flies", comparison="male CNS vs hemibrain", map_distance="0.2"),
                dict(source="between flies", comparison="x", map_distance="0.1")]
        m = main_measure(rows)
        self.assertEqual(m["min_fly"], 0.1); self.assertEqual(m["ratios"], [0.5, 1.0])

    def test_other_measures_synthetic(self):
        r = lambda s, v: dict(source=s, weight_dissim_tuned=v, jaccard_tuned=v, share_dist=v)
        lo, hi, _ = other_measures([r("synapse detector", "1"), r("synapse detector", "3"), r("between flies", "2"), r("between flies", "4")])
        self.assertEqual((lo, hi), (0.5, 1.5))

    def test_recorded_run_passes(self):
        self.assertTrue(check())


if __name__ == "__main__":
    unittest.main()

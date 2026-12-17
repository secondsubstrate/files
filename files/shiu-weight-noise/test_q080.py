"""Tests of the noise model and the flip analysis (python -m unittest test_q080)."""

import math
import unittest

import numpy as np

import analyze
import noise


class Sigma(unittest.TestCase):
    def test_value_from_published_table(self):
        self.assertAlmostEqual(noise.sigma(), 0.7132, places=4)

    def test_rejects_other_file(self):
        with self.assertRaises(SystemExit):
            noise.sigma(noise.HERE / "noise.py")


class FlySigma(unittest.TestCase):
    def test_arm_sigmas(self):
        self.assertAlmostEqual(noise.arm_sigma("A"), noise.sigma())
        self.assertAlmostEqual(noise.arm_sigma("B"), noise.sigma())
        self.assertAlmostEqual(noise.arm_sigma("F"), 1.1231, places=4)
        self.assertAlmostEqual(noise.arm_sigma("H"), 0.8921, places=4)
        with self.assertRaises(ValueError):
            noise.arm_sigma("C")

    def test_fly_arms_are_arm_a_with_their_sigma(self):
        n = np.array([1, 7, 30])
        for arm in "FH":
            np.testing.assert_array_equal(noise.factors(arm, n, 0.9, np.random.default_rng(5)),
                                          noise.factors("A", n, 0.9, np.random.default_rng(5)))
        self.assertEqual({noise.seed(a, 1) for a in "ABFH"}.__len__(), 4)


class Factors(unittest.TestCase):
    def test_arm_a_lognormal_mean_one(self):
        f = noise.factors("A", np.ones(400_000, dtype=int), 0.7132, np.random.default_rng(1))
        self.assertTrue((f > 0).all())
        self.assertAlmostEqual(f.mean(), 1.0, delta=0.01)
        self.assertAlmostEqual(np.log(f).std(), 0.7132, delta=0.005)
        self.assertAlmostEqual(np.log(f).mean(), -0.7132 ** 2 / 2, delta=0.005)

    def test_arm_a_ignores_synapse_count(self):
        a = noise.factors("A", np.full(1000, 1), 0.5, np.random.default_rng(7))
        b = noise.factors("A", np.full(1000, 50), 0.5, np.random.default_rng(7))
        np.testing.assert_array_equal(a, b)

    def test_arm_b_averages_over_synapses(self):
        s = 0.7132
        n = np.array([1] * 100_000 + [25] * 100_000)
        f = noise.factors("B", n, s, np.random.default_rng(2))
        self.assertTrue((f > 0).all())
        self.assertAlmostEqual(f.mean(), 1.0, delta=0.01)
        sd1 = math.sqrt(math.exp(s * s) - 1)  # sd of one mean-1 lognormal factor
        self.assertAlmostEqual(f[:100_000].std(), sd1, delta=0.03)
        self.assertAlmostEqual(f[100_000:].std(), sd1 / 5, delta=0.01)

    def test_arm_b_single_synapse_equals_own_factor(self):
        s = 0.3
        f = noise.factors("B", np.array([1, 1, 1]), s, np.random.default_rng(3))
        z = np.random.default_rng(3).standard_normal(3)
        np.testing.assert_allclose(f, np.exp(s * z - s * s / 2))

    def test_arm_b_grouping_by_hand(self):
        s = 0.4
        f = noise.factors("B", np.array([2, 3]), s, np.random.default_rng(4))
        e = np.exp(s * np.random.default_rng(4).standard_normal(5) - s * s / 2)
        np.testing.assert_allclose(f, [e[:2].mean(), e[2:].mean()])

    def test_rejects_zero_synapses_and_unknown_arm(self):
        with self.assertRaises(ValueError):
            noise.factors("A", np.array([0, 2]), 0.5, np.random.default_rng(0))
        with self.assertRaises(ValueError):
            noise.factors("C", np.array([1]), 0.5, np.random.default_rng(0))


class Perturb(unittest.TestCase):
    def test_sign_kept_and_reproducible(self):
        import pandas as pd
        df = pd.DataFrame({"Presynaptic_Index": [0, 1, 2], "Postsynaptic_Index": [1, 2, 0],
                           noise.WEIGHT: [5, -3, 1]})
        out, f = noise.perturb(df, "A", 1, 0.7)
        out2, _ = noise.perturb(df, "A", 1, 0.7)
        other, _ = noise.perturb(df, "A", 2, 0.7)
        np.testing.assert_array_equal(np.sign(out[noise.WEIGHT]), [1, -1, 1])
        np.testing.assert_allclose(out[noise.WEIGHT], np.array([5, -3, 1]) * f)
        np.testing.assert_array_equal(out[noise.WEIGHT], out2[noise.WEIGHT])
        self.assertFalse(np.allclose(out[noise.WEIGHT], other[noise.WEIGHT]))
        self.assertEqual(list(df[noise.WEIGHT]), [5, -3, 1])  # the input table is not changed

    def test_seeds_distinct(self):
        seeds = {noise.seed(a, k) for a in "AB" for k in range(1, 9)}
        self.assertEqual(len(seeds), 16)


class Flips(unittest.TestCase):
    REF = {"a": 100, "b": 2, "c": 1, "d": 0, "e": 60}
    LAB = {"a": 1, "b": 1, "c": 0, "d": 1, "e": 0}

    def test_prediction_thresholds(self):
        self.assertEqual([analyze.predicted(s, 2) for s in (0, 1, 2, 3)], [False, False, True, True])

    def test_flip_counts_by_hand(self):
        draw = {"a": 90, "b": 1, "c": 5, "d": 0, "e": 60}
        r = analyze.draw_summary(draw, self.REF, self.LAB, 2)
        self.assertEqual((r["flips"], r["lost"], r["gained"], r["predicted"]), (2, 1, 1, 3))
        # predictions a+, b-, c+, d-, e+ against labels 1,1,0,1,0: only a is correct
        self.assertEqual(r["correct"], 1)
        self.assertEqual(r["flipped_types"], ["b", "c"])

    def test_no_flips_against_itself(self):
        r = analyze.draw_summary(self.REF, self.REF, self.LAB, 2)
        self.assertEqual((r["flips"], r["correct"]), (0, 3))  # a, b, c correct

    def test_threshold_changes_flips(self):
        draw = {"a": 59, "b": 2, "c": 0, "d": 0, "e": 61}
        self.assertEqual(analyze.draw_summary(draw, self.REF, self.LAB, 60)["flips"], 1)
        self.assertEqual(analyze.draw_summary(draw, self.REF, self.LAB, 1)["flips"], 1)
        self.assertEqual(analyze.draw_summary(draw, self.REF, self.LAB, 2)["flips"], 0)

    def test_stable_flips(self):
        flips = {"A1": {"x"}, "A2": {"x", "y"}, "A3": {"x"}, "A4": {"y"}, "C1": {"y"}, "C2": set()}
        # x: 3 of 4 A draws, no C -> stable; y: 2 of 4 and in a C draw -> not
        self.assertEqual(analyze.stable_flips(flips), ["x"])
        flips["C2"] = {"x"}
        self.assertEqual(analyze.stable_flips(flips), [])

    def test_reading_rule(self):
        self.assertIn("no more predictions than a rerun", analyze.reading("A", [1, 2, 2, 1], [2, 0], [101] * 4))
        t = analyze.reading("A", [5, 7, 6, 9], [2, 0], [99, 93, 92, 95])
        self.assertIn("about 6.5 of the 106", t)
        self.assertIn("at most 2", t)
        self.assertIn("falls to the constant answer in 1 of the 4 draws", t)
        self.assertIn("stays ahead", analyze.reading("B", [5], [2], [93]))

    def test_incomplete(self):
        self.assertTrue(analyze.incomplete(["A1", "A2", "A3", "C1", "C2"]))
        self.assertFalse(analyze.incomplete(["A1", "A2", "A3", "A4", "C1", "C2"]))


if __name__ == "__main__":
    unittest.main()

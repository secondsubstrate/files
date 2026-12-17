"""Known-answer tests for addendum_b.py (Q-086b)."""
import math
import random
import unittest

import addendum_b as B


class TestQ086b(unittest.TestCase):
    def test_em_recovers_two_components(self):
        rng = random.Random(1)
        xs = [rng.gauss(-3.4, 0.5) for _ in range(1400)] + [rng.gauss(-1.9, 0.55) for _ in range(600)]
        (w, m1, s1, m2, s2), ll = B.fit_mixture(xs, random.Random(2))
        self.assertAlmostEqual(w, 0.3, delta=0.05)
        self.assertAlmostEqual(m1, -3.4, delta=0.1)
        self.assertAlmostEqual(m2, -1.9, delta=0.15)
        self.assertAlmostEqual(s1, 0.5, delta=0.08)
        self.assertGreater(ll, B.loglik1(xs))

    def test_threshold_equal_components(self):
        # equal weights and SDs: threshold at the midpoint
        self.assertAlmostEqual(B.threshold(0.5, 0.0, 1.0, 2.0, 1.0), 1.0, places=9)
        # heavier S weight moves the threshold towards L
        self.assertGreater(B.threshold(0.3, 0.0, 1.0, 2.0, 1.0), 1.0)

    def test_mi_table(self):
        self.assertAlmostEqual(B.mi_table_bits([[50, 0], [0, 50]]), 1.0, places=12)
        self.assertAlmostEqual(B.mi_table_bits([[25, 25], [25, 25]]), 0.0, places=12)
        # hand value: p = [[0.4, 0.1], [0.1, 0.4]] -> 1 - H(0.2)
        h = -(0.2 * math.log2(0.2) + 0.8 * math.log2(0.8))
        self.assertAlmostEqual(B.mi_table_bits([[40, 10], [10, 40]]), 1 - h, places=12)

    def test_mirrored_table_symmetric(self):
        t = B.mirrored_table([0, 0, 1, 1, 0], [0, 1, 1, 0, 1])
        self.assertEqual(t[0][1], t[1][0])
        self.assertEqual(sum(map(sum, t)), 10)

    def test_latent_mi_matches_table(self):
        p = {(0, 0): 0.4, (0, 1): 0.1, (1, 0): 0.1, (1, 1): 0.4}
        self.assertAlmostEqual(B.mi_from_joint(p), B.mi_table_bits([[40, 10], [10, 40]]), places=12)

    def test_phi(self):
        self.assertAlmostEqual(B.phi([[40, 10], [10, 40]]), 0.6, places=12)

    def test_shuffle_within_keeps_strata(self):
        vals = list(range(20))
        strata = [i % 3 for i in range(20)]
        out = B.shuffle_within(vals, strata, random.Random(3))
        for s in range(3):
            self.assertEqual(sorted(v for v, t in zip(out, strata) if t == s),
                             sorted(v for v, t in zip(vals, strata) if t == s))
        self.assertNotEqual(out, vals)


if __name__ == "__main__":
    unittest.main()

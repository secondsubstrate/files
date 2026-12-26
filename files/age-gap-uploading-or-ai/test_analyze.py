"""Run from this folder: python3 -m unittest test_analyze"""
import unittest

import numpy as np
from analyze import decide, slopes


class TestAnalysis(unittest.TestCase):
    def test_known_difference(self):
        # Balanced design: age and trust independent even with unequal weights.
        a = np.array([[20, 5, 1, 1], [20, 5, 7, 3], [60, 1, 1, 1], [60, 1, 7, 3]])
        u, t = slopes(a)
        np.testing.assert_allclose([u, t, u-t], [-1, 0, -1], atol=1e-14)
        a[0, 3] = 5
        expanded = np.repeat(a, a[:, 3], axis=0)
        expanded[:, 3] = 1
        np.testing.assert_allclose(slopes(a), slopes(expanded))

    def test_boundaries(self):
        self.assertEqual(decide(-.049, -.099, .04), "shared gap")
        for d, l, h in [(.05, -.01, .09), (0, -.1, .04), (.1, 0, .2), (-.08, -.12, -.04)]:
            self.assertEqual(decide(d, l, h), "can't tell")
        self.assertEqual(decide(-.10, -.18, -.02), "uploading has its own gap")

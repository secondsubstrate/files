"""Unit tests for Q-037 on synthetic data (no downloaded inputs needed)."""
import unittest

import numpy as np

import analysis as an
import stats as st


def synthetic(effect, n_stim=60, n_resp=60, seed=0):
    """Response depends on distance (non-linearly) and, with weight `effect`, on contact."""
    rng = np.random.default_rng(seed)
    stim = np.repeat(np.arange(n_stim), n_resp)
    dist = rng.uniform(1, 60, len(stim))
    contact = np.exp(-dist / 10) * rng.lognormal(0, 1, len(stim)) * (rng.random(len(stim)) < 0.5)
    resp = 2 * np.exp(-dist / 8) + effect * np.log1p(50 * contact) + rng.normal(0, 0.3, len(stim))
    return resp, contact, dist, stim


class TestSpline(unittest.TestCase):
    def test_linear_beyond_last_knot(self):
        knots = [1, 2, 3, 4, 5]
        x = np.array([6.0, 7.0, 8.0, 9.0])
        B = st.rcs_basis(x, knots)
        self.assertTrue(np.allclose(np.diff(B, 2, axis=0), 0, atol=1e-9))

    def test_zero_below_first_knot(self):
        B = st.rcs_basis(np.array([0.0, 0.5]), [1, 2, 3, 4, 5])
        self.assertTrue(np.allclose(B[:, 1:], 0))


class TestPartial(unittest.TestCase):
    def test_distance_confound_removed(self):
        resp, contact, dist, stim = synthetic(effect=0.0)
        from scipy.stats import spearmanr
        self.assertGreater(spearmanr(resp, contact).statistic, 0.05)  # raw association is confounded
        r = st.partial_rank(resp, contact, dist, stim, st.knots_for(dist, st.KNOTS5), n_boot=200)
        self.assertLess(r["lo"], 0)
        self.assertGreater(r["hi"], 0)

    def test_real_effect_detected(self):
        resp, contact, dist, stim = synthetic(effect=0.3)
        r = st.partial_rank(resp, contact, dist, stim, st.knots_for(dist, st.KNOTS5), n_boot=200)
        self.assertGreater(r["lo"], 0)
        self.assertEqual(r["n_clusters"], 60)

    def test_deterministic(self):
        resp, contact, dist, stim = synthetic(effect=0.1)
        k = st.knots_for(dist, st.KNOTS5)
        self.assertEqual(st.partial_rank(resp, contact, dist, stim, k, n_boot=50),
                         st.partial_rank(resp, contact, dist, stim, k, n_boot=50))


class TestVerdict(unittest.TestCase):
    def v(self, a, b):
        return st.verdict({"lo": a[0], "hi": a[1]}, {"lo": b[0], "hi": b[1]})

    def test_rules(self):
        self.assertEqual(self.v((0.01, 0.08), (0.02, 0.09)), "replicated")
        self.assertEqual(self.v((-0.02, 0.03), (-0.01, 0.035)), "not replicated (effect as large as 0.04 excluded)")
        self.assertEqual(self.v((-0.02, 0.06), (-0.01, 0.03)), "not replicated")
        self.assertEqual(self.v((-0.08, -0.01), (-0.07, -0.02)), "opposite sign")
        self.assertEqual(self.v((0.01, 0.08), (-0.02, 0.05)), "mixed")
        self.assertTrue(self.v((-0.15, 0.15), (-0.2, 0.1)).startswith("kill-b"))

    def test_ravi_in_ci(self):
        self.assertTrue(st.consistent_with_ravi({"lo": 0.0, "hi": 0.05}))
        self.assertFalse(st.consistent_with_ravi({"lo": 0.05, "hi": 0.1}))


class TestNames(unittest.TestCase):
    def test_zero_pad(self):
        self.assertEqual(st.to_brittin("VB1"), "VB01")
        self.assertEqual(st.to_brittin("VB10"), "VB10")
        self.assertEqual(st.to_brittin("ASEL"), "ASEL")
        self.assertEqual(st.to_brittin("AS1"), "AS01")
        self.assertEqual(st.to_brittin("AVAL"), "AVAL")


class TestContacts(unittest.TestCase):
    def test_contact_sum_both_orders(self):
        import tempfile
        xml = ("<data><layer name='a'><area><cell1>A</cell1><cell2>B</cell2><index1>0</index1><index2>0</index2>"
               "<adjacency>100</adjacency></area><area><cell1>B</cell1><cell2>A</cell2><index1>1</index1>"
               "<index2>0</index2><adjacency>50</adjacency></area></layer><layer name='b'><area><cell1>A</cell1>"
               "<cell2>C</cell2><index1>0</index1><index2>0</index2><adjacency>10</adjacency></area></layer></data>")
        with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False) as f:
            f.write(xml)
        contacts, cells = an.read_contacts(f.name)
        self.assertEqual(cells, {"A", "B", "C"})
        C = an.contact_matrix(["A", "B", "C"], contacts)
        self.assertAlmostEqual(C[0, 1], 150 * 4.5e-4)
        self.assertAlmostEqual(C[1, 0], C[0, 1])
        self.assertEqual(C[1, 2], 0.0)


class TestWeightedSynapses(unittest.TestCase):
    """S8 (PROTOCOL.md addendum of 2026-12-08)."""

    def counts(self, text):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("pre\tpost\ttype\tsynapses\n" + text)
        return an.read_synapse_counts(f.name)

    def test_read_counts(self):
        chem, gap, names = self.counts("A\tB\tchemical\t3\nB\tA\tchemical\t1\nA\tB\telectrical\t2\n"
                                       "B\tA\telectrical\t5\nC\tA\telectrical\t4\n")
        self.assertEqual(chem, {("A", "B"): 3, ("B", "A"): 1})
        self.assertEqual(gap, {frozenset("AB"): 5, frozenset("AC"): 4})  # larger of the two directions
        self.assertEqual(names, {"A", "B", "C"})

    def test_unknown_type_rejected(self):
        with self.assertRaises(ValueError):
            self.counts("A\tB\tpeptide\t1\n")

    def test_pair_columns_direction_mean_and_observed(self):
        d1 = self.counts("A\tB\tchemical\t4\nA\tC\telectrical\t2\n")
        d2 = self.counts("A\tB\tchemical\t2\nB\tA\tchemical\t10\nC\tC\tchemical\t1\n")
        # ordered pairs (stimulated, responding): (A, B), (B, A), (A, C), (A, D)
        W = an.weighted_synapses(["B", "A", "C", "D"], ["A", "B", "A", "A"], [d1, d2])
        self.assertEqual(list(W["chem_ji"]), [3.0, 5.0, 0.0, 0.0])  # stimulated -> responding, mean of two datasets
        self.assertEqual(list(W["chem_ij"]), [5.0, 3.0, 0.0, 0.0])
        self.assertEqual(list(W["gap"]), [0.0, 0.0, 1.0, 0.0])
        self.assertEqual(list(W["observed"]), [True, True, True, False])  # D is in neither file

    def test_reading_rule(self):
        r = lambda a, b: st.weighted_reading({"lo": a[0], "hi": a[1]}, {"lo": b[0], "hi": b[1]})  # noqa: E731
        self.assertTrue(r((-0.02, 0.035), (-0.019, 0.0399)).startswith("unchanged"))
        self.assertEqual(r((-0.02, 0.035), (-0.019, 0.0401)), "0.04 not excluded")
        self.assertEqual(r((0.001, 0.06), (0.002, 0.07)), "contact adds beyond weighted synapses")
        self.assertEqual(r((0.001, 0.06), (-0.002, 0.07)), "mixed")

    def test_count_reading_rule(self):
        r = lambda a, b: st.count_reading({"lo": a[0], "hi": a[1]}, {"lo": b[0], "hi": b[1]})  # noqa: E731
        self.assertTrue(r((-0.01, 0.03), (-0.02, 0.04)).startswith("consistent"))
        self.assertEqual(r((0.001, 0.03), (0.002, 0.04)), "synapse counts add beyond contact")
        self.assertEqual(r((-0.05, -0.01), (-0.04, -0.002)), "opposite sign")
        self.assertEqual(r((0.001, 0.03), (-0.002, 0.04)), "mixed")

    def test_count_control_removes_what_a_mask_leaves(self):
        """If the response follows the number of synapses and contact goes with that number, a 0/1 control
        leaves a contact association and the log-count control removes it."""
        rng = np.random.default_rng(1)
        stim = np.repeat(np.arange(60), 60)
        n = len(stim)
        dist = rng.uniform(1, 60, n)
        count = rng.choice([0, 2, 8], n, p=[0.7, 0.15, 0.15])  # evenly spaced in log(1 + count)
        contact = count * rng.lognormal(0, 0.3, n) + (rng.random(n) < 0.2) * rng.lognormal(-2, 0.5, n)
        resp = 0.4 * np.log1p(count) + rng.uniform(0, 3, n)  # wide uniform noise: ranks are close to linear in resp
        k = st.knots_for(dist, st.KNOTS5)
        mask = st.partial_rank(resp, contact, dist, stim, k, extra=((count > 0).astype(float),), n_boot=200)
        logc = st.partial_rank(resp, contact, dist, stim, k, extra=(np.log1p(count),), n_boot=200)
        self.assertGreater(mask["lo"], 0)
        self.assertLess(logc["lo"], 0)
        self.assertGreater(logc["hi"], 0)
        self.assertLess(abs(logc["rho"]), mask["rho"] / 3)


if __name__ == "__main__":
    unittest.main()

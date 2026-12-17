"""Unit tests for Q-075 on synthetic data (no downloaded inputs needed)."""
import unittest

import numpy as np

import analysis as an
import stats as st


class TestSpontMatrix(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.ids = ["A", "B", "C", "D"]
        self.x = rng.normal(size=(200, 4))
        self.x[:, 1] += self.x[:, 0]
        self.y = rng.normal(size=(150, 3))

    def test_mean_over_recordings_and_as_written(self):
        recs = [(self.x, ["A", "B", "", "glia"]), (self.y, ["B", "A", "C"])]
        S = st.spont_matrix(recs, self.ids)
        r1 = np.corrcoef(self.x.T)[0, 1]
        r2 = np.corrcoef(self.y.T)[1, 0]
        self.assertAlmostEqual(S[0, 1], (r1 + r2) / 2)
        self.assertAlmostEqual(S[0, 1], S[1, 0])
        self.assertAlmostEqual(S[0, 2], np.corrcoef(self.y.T)[1, 2])  # seen in one recording
        self.assertTrue(np.isnan(S[3]).all())  # D never labelled; unknown labels dropped
        W = st.spont_matrix(recs, self.ids, as_written=True)
        self.assertAlmostEqual(W[0, 1], (r1 + r2) / 3)
        self.assertAlmostEqual(W[0, 2], S[0, 2] / 2)

    def test_duplicate_label_averages_combinations(self):
        S = st.spont_matrix([(self.x, ["A", "B", "B", ""])], self.ids)
        r = np.corrcoef(self.x.T)
        self.assertAlmostEqual(S[0, 1], (r[0, 1] + r[0, 2]) / 2)


class TestKernels(unittest.TestCase):
    def test_eval_and_stimulus(self):
        t = st.TIME
        k = st.eval_kernel([0.5, 2.0, 0, 0, 0.3, -1.0, 1, 0], t)
        self.assertTrue(np.allclose(k, 2 * np.exp(-0.5 * t) - t * np.exp(-0.3 * t)))
        s = st.stimulus(t)
        self.assertAlmostEqual(s[0], 0.0)
        self.assertAlmostEqual(np.trapezoid(st.stimulus(np.linspace(0, 400, 40001)), dx=0.01), 1.0, places=3)

    def test_convolution_matches_closed_form(self):
        t = np.linspace(0, 20, 2001)
        out = st.causal_convolve(np.exp(-1.0 * t), np.exp(-2.0 * t), t[1] - t[0])
        self.assertTrue(np.allclose(out, np.exp(-t) - np.exp(-2 * t), atol=1e-4))

    def test_responses_mask_and_symmetrise(self):
        N = 3
        empty = np.array([])
        kp = [[np.array([0.5 + 0.1 * i, 1.0, 0, 0]) for _ in range(N)] for i in range(N)]
        kp[2][0] = empty
        q = np.full((N, N), 0.01)
        q[1, 2] = 0.5
        R = st.responses(kp, q)
        self.assertTrue(np.isnan(R[2, 0]).all() and np.isnan(R[1, 2]).all())
        self.assertFalse(np.isnan(R[0, 1]).any())
        C = np.array([[1.0, 0.4, 0.2], [0.6, 1.0, 0.8], [0.3, 0.5, 1.0]])
        observed = np.ones((N, N), bool)
        observed[2, 0] = False
        Sy = st.symmetrise(C, q, observed)
        self.assertAlmostEqual(Sy[0, 1], 0.5)  # both directions
        self.assertAlmostEqual(Sy[1, 2], 0.25)  # [1, 2] has q > 0.05: counted as 0
        self.assertAlmostEqual(Sy[0, 2], 0.1)  # [2, 0] never observed
        q[2, 1] = 0.9
        self.assertTrue(np.isnan(st.symmetrise(C, q, observed)[1, 2]))

    def test_driver_corr_flat_response_is_nan(self):
        R = np.zeros((3, 1, 5))
        R[0, 0] = [0, 1, 2, 3, 4]
        R[1, 0] = [0, 2, 4, 6, 9]
        D = st.driver_corr(R, 0)
        self.assertGreater(D[0, 1], 0.99)
        self.assertTrue(np.isnan(D[0, 2]))

    def test_top_drivers(self):
        self.assertEqual(st.top_drivers(np.array([0.1, np.nan, 0.9, 0.5, -0.2]), 2), [3, 2])
        self.assertEqual(st.top_drivers(np.array([np.nan, 0.3]), 6), [1])


class TestWeighted(unittest.TestCase):
    def test_weighted_pearson_equals_replication(self):
        rng = np.random.default_rng(1)
        x, y = rng.normal(size=30), rng.normal(size=30)
        w = rng.integers(0, 4, 30)
        self.assertAlmostEqual(st.pearson(x, y, w), st.pearson(np.repeat(x, w), np.repeat(y, w)))

    def test_weighted_partial_equals_replication(self):
        rng = np.random.default_rng(2)
        d = rng.uniform(1, 50, 80)
        x, y = rng.normal(size=80) + d / 10, rng.normal(size=80) - d / 20
        w = rng.integers(0, 3, 80)
        X = st.design(d, np.percentile(d, st.KNOTS4))
        rep = np.repeat(np.arange(80), w)
        self.assertAlmostEqual(st.partial(y, x, X, w), st.partial(y[rep], x[rep], X[rep]), places=8)

    def test_node_weights(self):
        a, b = np.array([0, 0, 1, 5]), np.array([1, 2, 2, 0])
        ws = list(st.node_weights(a, b, {0, 1, 2}, n_boot=200, seed=3))
        self.assertTrue(all(w[3] == 0 for w in ws))  # neuron 5 is not resampled
        self.assertTrue(all(w.sum() <= 3 for w in ws))  # multiplicities sum to 3: at most 3 from products
        self.assertTrue(np.array_equal(ws[0], next(st.node_weights(a, b, {0, 1, 2}, n_boot=1, seed=3))))
        self.assertGreater(np.mean([w[0] for w in ws]), 0.3)

    def test_intervals(self):
        self.assertEqual(list(st.interval_index([0, 9.99, 10, 14.9, 15, 80])), [0, 0, 1, 1, 2, 2])


class TestCrossValidation(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(4)
        n = 30
        self.a, self.b = np.triu_indices(n, 1)
        self.dist = rng.uniform(1, 60, len(self.a))
        self.y = np.exp(-self.dist / 10) + rng.normal(0, 0.1, len(self.a))
        self.folds = st.neuron_folds(range(n))
        self.knots = np.percentile(self.dist, st.KNOTS4)

    def test_folds(self):
        self.assertEqual(sorted(np.bincount(list(self.folds.values()))), [6] * 5)
        self.assertEqual(self.folds, st.neuron_folds(range(30)))

    def test_spline_predicts_and_does_not_see_its_own_pair(self):
        p = st.cv_spline(self.y, self.dist, self.a, self.b, self.folds, self.knots)
        self.assertGreater(st.pearson(p, self.y), 0.8)
        fa = np.array([self.folds[x] for x in self.a])
        fb = np.array([self.folds[x] for x in self.b])
        k = int(np.where(fa == fb)[0][0])  # both neurons in one fold: a single model predicts this pair
        y2 = self.y.copy()
        y2[(fa == fa[k]) | (fb == fa[k])] += 100  # every pair with a neuron in that fold, pair k included
        p2 = st.cv_spline(y2, self.dist, self.a, self.b, self.folds, self.knots)
        self.assertAlmostEqual(p[k], p2[k])
        y3 = self.y.copy()
        y3[5] += 100  # any pair: its own value never enters its prediction
        self.assertAlmostEqual(p[5], st.cv_spline(y3, self.dist, self.a, self.b, self.folds, self.knots)[5])

    def test_cv_top_drivers_selection_ignores_held_out_pairs(self):
        rng = np.random.default_rng(5)
        N = 20
        D = rng.uniform(-1, 1, (N, N, N))
        D = (D + D.transpose(0, 2, 1)) / 2
        q = np.full((N, N), 0.01)
        obs = np.ones((N, N), bool)
        S = rng.uniform(-1, 1, (N, N))
        S = (S + S.T) / 2
        folds = st.neuron_folds(range(N))
        a, b = np.triu_indices(N, 1)
        pred, chosen = st.cv_top_drivers(D, S, q, obs, folds, a, b, n=3)
        out0 = [n for n, f in folds.items() if f == 0]
        S2 = S.copy()
        S2[out0, :] = rng.uniform(-1, 1, (len(out0), N))
        S2[:, out0] = S2[out0, :].T
        _, chosen2 = st.cv_top_drivers(D, S2, q, obs, folds, a, b, n=3)
        self.assertEqual(chosen[0], chosen2[0])
        self.assertEqual(len(pred), len(a))
        self.assertFalse(np.isnan(pred).any())


class TestVerdict(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(st.verdict((-0.2, 0.09), (-0.3, 0.3)), "distance no worse than the atlas")
        self.assertEqual(st.verdict((0.01, 0.09), (0.01, 0.3)), "distance no worse than the atlas")  # first rule wins
        self.assertEqual(st.verdict((0.05, 0.4), (0.02, 0.5)), "atlas better, among far pairs too")
        self.assertEqual(st.verdict((0.05, 0.4), (-0.1, 0.5)), "atlas better, not shown among far pairs")
        self.assertEqual(st.verdict((0.05, 0.4), (np.nan, np.nan)), "atlas better, not shown among far pairs")
        self.assertEqual(st.verdict((-0.05, 0.4), (0.1, 0.5)), "not distinguishable on these data")

    def test_reproduced(self):
        self.assertTrue(st.reproduced(0.25, 0.21))
        self.assertFalse(st.reproduced(0.27, 0.21))


def synthetic(source, N=40, seed=0):
    """A world where S is driven by distance ('distance') or by the kernel-derived correlations ('atlas')."""
    rng = np.random.default_rng(seed)
    pos = rng.uniform(0, 40, (N, 3))
    dist = np.sqrt(((pos[:, None] - pos[None]) ** 2).sum(-1))
    D = rng.uniform(-1, 1, (N, N, N))
    D = (D + D.transpose(0, 2, 1)) / 2
    q = np.full((N, N), 0.01)
    obs = np.ones((N, N), bool)
    K = st.kernel_corr(D, range(N), q, obs)
    noise = rng.normal(0, 0.05, (N, N))
    noise = (noise + noise.T) / 2
    S = (np.exp(-dist / 15) if source == "distance" else 3 * K) + noise
    np.fill_diagonal(S, np.nan)
    return S, dist, np.zeros((N, N)), D, q, obs


class TestEndToEnd(unittest.TestCase):
    def test_distance_world(self):
        T, info, rows = an.analyse(*synthetic("distance"), n_boot=300, variants=("atlas_all",))
        self.assertEqual(an.verdict_for(rows, "atlas_all"), "distance no worse than the atlas")
        self.assertGreater(an.get(rows, "A", "", "all", "r_dist_spline_cv")["value"], 0.8)

    def test_atlas_world(self):
        T, info, rows = an.analyse(*synthetic("atlas"), n_boot=300, variants=("atlas_all", "atlas_top6_cv"))
        self.assertEqual(an.verdict_for(rows, "atlas_all"), "atlas better, among far pairs too")
        d = an.get(rows, "K", "atlas_all", "all", "delta_r_atlas_minus_dist")
        self.assertTrue(d["lo"] <= d["value"] <= d["hi"])
        self.assertEqual(d["n_pairs"], 40 * 39 // 2)


class TestSaturatedPartial(unittest.TestCase):
    def test_partial_undefined_when_design_fits_exactly(self):
        rng = np.random.default_rng(1)
        y, x = rng.normal(size=8), rng.normal(size=8)
        X = np.column_stack([np.ones(8), np.arange(8.0), np.arange(8.0) ** 2])
        w = np.array([1, 2, 1, 1, 0, 0, 0, 0.0])  # 4 pairs with weight, 3 columns: one residual degree of freedom
        self.assertTrue(np.isnan(st.partial(y, x, X, w)))
        w[4] = 1
        self.assertFalse(np.isnan(st.partial(y, x, X, w)))
        self.assertTrue(np.isnan(st.partial(2 + 3 * X[:, 1], x, X)))  # y exactly explained by the design

    def test_bootstrap_reports_valid_resamples(self):
        a, b = np.array([0, 0, 1]), np.array([1, 2, 2])
        out = st.bootstrap({"s": lambda w: np.nan if w.sum() == 0 else 1.0}, a, b, {0, 1, 2}, n_boot=200, seed=3)
        lo, hi, n = out["s"]
        self.assertTrue(0 < n < 200)
        self.assertEqual((lo, hi), (1.0, 1.0))


if __name__ == "__main__":
    unittest.main()

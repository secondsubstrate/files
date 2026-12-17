"""Unit tests for analysis.py (known answers; no network). Run: python3 -m unittest test_q078"""
import itertools
import math
import os
import tempfile
import unittest
import zipfile

import analysis as A


def brute_spearman_p(x, y):
    n = len(x)
    rx, ry = A.ranks(x), A.ranks(y)
    obs = abs(A.pearson(rx, ry))
    hits = sum(1 for p in itertools.permutations(ry) if abs(A.pearson(rx, list(p))) >= obs - 1e-12)
    return hits / math.factorial(n)


class Stats(unittest.TestCase):
    def test_ols_known_answer(self):
        # y = 1 + 2x with residuals (+1, -2, +1) orthogonal to the line
        f = A.ols([0.0, 1.0, 2.0], [2.0, 1.0, 6.0])
        self.assertAlmostEqual(f["b"], 2.0)
        self.assertAlmostEqual(f["a"], 1.0)
        self.assertAlmostEqual(f["s"], math.sqrt(6.0))  # SSE 6, n - 2 = 1
        self.assertAlmostEqual(f["se_b"], math.sqrt(6.0 / 2.0))

    def test_pearson_and_degenerate(self):
        self.assertAlmostEqual(A.pearson([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertAlmostEqual(A.pearson([1, 2, 3], [3, 2, 1]), -1.0)
        self.assertIsNone(A.pearson([1, 1, 1], [1, 2, 3]))

    def test_ranks_with_ties(self):
        self.assertEqual(A.ranks([10, 20, 10, 30]), [1.5, 3.0, 1.5, 4.0])

    def test_spearman_known_answer(self):
        # d = (0, 1, -1, 0, 0): rs = 1 - 6*2/(5*24) = 0.9
        self.assertAlmostEqual(A.spearman([1, 2, 3, 4, 5], [1, 3, 2, 4, 5]), 0.9)

    def test_t_quantile(self):
        self.assertAlmostEqual(A.t_quantile(0.975, 8), 2.306004, places=5)
        self.assertAlmostEqual(A.t_quantile(0.975, 1), 12.7062, places=3)
        self.assertAlmostEqual(A.t_quantile(0.975, 1e7), 1.959964, places=4)
        self.assertAlmostEqual(A.t_two_tailed_p(2.306004, 8), 0.05, places=6)

    def test_exact_spearman_p_against_brute_force(self):
        for x, y in (([1, 2, 3, 4, 5], [1, 3, 2, 4, 5]),
                     ([1, 2, 3, 4, 5, 6], [2, 1, 4, 3, 6, 5]),
                     ([1, 2, 3, 4, 5, 6, 7], [7, 5, 6, 3, 4, 1, 2]),
                     ([3, 1, 2, 5, 4, 7, 6], [1, 2, 3, 4, 5, 6, 7])):
            self.assertAlmostEqual(A.spearman_p_exact(x, y), brute_spearman_p(x, y), places=12)

    def test_exact_spearman_p_tabulated(self):
        # n = 10: critical value 0.648 for two-tailed 0.05 (Zar's table): rs = 0.648.. is significant, 0.636 is not
        x = list(range(1, 11))
        self.assertAlmostEqual(A.spearman_p_exact(x, x), 2 / math.factorial(10), places=15)
        self.assertIsNone(A.spearman_p_exact([1, 1, 2], [1, 2, 3]))

    def test_percentile(self):
        v = [1.0, 2.0, 3.0, 4.0, 5.0]
        self.assertAlmostEqual(A.percentile(v, 50), 3.0)
        self.assertAlmostEqual(A.percentile(v, 2.5), 1.1)
        self.assertAlmostEqual(A.percentile(v, 100), 5.0)

    def test_fisher_z(self):
        lo, hi = A.fisher_z_interval(0.5, 28)  # z = 0.5493, half-width 1.96/5 = 0.392
        self.assertAlmostEqual(lo, math.tanh(0.549306 - 0.391993), places=5)
        self.assertAlmostEqual(hi, math.tanh(0.549306 + 0.391993), places=5)


class Prediction(unittest.TestCase):
    def test_loo_exact_line(self):
        x = [1.0, 2.0, 3.0, 4.0, 5.0]
        y = [3.0 + 2.0 * a for a in x]
        rows = A.loo_predictions(x, y)
        for r, m in zip(rows, y):
            self.assertAlmostEqual(r["line"], m)
        s = A.error_summary([r["line"] for r in rows], y)
        self.assertAlmostEqual(s["max_rel_error"], 0.0)
        # the no-size baseline for the first point is the mean of the other four
        self.assertAlmostEqual(rows[0]["no_size"], sum(y[1:]) / 4)

    def test_loo_proportional(self):
        x = [1.0, 2.0, 4.0]
        y = [2.0, 4.0, 8.0]
        for r, m in zip(A.loo_predictions(x, y), y):
            self.assertAlmostEqual(r["proportional"], m)

    def test_error_summary(self):
        s = A.error_summary([2.0, 1.0, 9.0], [1.0, 2.0, 3.0])  # rel errors 1, 0.5, 2; ratios 2, 0.5, 3
        self.assertAlmostEqual(s["median_rel_error"], 1.0)
        self.assertAlmostEqual(s["max_rel_error"], 2.0)
        self.assertAlmostEqual(s["median_abs_error"], 1.0)
        self.assertAlmostEqual(s["rmse"], math.sqrt((1 + 1 + 36) / 3))
        self.assertEqual(s["within_factor_2"], 2)

    def test_prediction_interval_known_answer(self):
        x = [0.0, 1.0, 2.0, 3.0]
        y = [1.0, 0.0, 3.0, 2.0]  # line 0.6 + 0.6x, SSE 3.2, s^2 = 1.6
        pi = A.prediction_interval(x, y, 1.5)
        self.assertAlmostEqual(pi["predicted"], 1.5)
        self.assertAlmostEqual(pi["t_quantile"], 4.302653, places=4)
        self.assertAlmostEqual(pi["half_width"], 4.302653 * math.sqrt(1.6 * 1.25), places=4)
        wide = A.prediction_interval(x, y, 3.0)
        self.assertGreater(wide["half_width"], pi["half_width"])  # leverage term

    def test_bootstrap_deterministic_and_bounded(self):
        x = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        y = [2.0, 1.0, 3.5, 6.0, 3.0, 5.0]
        a = A.bootstrap_correlations(x, y, n_boot=500, seed=1)
        b = A.bootstrap_correlations(x, y, n_boot=500, seed=1)
        self.assertEqual(a, b)
        self.assertLessEqual(a["spearman"]["ci95_high"], 1.0)
        self.assertLess(a["spearman"]["ci95_low"], a["spearman"]["ci95_high"])

    def test_jackknife(self):
        rows = A.jackknife_correlations([1, 2, 3, 4], [1, 2, 3, 0], list("abcd"))
        self.assertAlmostEqual(rows[3]["pearson"], 1.0)
        self.assertEqual(rows[3]["left_out"], "d")

    def test_round_like(self):
        self.assertEqual(A.round_like(0.0158, "0.02"), "0.02")
        self.assertEqual(A.round_like(0.00046, "0.0005"), "0.0005")
        self.assertEqual(A.round_like(0.026, "0.02"), "0.03")


def write_xlsx(path, sheets):
    """Minimal .xlsx: {sheet: {cell: value}}; strings go through sharedStrings."""
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    strings = []
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/workbook.xml", f"<workbook {ns}><sheets>" + "".join(
            f'<sheet name="{n}" sheetId="{i + 1}"/>' for i, n in enumerate(sheets)) + "</sheets></workbook>")
        for i, cells in enumerate(sheets.values()):
            body = ""
            for ref, val in cells.items():
                if isinstance(val, str):
                    strings.append(val)
                    body += f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>'
                else:
                    body += f'<c r="{ref}"><v>{val!r}</v></c>'
            z.writestr(f"xl/worksheets/sheet{i + 1}.xml", f"<worksheet {ns}><sheetData><row>{body}</row></sheetData></worksheet>")
        z.writestr("xl/sharedStrings.xml", f"<sst {ns}>" + "".join(f"<si><t>{s}</t></si>" for s in strings) + "</sst>")


class Inputs(unittest.TestCase):
    def test_read_xlsx(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.xlsx")
            write_xlsx(p, {"one": {"A1": "label", "B1": 0.25}, "two": {"A1": 3}})
            got = A.read_xlsx(p)
            self.assertEqual(got["one"]["A1"], "label")
            self.assertEqual(float(got["one"]["B1"]), 0.25)
            self.assertEqual(A.column(got["two"], "A", 1, 1), [3.0])

    def test_sha_mismatch_stops(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "f.xlsx"), "wb") as f:
                f.write(b"not the authors' file")
            with self.assertRaises(SystemExit):
                A.fetch_inputs(folder=d, files={"f.xlsx": "0" * 64}, base="http://invalid.invalid/")

    def test_sha_match_passes_without_network(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "f.xlsx")
            with open(p, "wb") as f:
                f.write(b"abc")
            want = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
            self.assertEqual(A.fetch_inputs(folder=d, files={"f.xlsx": want}, base="http://invalid.invalid/"), {"f.xlsx": p})


class Reproduction(unittest.TestCase):
    def test_reproduce_flags(self):
        x = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        y = [1.0, 2.5, 2.0, 4.5, 4.0, 6.5]
        fit = A.ols(x, y)
        rs = A.spearman(x, y)
        rows, _, _ = A.reproduce("t", x, y, {"n": 6, "slope": fit["b"] * 1.04, "slope_se": fit["se_b"] * 1.2,
                                               "spearman_r": rs})
        flags = {r["item"]: r["reproduced"] for r in rows}
        self.assertTrue(flags["n"] and flags["slope"] and flags["spearman_r"])
        self.assertFalse(flags["slope_se"])
        self.assertIsNone(flags["spearman_p_exact"])


if __name__ == "__main__":
    unittest.main()

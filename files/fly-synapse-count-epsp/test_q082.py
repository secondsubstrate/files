"""Known-answer tests for Q-082 (python3 -m unittest test_q082). No network, no input files."""
from __future__ import annotations

import math
import random
import unittest
import zipfile
from pathlib import Path
import tempfile

import analysis as A


class Stats(unittest.TestCase):
    def test_pearson_r2_exact_line(self):
        self.assertAlmostEqual(A.pearson_r2([1, 2, 3, 4], [3, 5, 7, 9]), 1.0)

    def test_pearson_r2_known(self):
        # x = 1..5, y = (2, 1, 4, 3, 5): r = 0.8
        self.assertAlmostEqual(A.pearson_r2([1, 2, 3, 4, 5], [2, 1, 4, 3, 5]), 0.64)

    def test_slope_origin(self):
        self.assertAlmostEqual(A.slope_origin([1, 2, 3], [2, 4, 6]), 2.0)
        self.assertAlmostEqual(A.slope_origin([1, 2], [1, 3]), 7 / 5)

    def test_loo_origin_matches_brute_force(self):
        rng = random.Random(1)
        x = [rng.uniform(0, 10) for _ in range(12)]
        y = [rng.uniform(0, 5) for _ in range(12)]
        fast = A.loo_origin(x, y)
        for i in range(12):
            xs = x[:i] + x[i + 1:]
            ys = y[:i] + y[i + 1:]
            self.assertAlmostEqual(fast[i], A.slope_origin(xs, ys) * x[i])

    def test_loo_origin_zero_x_gives_zero(self):
        self.assertEqual(A.loo_origin([0, 1, 2], [1, 1, 2])[0], 0.0)

    def test_loo_mean_and_r2(self):
        y = [1.0, 2.0, 3.0]
        self.assertEqual(A.loo_mean(y), [2.5, 2.0, 1.5])
        # LOO R2 of a perfect predictor is 1
        self.assertAlmostEqual(A.loo_r2(y, y), 1.0)

    def test_sd_median_percentile(self):
        self.assertAlmostEqual(A.sd([2, 4, 4, 4, 5, 5, 7, 9]), math.sqrt(32 / 7))
        self.assertEqual(A.median([3, 1, 2]), 2)
        self.assertEqual(A.median([4, 1, 3, 2]), 2.5)
        self.assertAlmostEqual(A.percentile([0, 10], 0.25), 2.5)

    def test_bootstrap_deterministic_and_bracketing(self):
        xs = list(range(50))
        a = A.bootstrap(xs, A.mean, n_boot=500)
        b = A.bootstrap(xs, A.mean, n_boot=500)
        self.assertEqual(a, b)
        self.assertLess(a["lo"], 24.5)
        self.assertGreater(a["hi"], 24.5)

    def test_sigma_is_scale_free(self):
        # sigma of ln(y / (c n)) does not depend on c
        y, n = [1.0, 2.0, 5.0], [3.0, 3.0, 7.0]
        s1 = A.sd([math.log(a / b) for a, b in zip(y, n)])
        s2 = A.sd([math.log(a / (0.1 * b)) for a, b in zip(y, n)])
        self.assertAlmostEqual(s1, s2)


class ModelPSP(unittest.TestCase):
    def test_closed_form_peak(self):
        peak, t = A.psp_peak_closed(0.275, 20.0, 5.0)
        self.assertAlmostEqual(t, 100 / 15 * math.log(4), places=10)
        # peak/w = (1/3)(4^(-1/3) - 4^(-4/3))
        self.assertAlmostEqual(peak / 0.275, (4 ** (-1 / 3) - 4 ** (-4 / 3)) / 3, places=12)
        self.assertAlmostEqual(peak, 0.04331, places=5)

    def test_euler_agrees(self):
        peak, _ = A.psp_peak_closed(1.0, 20.0, 5.0)
        self.assertAlmostEqual(A.psp_peak_euler(1.0, 20.0, 5.0), peak, places=5)


class Parsing(unittest.TestCase):
    TEXT = """
      'DA4l/L1'        0         1493.5           0                 0
      'DC1/L1'    5.666667       1493.5        0.0038             NaN
     'VA6/local5'      104     3256.7   0.0319   6.62604114
 LHN         V3         917450071      LHAV1a2_a     0.42267591       8
"""

    def test_parse_table_s3(self):
        rows = A.parse_table_s3(self.TEXT)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0], {"pn": "DA4l", "lhn": "L1", "n": 0.0, "area": 1493.5, "density": 0.0, "amp": 0.0})
        self.assertIsNone(rows[1]["amp"])
        self.assertEqual(rows[2]["lhn"], "local5")
        self.assertAlmostEqual(rows[2]["amp"], 6.62604114)

    def test_xlsx_reader_and_lhn_types(self):
        shared = "<sst><si><t>L12</t></si><si><t>LHAV6a1_b</t></si><si><t>LHAV6a3_b</t></si></sst>"
        sheet = ('<worksheet><sheetData>'
                 '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1"><v>579562628</v></c><c r="D1" t="s"><v>1</v></c></row>'
                 '<row r="2"><c r="A2" t="s"><v>0</v></c><c r="C2"><v>421957711</v></c><c r="D2" t="s"><v>2</v></c></row>'
                 '<row r="3"><c r="A3" t="s"><v>0</v></c><c r="C3"><v>1</v></c><c r="D3" t="s"><v>1</v></c></row>'
                 '</sheetData></worksheet>')
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.xlsx"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("xl/sharedStrings.xml", shared)
                z.writestr("xl/worksheets/sheet1.xml", sheet)
            self.assertEqual(A.lhn_hemibrain_types(p), {"L12": ["LHAV6a1_b", "LHAV6a3_b"]})

    def test_model_params_check(self):
        src = "'t_mbr'     :  20 * ms,\n'tau'       : 5 * ms,\n'w_syn'     : .275 * mV,\n"
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "model.py"
            p.write_text(src)
            self.assertEqual(A.model_params(p), {"t_mbr_ms": 20.0, "tau_ms": 5.0, "w_syn_mV": 0.275})
            p.write_text(src.replace(".275", ".3"))
            with self.assertRaises(SystemExit):
                A.model_params(p)


class Verdicts(unittest.TestCase):
    def test_twofold_rule_uses_whole_interval(self):
        v = A.twofold_verdict(1.6, {"lo": 1.2, "hi": 2.0})
        self.assertEqual(v["point_estimate"], "outside")
        self.assertFalse(v["q080_line_due"])
        v = A.twofold_verdict(1.8, {"lo": 1.5, "hi": 2.2})
        self.assertTrue(v["q080_line_due"])
        v = A.twofold_verdict(0.2, {"lo": 0.1, "hi": 0.3})
        self.assertTrue(v["q080_line_due"])

    def test_psp_verdict(self):
        v = A.psp_verdict(0.1, {"lo": 0.08, "hi": 0.12}, 0.0433, 0.275)
        self.assertFalse(v["model_peak_inside_ci"])
        self.assertEqual(v["side"], "data above model")
        self.assertTrue(A.psp_verdict(0.05, {"lo": 0.04, "hi": 0.06}, 0.0433, 0.275)["model_peak_inside_ci"])

    def test_sigma_block_on_toy_data(self):
        rows = [{"pn": "P", "lhn": str(i), "n": n, "density": n / 100, "amp": a}
                for i, (n, a) in enumerate([(0, 0), (0, 0.5), (2, 0), (10, 1.0), (20, 2.5), (5, 0.4), (40, 3.0)])]
        out = A.sigma_block(rows, "n")
        self.assertEqual(out["positive_rows"], 4)
        self.assertEqual(out["response_without_synapse"], ["P/1"])
        self.assertEqual(out["silent_rows_with_synapses"], 1)
        self.assertEqual(out["detect_threshold_mV"], 0.4)
        q = sorted([1.0 / 10, 2.5 / 20, 0.4 / 5, 3.0 / 40])
        self.assertAlmostEqual(out["psp_per_synapse_median_mV"], (q[1] + q[2]) / 2)


class FlyWireMapping(unittest.TestCase):
    def test_lhn_and_pn_members_and_counts(self):
        try:
            import pandas as pd
            import flywire_counts as F
        except ImportError:
            self.skipTest("pandas not installed")
        ann = pd.DataFrame({
            "root_id": [1, 2, 3, 4, 5, 6, 7],
            "cell_class": ["ALPN", "ALPN", "", "", "ALPN", "ALPN", ""],
            "cell_type": ["DM1_lPN", "DM1_lPN", "x", "LHAV6a3", "DM4_adPN", "DM1_vPN", "LHAV2b2a"],
            "hemibrain_type": ["", "", "LHAV6a1_b,LHAV6a3_b", None, "", "", "LHAV2b2"],
            "side": ["left", "right", "left", "left", "left", "left", "left"],
            "top_nt": ["acetylcholine", "acetylcholine", "", "", "acetylcholine", "gaba", ""],
        })
        lhns, how = F.lhn_members(ann, ["LHAV6a3_b"])
        self.assertEqual(list(lhns["root_id"]), [3])
        self.assertEqual(how, ["LHAV6a3_b:exact"])
        lhns, how = F.lhn_members(ann, ["LHAV6a3_a"])
        self.assertEqual(list(lhns["root_id"]), [4])
        self.assertEqual(how, ["LHAV6a3_a:parent LHAV6a3"])
        lhns, how = F.lhn_members(ann, ["LHAV2b2_a"])
        self.assertEqual(list(lhns["root_id"]), [7])
        self.assertEqual(F.lhn_members(ann, ["LHPD3a1"])[1], ["LHPD3a1:none"])
        lhns, _ = F.lhn_members(ann, ["LHAV6a3_b"])
        pns = F.pn_members(ann, "DM1")
        self.assertEqual(list(pns["root_id"]), [1, 2])   # GABAergic vPN 6 excluded
        con = pd.DataFrame({"pre": [1, 2, 5], "post": [3, 3, 3], "syn": [7, 9, 4]})
        self.assertEqual(F.pair_counts(con, pns, lhns), [7.0])   # right-side PN 2 not counted


if __name__ == "__main__":
    unittest.main()

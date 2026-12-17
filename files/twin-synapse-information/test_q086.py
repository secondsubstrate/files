"""Known-answer tests for analysis.py (no network, no data files)."""
import math
import random
import tempfile
import unittest
import zipfile
from pathlib import Path

import analysis as A


class Maths(unittest.TestCase):
    def test_digamma(self):
        self.assertAlmostEqual(A.digamma(1), -0.5772156649015329, places=10)
        self.assertAlmostEqual(A.digamma(0.5), -1.9635100260214235, places=10)
        self.assertAlmostEqual(A.digamma(10), 2.251752589066721, places=10)
        self.assertAlmostEqual(A.digamma(160), math.log(160) - 1 / 320 - 1 / (12 * 160 ** 2), places=9)

    def test_sym_r_is_pearson_of_mirrored_set(self):
        rng = random.Random(1)
        a = [rng.gauss(0, 1) for _ in range(30)]
        b = [x + rng.gauss(0, 1) for x in a]
        self.assertAlmostEqual(A.sym_r(a, b), A.pearson(a + b, b + a), places=12)
        self.assertAlmostEqual(A.sym_r(a, b), A.sym_r(b, a), places=12)

    def test_sym_r_measurement_correction(self):
        a, b = [0.0, 1.0, 2.0], [0.5, 1.5, 2.5]
        self.assertGreater(A.sym_r(a, b, [0.1, 0.1, 0.1]), A.sym_r(a, b))

    def test_gauss_mi(self):
        self.assertAlmostEqual(A.gauss_mi_bits(0.0), 0.0)
        self.assertAlmostEqual(A.gauss_mi_bits(0.8), -0.5 * math.log2(0.36), places=12)
        self.assertAlmostEqual(A.gauss_mi_bits(-0.8), A.gauss_mi_bits(0.8))
        # published r -> bits, as in PROTOCOL «What we had seen»
        self.assertAlmostEqual(A.gauss_mi_bits(0.418), 0.14, places=2)
        self.assertAlmostEqual(A.gauss_mi_bits(0.23), 0.04, places=2)

    def test_history_model(self):
        self.assertIsNone(A.history_mi_bits(-0.1))
        self.assertAlmostEqual(A.history_mi_bits(0.75), 1.0, places=12)  # -1/2 log2(0.25)
        # data processing: twin MI never exceeds the model's history MI
        for r in (0.1, 0.5, 0.9, 0.99):
            self.assertLessEqual(A.gauss_mi_bits(r), A.history_mi_bits(r))

    def test_ksg_gaussian(self):
        rng = random.Random(7)
        n, rho = 400, 0.8
        xs, ys, us, vs = [], [], [], []
        for _ in range(n):
            x = rng.gauss(0, 1)
            xs.append(x)
            ys.append(rho * x + math.sqrt(1 - rho ** 2) * rng.gauss(0, 1))
            us.append(rng.gauss(0, 1))
            vs.append(rng.gauss(0, 1))
        self.assertAlmostEqual(A.ksg_bits(xs, ys), A.gauss_mi_bits(rho), delta=0.08)
        self.assertAlmostEqual(A.ksg_bits(us, vs), 0.0, delta=0.06)

    def test_ksg_invariant_to_scale(self):
        rng = random.Random(3)
        xs = [rng.gauss(0, 1) for _ in range(60)]
        ys = [x + rng.gauss(0, 1) for x in xs]
        self.assertAlmostEqual(A.ksg_bits(xs, ys), A.ksg_bits([3 * x for x in xs], [3 * y for y in ys]), places=9)

    def test_percentile(self):
        self.assertEqual(A.percentile([1, 2, 3, 4, 5], 0.5), 3)
        self.assertAlmostEqual(A.percentile([0, 10], 0.25), 2.5)


def make_xlsx(path: Path):
    shared = ["Synapse No.", "First"]
    sst = ('<?xml version="1.0"?><sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
           + "".join(f"<si><t>{s}</t></si>" for s in shared) + "</sst>")
    cells = '<c r="L2" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c>'
    vals = dict(zip("LMNOPQRSTU", [114, 866, 16, 964, 5493, 840, 866, 16, 437, 4544]))
    cells3 = "".join(f'<c r="{c}3"><v>{v}</v></c>' for c, v in vals.items())
    sheet = ('<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
             f'<sheetData><row r="1">{cells}</row><row r="3">{cells3}</row></sheetData></worksheet>')
    wb = ('<?xml version="1.0"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
          '<sheet name="Other" sheetId="1" r:id="rId1"/><sheet name="Figure 8" sheetId="2" r:id="rId2"/>'
          '</sheets></workbook>')
    rels = ('<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
            '<Relationship Id="rId2" Target="worksheets/sheet2.xml"/></Relationships>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/workbook.xml", wb)
        z.writestr("xl/_rels/workbook.xml.rels", rels)
        z.writestr("xl/sharedStrings.xml", sst)
        z.writestr("xl/worksheets/sheet1.xml", sheet.replace("964", "1"))
        z.writestr("xl/worksheets/sheet2.xml", sheet)


class Xlsx(unittest.TestCase):
    def test_reader_picks_named_sheet(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.xlsx"
            make_xlsx(p)
            s = A.read_xlsx_sheet(p, "Figure 8")
            self.assertEqual(s[2]["L"], "Synapse No.")
            self.assertEqual(s[3]["O"], 964.0)
            self.assertEqual(s[3]["U"], 4544.0)
            with self.assertRaises(SystemExit):
                A.read_xlsx_sheet(p, "Missing")


class Groups(unittest.TestCase):
    def _pair(self, s1, s2, ax=1, de=1):
        return {"syn1": s1, "axon1": ax, "dend1": de, "psd1": 1.0, "vol1": 1.0,
                "syn2": s2, "axon2": ax, "dend2": de, "psd2": 1.0, "vol2": 1.0}

    def test_composition(self):
        pairs = [self._pair(1, 2), self._pair(3, 4, ax=2),
                 self._pair(5, 6, ax=3), self._pair(5, 7, ax=3), self._pair(6, 7, ax=3)]
        g, comp = A.kasthuri_groups(pairs)
        self.assertEqual(comp, {2: 2, 3: 1})
        self.assertEqual(len(g), 3)

    def test_incomplete_group_rejected(self):
        with self.assertRaises(SystemExit):
            A.kasthuri_groups([self._pair(5, 6), self._pair(5, 7)])

    def test_cross_dendrite_rejected(self):
        p = self._pair(1, 2)
        p["dend2"] = 9
        with self.assertRaises(SystemExit):
            A.kasthuri_groups([p])


if __name__ == "__main__":
    unittest.main()

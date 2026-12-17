"""Checks that estimates.py reproduces each source's printed numbers and the W1/W3 verdicts."""

import csv
import unittest

import estimates as E


class PreprintTest(unittest.TestCase):

  def test_crop_volume(self):
    self.assertAlmostEqual(E.crop_um3(), 972.0, places=6)          # "972 um3" (pp. 11, 16)

  def test_crops_per_mm3(self):
    crops, _ = E.preprint_derivation()
    self.assertAlmostEqual(crops / 1e6, 1.03, places=2)             # "about 1.03 million crops"

  def test_per_mm3_matches_printed(self):
    _, d = E.preprint_derivation()
    for m, printed in E.P_PRINTED['per_mm3'].items():
      self.assertEqual(round(d[m]['gpu_years_per_mm3']), printed, m)

  def test_brain_within_10_percent(self):                           # RULE.md W3
    _, d = E.preprint_derivation()
    self.assertAlmostEqual(d['full FFN, float32, 1 at a time']['gpu_years_brain'], 21165, delta=1)
    self.assertAlmostEqual(d['fast FFN']['gpu_years_brain'], 4382, delta=1)
    for m, t in E.P_PRINTED['brain'].items():
      self.assertTrue(E.within(d[m]['gpu_years_brain'], t), m)

  def test_four_years_on_thousand_b200(self):
    _, d = E.preprint_derivation()
    self.assertEqual(round(d['fast FFN']['gpu_years_brain'] / 1000), 4)


class OtherSourcesTest(unittest.TestCase):

  def test_sheridan_226_years(self):
    gy, yrs = E.sheridan_reproduction()
    self.assertEqual(round(yrs), 226)

  def test_rodriques_not_reproduced(self):
    r = E.rodriques_reproduction()
    self.assertAlmostEqual(r['one imaging pass']['voxels'], 4e15)
    self.assertAlmostEqual(r['all ~100 rounds']['voxels'], E.R_PRINTED_VOXELS)
    self.assertAlmostEqual(r['one imaging pass']['usd'], 1.0e6, delta=1)
    self.assertAlmostEqual(r['all ~100 rounds']['usd'], 1.0e8, delta=100)
    for v in r.values():
      self.assertFalse(E.within(v['usd'], E.R_PRINTED_USD))


class TableTest(unittest.TestCase):

  def setUp(self):
    self.rows = {r['id']: r for r in E.convert(E.load())}

  def test_own_assumption_conversions(self):
    self.assertEqual(float(self.rows['S']['gpu_years_own_low']), 226000)
    self.assertAlmostEqual(float(self.rows['R']['gpu_years_own_low']), 2e6 / 1.10 / 8766, places=2)
    self.assertEqual(float(self.rows['E']['usd_own_low']), 3e6)      # $300mn / 100
    self.assertEqual(float(self.rows['E']['usd_own_high']), 4e7)     # $400mn / 10
    self.assertEqual(self.rows['W']['gpu_years_own_low'], '')        # no rate given: no GPU-years
    self.assertEqual(self.rows['P_fast']['usd_own_low'], '')         # no rate given: no dollars

  def test_spreads(self):                                            # RULE.md W1
    rows = list(self.rows.values())
    lo, hi, ratio, n = E.spread(rows, 'gpu_years')
    self.assertEqual((lo[1], hi[1], n), ('R', 'S', 3))
    self.assertAlmostEqual(ratio, 1090, delta=1)
    lo, hi, ratio, n = E.spread(rows, 'usd')
    self.assertEqual((lo[1], hi[1], n), ('R', 'W', 2))
    self.assertAlmostEqual(ratio, 200)

  def test_non_brain_rows_excluded(self):
    for i in ('K', 'C1'):
      self.assertEqual(self.rows[i]['whole_brain'], 'no')
      self.assertEqual(self.rows[i]['in_N'], 'none')

  def test_csv_written_matches(self):
    E.write_csv(list(self.rows.values()))
    with open(E.HERE / 'mouse-tracing-compute.csv', newline='') as f:
      ids = [r['id'] for r in csv.DictReader(f)]
    self.assertEqual(ids, ['P_ffn32', 'P_fast', 'S', 'W', 'R', 'E', 'K', 'C1'])


if __name__ == '__main__':
  unittest.main()

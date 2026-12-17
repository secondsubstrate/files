"""Tests for scorecard.py: the roadmap's tables are reproduced and the scoring logic is sound."""

import math
import unittest

import scorecard as sc


class RoadmapArithmetic(unittest.TestCase):
    def test_commodity_column_reproduced_exactly(self):
        for flops, printed, _ in sc.TABLE9:
            self.assertEqual(sc.table_year(sc.commodity_year(flops)), printed, flops)

    def test_super_column_needs_1026_not_10_26(self):
        for flops, _, printed in sc.TABLE9:
            self.assertEqual(sc.table_year(sc.super_year(flops, base=sc.SUPER_BASE_TABLE)), printed, flops)
        # the appendix's own calibration (10.26 MFLOPS/$) gives dates 7-8 years later
        for flops, _, printed in sc.TABLE9[1:]:
            shift = sc.super_year(flops, base=sc.SUPER_BASE_APPENDIX) - sc.super_year(flops, base=sc.SUPER_BASE_TABLE)
            self.assertAlmostEqual(shift, 2 * sc.SUPER_D, places=9)
        self.assertEqual(sc.table_year(sc.super_year(1e18, base=sc.SUPER_BASE_APPENDIX)), 2026)

    def test_appendix_calibration_is_roadrunner_price(self):
        # "1.026 petaflops / $100 million" = 10.26 MFLOPS per dollar
        self.assertAlmostEqual(1.026e15 / 100e6 / 1e6, sc.SUPER_BASE_APPENDIX)

    def test_memory_table_within_a_year(self):
        for tb, printed in sc.TABLE8:
            if printed == 2008:
                self.assertLess(sc.memory_year(tb), 2009)
                continue
            y = sc.memory_year(tb)
            self.assertTrue(printed - 0.02 <= y < printed + 1, (tb, y, printed))

    def test_memory_fit_decade_time_is_4_8(self):
        self.assertAlmostEqual(1 / sc.MEM_B, 4.75, places=2)

    def test_manhattan_shifts_are_three_decades(self):
        self.assertAlmostEqual(3 * sc.SUPER_D, sc.MANHATTAN_SHIFT["super"], places=6)
        self.assertAlmostEqual(3 * sc.COMMODITY_D_MIPS / sc.COMMODITY_EXP, sc.MANHATTAN_SHIFT["commodity"], places=1)
        self.assertAlmostEqual(3 * 4.8, sc.MANHATTAN_SHIFT["memory"], places=6)

    def test_no500_formula_is_in_mflops(self):
        # 8.996e6 "FLOPS" equals the June 2008 No. 500 entry level (9.0 TFLOP/s) only if read as MFLOPS
        self.assertAlmostEqual(sc.NO500_A * 1e6 / 9.0e12, 1.0, places=2)


class Scoring(unittest.TestCase):
    pts = [sc.Point(2010.5, 1.0, "a"), sc.Point(2015.5, 10.0, "b"), sc.Point(2020.5, 50.0, "c")]

    def test_met_on_time(self):
        self.assertEqual(sc.evaluate(5.0, 2016, self.pts)["verdict"], "met")

    def test_met_late(self):
        e = sc.evaluate(20.0, 2016, self.pts)
        self.assertEqual(e["verdict"], "met late")
        self.assertEqual(e["first_reached_label"], "c")

    def test_not_met(self):
        e = sc.evaluate(100.0, 2016, self.pts)
        self.assertEqual(e["verdict"], "not met")
        self.assertAlmostEqual(e["ratio_now"], 0.5)

    def test_not_yet_due(self):
        self.assertEqual(sc.evaluate(100.0, 2040, self.pts)["verdict"], "not yet due")

    def test_decade_time_fit(self):
        pts = [sc.Point(2000 + 5 * i, 10 ** i, str(i)) for i in range(4)]
        self.assertAlmostEqual(sc.fit_decade_time(pts), 5.0)
        self.assertAlmostEqual(sc.endpoint_decade_time(pts[0], pts[-1]), 5.0)

    def test_deflation_roundtrip(self):
        cpi = sc.cpi_table()
        x = sc.to_dollars_of(100.0, 2024, 2008, cpi)
        self.assertAlmostEqual(sc.to_dollars_of(x, 2008, 2024, cpi), 100.0)
        self.assertLess(x, 100.0)

    def test_deadline_cutoff(self):
        self.assertAlmostEqual(sc.deadline_cutoff(2019), 2019.999)
        self.assertEqual(sc.deadline_cutoff(2021.9), 2021.9)

    def test_absolute_reading_reproduces_super_column(self):
        for flops, _, printed in sc.TABLE9:
            y = 2008 + sc.SUPER_D * math.log10(flops / 1.026e15)
            self.assertEqual(sc.table_year(y), printed, flops)

    def test_when(self):
        self.assertEqual(sc.when(sc.decimal_date("2019-06")), "2019-06")
        self.assertEqual(sc.when(sc.decimal_date("2026-12")), "2026-12")


class Data(unittest.TestCase):
    def test_every_observation_has_url_and_quote(self):
        for r in sc.load_csv("observations.csv"):
            self.assertTrue(r["url"].startswith("https://"), r["id"])
            self.assertTrue(r["quote"].strip(), r["id"])

    def test_every_prediction_has_location_and_quote(self):
        for r in sc.load_csv("predictions.csv"):
            self.assertTrue(r["source_location"].strip() and r["quote"].strip(), r["id"])

    def test_at_least_five_dated_forecasts_due(self):
        due = [r for r in sc.load_csv("predictions.csv") if r["kind"] == "dated" and float(r["predicted_year"]) <= 2026]
        self.assertGreaterEqual(len(due), 5)

    def test_headline_numbers(self):
        cpi = sc.cpi_table()
        scores = {(s["id"], s["series"].split(",")[0]): s for s in sc.score_predictions(cpi) if s["verdict"] != "2026 snapshot"}
        p02 = scores[("P02", "Whole supercomputers")]
        self.assertEqual(p02["verdict"], "not met")
        self.assertEqual(p02["best_at_deadline_label"], "Summit")
        self.assertTrue(1000 < 1 / p02["ratio_at_deadline"] < 1300)
        self.assertEqual(scores[("P04", "GPU chips only")]["verdict"], "met")
        alt = scores[("P02", "Alternative reading: TOP500 No. 1 machine at any price (HPL)")]
        self.assertEqual((alt["verdict"], alt["first_reached_label"]), ("met late", "Frontier"))
        self.assertEqual(scores[("P10", "Whole supercomputers")]["best_at_deadline_label"], "Summit")
        self.assertEqual(sc.tally(sc.score_predictions(cpi)), {"met": 4, "met late": 2, "not met": 6})
        self.assertEqual(sc.tally(sc.score_predictions(cpi, nominal=True)), {"met": 4, "met late": 1, "not met": 7})
        self.assertEqual(scores[("P07", "RAM")]["verdict"], "not met")
        tr = {t["quantity"]: t for t in sc.trends(cpi)}
        d = tr["Supercomputer FLOP/s per dollar (whole systems, 2008 USD)"]["observed_decade_time_fit"]
        self.assertTrue(6 < d < 7)


class PublishedCopies(unittest.TestCase):
    """If the site copy exists (inside the project repository), it must match these files."""

    def test_site_copies_identical(self):
        site = sc.HERE.parent.parent / "site" / "public" / "files" / "roadmap-2008-scorecard"
        if not site.exists():
            self.skipTest("compares with the site copy in the project's working copy; not applicable to a downloaded bundle")
        pairs = [(sc.HERE / n, site / n) for n in ("scorecard.py", "test_scorecard.py")]
        pairs += [(f, site / "data" / f.name) for f in sorted(sc.DATA.glob("*.csv"))]
        pairs += [(sc.DATA / "README_sources.md", site / "data" / "README_sources.md")]
        pairs += [(f, site / "results" / f.name) for f in sorted(sc.RESULTS.glob("*.csv"))]
        pairs += [(f, site / f.name) for f in sorted(sc.RESULTS.glob("*.svg"))]
        for a, b in pairs:
            self.assertTrue(b.exists(), f"missing {b}; run publish.sh")
            self.assertEqual(a.read_bytes(), b.read_bytes(), f"{b.name} differs; run publish.sh")


if __name__ == "__main__":
    unittest.main()

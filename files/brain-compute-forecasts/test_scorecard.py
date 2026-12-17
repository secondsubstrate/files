"""Tests for scorecard.py: inputs are sourced, units follow the forecasts' own wording, scoring logic is sound,
headline numbers are reproduced, and the published copy matches."""

import csv
import io
import unittest
from contextlib import redirect_stdout

import scorecard as sc


class Inputs(unittest.TestCase):
    def test_every_forecast_has_quote_source_and_locator(self):
        for r in sc.load_csv("predictions.csv"):
            for k in ("quote", "source", "locator", "work", "deadline", "scored"):
                self.assertTrue(r[k].strip(), (r["id"], k))

    def test_thresholds_match_the_quoted_numbers(self):
        p = {r["id"]: r for r in sc.load_csv("predictions.csv")}
        self.assertIn("2 * 10^16 cps) for $1,000 around the year 2023", p["K01b"]["quote"])
        self.assertEqual(float(p["K01b"]["threshold"]), 2e16)
        self.assertIn("20 million billion", p["K99c"]["quote"])
        self.assertEqual(float(p["K99c"]["threshold"]), 20e6 * 1e9)
        self.assertIn("By the year 2020, your $1,000 personal computer", p["K00"]["quote"])
        self.assertEqual((p["K00"]["dollar_year"], p["K00"]["deadline"]), ("2000", "2020"))
        self.assertEqual(float(p["K05h"]["threshold"]), 1e16 / 0.01 * 1000)
        self.assertEqual(p["K99c"]["dollar_year"], "1999")                        # SciAm, 1 September 1999
        self.assertIn("by early in the next decade", p["K05a"]["quote"])
        self.assertIn("by the end of this decade", p["K05a2"]["quote"])
        self.assertIn("20 petaflops", p["K99b"]["quote"])
        self.assertEqual(float(p["K99b"]["threshold"]), 20e15)
        self.assertIn("about a trillion", p["K99a"]["quote"])
        self.assertIn("10^16 cps) for $1,000 around the year 2023", p["K05d"]["quote"])
        self.assertIn("10^13 bits of memory for one thousand dollars by around 2018", p["K05c"]["quote"])
        self.assertAlmostEqual(float(p["K05c"]["threshold"]), 1e13 / 8 / sc.GIB)  # bits -> GiB
        self.assertIn("between 2004 and 2008", p["B98a"]["quote"])
        self.assertIn("(10^17 ops)", p["B98b"]["quote"])
        self.assertIn("within a factor of a hundred", p["M98a"]["quote"])
        self.assertAlmostEqual(float(p["M98a"]["threshold"]), 100 * sc.ASCI_RED_RMAX)
        self.assertAlmostEqual(float(p["M78a"]["threshold"]), 1e6 * sc.MORAVEC_PDP10_MIPS)
        self.assertEqual(float(p["K01d"]["threshold"]), 2e16 / 0.01 * 1000)        # per cent -> per $1,000

    def test_at_least_five_scored_forecasts_due(self):
        due = [r for r in sc.load_csv("predictions.csv") if r["scored"] == "yes" and int(r["deadline"]) <= 2026]
        self.assertGreaterEqual(len(due), 5)
        self.assertEqual(len(due), 13)

    def test_every_card_and_list_is_sourced(self):
        for r in sc.load_csv("consumer_gpus.csv"):
            self.assertTrue(r["price_source"].strip() and r["perf_source"].strip(), r["name"])
            self.assertTrue(r["launch_price_usd"] and (r["fp32_flops"] or r["fp16_matrix_dense_flops"]), r["name"])
        lists = sc.load_csv("top500_no1.csv")
        self.assertEqual(len(lists), 60)                                          # every list, June 1997 - November 2026
        for r in lists:
            self.assertTrue(r["url"].startswith("https://top500.org/lists/top500/list/"), r["list"])
            self.assertLessEqual(float(r["rmax_flops"]), float(r["rpeak_flops"]), r["list"])
        summit = [r for r in lists if r["list"] == "2018-11"][0]
        self.assertEqual(float(summit["rmax_flops"]), 1.435e17)                    # page header mislabels the unit

    def test_moravec_table_parsed(self):
        rows = sc.load_csv("moravec_1998_appendix.csv")
        self.assertEqual(len(rows), 134)
        last = rows[-1]
        self.assertEqual((last["machine"], last["mips"], last["mips_per_1997kusd"]), ("Gateway G6-200", "350", "119"))
        pdp10 = [r for r in rows if r["machine"] == "DEC PDP-10"][0]
        self.assertEqual(float(pdp10["mips"]), sc.MORAVEC_PDP10_MIPS)
        ibook = sc.load_csv("moravec_1999_observation.csv")[0]
        self.assertIn("$1,600, achieves more than 500 MIPS", ibook["quote"])

    def test_cpi_covers_all_years_used(self):
        cpi = sc.cpi_table()
        for y in range(1976, 2027):
            self.assertIn(y, cpi)


class Units(unittest.TestCase):
    def setUp(self):
        self.cpi = sc.cpi_table()

    def test_deflate_round_trip(self):
        x = sc.deflate(sc.deflate(1000, 1978, 2025, self.cpi), 2025, 1978, self.cpi)
        self.assertAlmostEqual(x, 1000)

    def test_hd4850_per_1000_dollars_nominal(self):
        p = [q for q in sc.gpu_points("fp32", None, self.cpi) if "HD 4850" in q.label][0]
        self.assertAlmostEqual(p.value, 1e12 / 199 * 1000)

    def test_single_pc_rule(self):
        # card + $400 of 2010 must fit in $1,000: the $649 GTX 280 is out, the $199 HD 4850 is in
        names = [p.label for p in sc.gpu_points("fp32", None, self.cpi, single_pc=True)]
        self.assertTrue(any("HD 4850" in n for n in names))
        self.assertFalse(any("GTX 280" in n for n in names))
        # in 2005 dollars the $400 of 2010 is about $358, so a card up to about $642 (2005 $) qualifies
        rest = sc.deflate(sc.PC_REST_USD_2010, 2010, 2005, self.cpi)
        self.assertTrue(355 < rest < 360, rest)

    def test_status_date_cuts_series(self):
        self.assertTrue(all(p.t <= sc.AS_OF for p in sc.memory_points(2005, self.cpi)))
        self.assertEqual(sc.cut([sc.Point(sc.AS_OF + 0.01, 1, "future", "x")]), [])

    def test_moravec_1978_requirement(self):
        need = 6.55e5 / (sc.deflate(1e6, 1978, 1997, self.cpi) / 1000)
        self.assertAlmostEqual(need, 266.1, delta=0.1)

    def test_memory_first_reached_october_2023(self):
        # 2 x 16 GiB for $41.99 (31 Oct 2023): $1.312 per GiB; 1,164 GiB cost about $979 in 2005 dollars
        p = [q for q in sc.memory_points(2005, self.cpi) if q.date == "2023-10-31"][0]
        cost = 1e13 / 8 / sc.GIB / p.value * 1000
        self.assertTrue(970 < cost < 990, cost)


class Logic(unittest.TestCase):
    P = [sc.Point(2000.5, 1, "a", "2000"), sc.Point(2005.5, 10, "b", "2005"), sc.Point(2012.5, 100, "c", "2012")]

    def test_met_on_time(self):
        self.assertEqual(sc.evaluate(10, 2005, self.P)["verdict"], "met")

    def test_met_late(self):
        e = sc.evaluate(100, 2008, self.P)
        self.assertEqual((e["verdict"], e["first_reached_label"], e["years_late"]), ("met late", "c", "3.5"))

    def test_grace_turns_late_into_met(self):
        self.assertEqual(sc.evaluate(100, 2011, self.P)["verdict"], "met late")
        self.assertEqual(sc.evaluate(100, 2011, self.P, grace=2)["verdict"], "met")

    def test_not_met_and_not_due(self):
        self.assertEqual(sc.evaluate(1000, 2010, self.P)["verdict"], "not met")
        e = sc.evaluate(1000, 2040, self.P)
        self.assertEqual((e["verdict"], e["best_at_deadline"]), ("not yet due", None))

    def test_no_data_before_deadline(self):
        self.assertEqual(sc.evaluate(1, 1990, self.P)["verdict"], "no data at deadline")

    def test_gap_gives_a_range(self):
        e = sc.evaluate(100, 2001, self.P, gap=(2005.5, 2013.0))
        self.assertEqual(e["years_late"], "at most 10.5")
        self.assertTrue(e["gap_note"])

    def test_window(self):
        self.assertEqual(sc.evaluate(10, 2008, self.P, window_start=2004)["verdict"], "met")
        e = sc.evaluate(10, 2008, self.P, window_start=2006)
        self.assertEqual((e["verdict"], e["first_crossing_in_window"]), ("met early", "early"))


class Headline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cpi = sc.cpi_table()
        cls.main, cls.sens = sc.score_all(cpi)
        cls.by = {r["id"]: r for r in cls.main}
        cls.cpi = cpi

    def test_verdicts(self):
        expected = {"M78a": "met late", "M98a": "met", "B98a": "met", "B98b": "met", "K99a": "met",
                    "K99b": "met late", "K01a": "met late", "K05a": "met", "K05c": "met late",
                    "K99c": "not met", "K00": "not met", "K01b": "not met", "K05d": "not met", "K05h": "not yet due",
                    "K01b2": "not met", "K05a2": "met late", "K05b": "not met", "K05g": "not met",
                    "M98b": "not yet due", "M99": "not yet due", "M08": "not yet due", "K01d": "not yet due",
                    "K05e": "not yet due", "K05f": "not yet due", "M78b": "not scored"}
        self.assertEqual({k: v["verdict"] for k, v in self.by.items()}, expected)
        self.assertEqual(sc.tally(self.main), {"met": 5, "met early": 0, "met late": 4, "not met": 4})
        self.assertEqual(sc.tally(self.main, ("yes", "variant")), {"met": 5, "met early": 0, "met late": 5, "not met": 7})
        self.assertEqual(self.by["M78a"]["years_late"], "at most 9.9")
        self.assertEqual(self.by["M78a"]["unit"], "MIPS per $1,000 of 1997")
        self.assertEqual(self.by["K05c"]["first_reached"], "2023-10-31")
        self.assertEqual(self.by["B98a"]["first_crossing_in_window"], "yes")
        self.assertEqual(self.by["B98b"]["first_crossing_in_window"], "yes")

    def test_supercomputer_crossings(self):
        self.assertEqual(self.by["K05a"]["first_reached_label"], "K computer (TOP500 2011-11)")
        self.assertEqual(self.by["K99b"]["first_reached_label"], "Tianhe-2A (TOP500 2013-06)")
        self.assertEqual(self.by["B98a"]["first_reached_label"], "BlueGene/L (TOP500 2005-06)")
        self.assertEqual(self.by["B98b"]["first_reached_label"], "Summit (TOP500 2018-06)")
        peak = [r for r in self.sens if r["id"] == "K99b" and "Rpeak" in r["reading"]][0]
        self.assertEqual(peak["first_reached_label"], "Sequoia (TOP500 2012-06)")

    def test_thousand_dollar_brain_misses_are_large_in_every_reading(self):
        for pid in ("K99c", "K00", "K01b", "K05d", "K01b2", "K05b", "K05g"):
            for r in self.sens:
                if r["id"] == pid and r["ratio_best_to_date"] is not None:
                    self.assertLess(r["ratio_best_to_date"], 0.4, (pid, r["reading"]))
        self.assertLess(self.by["K99c"]["ratio_at_deadline"], 1 / 400)    # 2019: FP32 short by > 400x

    def test_moravec_1998_cheap_machines_already_reached_by_card_price(self):
        r = self.by["M98b"]
        self.assertEqual(r["first_reached"], "2022-12-13")
        pc = [s for s in self.sens if s["id"] == "M98b" and s["reading"].startswith("one PC")][0]
        self.assertLess(pc["ratio_best_to_date"], 1)

    def test_measured_rates_slower_than_assumed(self):
        tr = {t["series"]: t["years_per_10x"] for t in sc.trends(self.cpi)}
        fp32 = tr["Consumer graphics cards, peak FP32 per $ (2025 $), best at each year end 2008-2025"]
        implied = tr["Needed by Kurzweil's $1,000 dates: 1e12 by 2009 (K99a) to 2e16 by 2023 (K01b), in 2001 $"]
        self.assertTrue(9 < fp32 < 13, fp32)
        self.assertTrue(3.2 < implied < 3.3, implied)   # 2009 waypoint re-expressed per $1,000 of 2001 is smaller


class Outputs(unittest.TestCase):
    def test_results_are_current(self):
        with redirect_stdout(io.StringIO()):
            sc.main()
        for name in ("scorecard.csv", "sensitivity.csv", "tally.csv", "trends.csv", "frontier-per-1000-dollars.csv"):
            with open(sc.RESULTS / name, newline="") as f:
                self.assertGreater(len(list(csv.reader(f))), 1, name)
        for name in ("fig-per-1000-dollars.svg", "fig-top-machine.svg", "fig-moravec-1978.svg"):
            self.assertTrue((sc.RESULTS / name).read_text().startswith("<svg"), name)


class PublishedCopies(unittest.TestCase):
    """If the site copy exists (inside the project repository), it must match these files."""

    def test_site_copies_identical(self):
        site = sc.HERE.parent.parent / "site" / "public" / "files" / "brain-compute-forecasts"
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

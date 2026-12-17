import unittest

import check_table as ct


class TestQuotes(unittest.TestCase):
    def setUp(self):
        self.rows = ct.load(ct.DATA / "texts.csv")

    def test_every_quote_is_in_its_saved_source(self):
        self.assertEqual(ct.check_quotes(self.rows), [])

    def test_oar_quotes_are_also_in_the_2026_compilation(self):
        self.assertEqual(ct.check_compilation(self.rows), [])

    def test_texts_table_is_complete(self):
        self.assertEqual(ct.check_texts(self.rows), [])

    def test_texts_named_by_the_task_are_present(self):
        # Task Q-052: ORS chapter 692 and OAR chapter 830, each from an official source.
        ids = {r["id"] for r in self.rows}
        self.assertTrue({"ORS-692.010", "ORS-692.025", "ORS-692.040", "OAR-830-011-0000", "OAR-830-030-0010"} <= ids)
        official = ("https://www.oregonlegislature.gov/", "https://secure.sos.state.or.us/")
        self.assertTrue(all(r["source_url"].startswith(official) for r in self.rows))

    def test_altered_quote_is_caught(self):
        row = dict(next(r for r in self.rows if r["id"] == "ORS-692.025"))
        row["covers_text"] = row["covers_text"].replace("preserving from decay", "preserving for science")
        self.assertTrue(ct.check_quotes([row]))

    def test_altered_oar_quote_is_caught_in_the_compilation(self):
        row = dict(next(r for r in self.rows if r["id"] == "OAR-830-030-0010"))
        row["storage_text"] = row["storage_text"].replace("twenty calendar days", "ninety calendar days")
        self.assertTrue(ct.check_compilation([row]))

    def test_quote_inside_description_is_checked(self):
        row = dict(next(r for r in self.rows if r["id"] == "ORS-692.010"))
        row["covers_text"] = 'none: see "preserving from decay living bodies"'
        self.assertTrue(ct.check_quotes([row]))

    def test_norm_folds_quotes_dashes_and_space(self):
        self.assertEqual(ct.norm("“a”  ‘b’\n– ``c''"), "\"a\" 'b' - \"c\"")


class TestReadings(unittest.TestCase):
    def setUp(self):
        self.rows = [{"id": "ORS-692.025"}, {"id": "ORS-692.040"}]

    def reading(self, **over):
        base = {"q1_covers": "general", "q2_who": "licensed", "q3_exempt": "none", "q4_storage": "conditions",
                "note": "n", "reason": "r"}
        ex = dict(base, id="ORS-692.040", q1_covers="silent", q2_who="silent", q3_exempt="research",
                  q4_storage="silent")
        return [dict(base, id="ORS-692.025", **over), ex]

    def test_valid_reading(self):
        self.assertEqual(ct.check_reading(self.rows, self.reading(), "x"), [])

    def test_value_outside_the_rules_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading(q3_exempt="maybe"), "x")
        self.assertTrue(any("q3_exempt" in e for e in errs))

    def test_empty_reason_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading(reason=" "), "x")
        self.assertTrue(any("empty reason" in e for e in errs))

    def test_missing_text_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading()[:1], "x")
        self.assertTrue(any("no answer for ORS-692.040" in e for e in errs))

    def test_disagreements_are_listed_not_smoothed(self):
        readings = {"reader_a": self.reading(), "reader_b": self.reading(q1_covers="unclear")}
        diffs, n = ct.agreement(self.rows, readings)
        self.assertEqual(n, 2 * len(ct.QUESTIONS))
        self.assertEqual(diffs, {("ORS-692.025", "q1_covers"): ("general", "unclear")})
        rows = [dict(r, jurisdiction="", instrument="", citation="", status="", dates="",
                     source_url="", checked="") for r in self.rows]
        merged = ct.merged(rows, readings, [])
        self.assertEqual(merged[0]["q1_covers"], "general / unclear")
        self.assertEqual(merged[0]["q1_covers_readers"], "reader_a=general; reader_b=unclear")
        self.assertEqual(merged[1]["q1_covers_readers"], "agree")
        settled = ct.merged(rows, readings, [{"id": "ORS-692.025", "q1_covers": "general"}])
        self.assertEqual(settled[0]["q1_covers"], "general")


class TestPublishedReadings(unittest.TestCase):
    def test_both_readings_present_and_valid(self):
        rows = ct.load(ct.DATA / "texts.csv")
        for who in ct.READERS:
            path = ct.DATA / f"reading_{who[-1]}.csv"
            self.assertTrue(path.exists(), path)
            self.assertEqual(ct.check_reading(rows, ct.load(path), who), [])


if __name__ == "__main__":
    unittest.main()

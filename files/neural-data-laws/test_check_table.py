import unittest

import check_table as ct


class TestQuotes(unittest.TestCase):
    def setUp(self):
        self.rows = ct.load(ct.DATA / "texts.csv")

    def test_every_quote_is_in_its_saved_source(self):
        self.assertEqual(ct.check_quotes(self.rows), [])

    def test_texts_table_is_complete(self):
        self.assertEqual(ct.check_texts(self.rows), [])
        self.assertGreaterEqual(len(self.rows), 6)

    def test_at_least_four_enacted_texts(self):
        # Kill criterion (b) of the task: fewer than four enacted texts checked -> registry entry only.
        enacted = [r for r in self.rows if r["status"].startswith(("in force", "enacted"))]
        self.assertGreaterEqual(len(enacted), 4)

    def test_altered_quote_is_caught(self):
        row = dict(self.rows[0])
        row["neural_definition"] = row["neural_definition"].replace("activity", "structure")
        self.assertTrue(ct.check_quotes([row]))

    def test_description_rows_check_only_inner_quotes(self):
        row = next(r for r in self.rows if r["neural_definition"].startswith("none:"))
        self.assertTrue(ct.quotes_of(row))
        bad = dict(row, neural_definition='none: the act says "no such words here"')
        self.assertTrue(ct.check_quotes([bad]))

    def test_norm_folds_quotes_dashes_and_space(self):
        self.assertEqual(ct.norm("“a”  ‘b’\n– ``c''"), "\"a\" 'b' - \"c\"")


class TestReadings(unittest.TestCase):
    def setUp(self):
        self.rows = [{"id": "A"}, {"id": "B"}]

    def reading(self, **over):
        base = {"q1_structure": "no", "q2_deceased": "silent", "q3_derivative": "unclear",
                "q4_consent": "opt-in", "reason": "r"}
        return [dict(base, id="A", **over), dict(base, id="B")]

    def test_valid_reading(self):
        self.assertEqual(ct.check_reading(self.rows, self.reading(), "x"), [])

    def test_value_outside_the_rules_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading(q2_deceased="unclear"), "x")
        self.assertTrue(any("q2_deceased" in e for e in errs))

    def test_missing_text_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading()[:1], "x")
        self.assertTrue(any("no answer for B" in e for e in errs))

    def test_disagreements_are_listed_not_smoothed(self):
        readings = {"reader_a": self.reading(), "reader_b": self.reading(q1_structure="unclear")}
        diffs, n = ct.agreement(self.rows, readings)
        self.assertEqual(n, 8)
        self.assertEqual(diffs, {("A", "q1_structure"): ("no", "unclear")})
        rows = [dict(r, jurisdiction="", instrument="", citation="", status="", dates="",
                     source_url="", checked="") for r in self.rows]
        merged = ct.merged(rows, readings, [])
        self.assertEqual(merged[0]["q1_structure"], "no / unclear")
        self.assertEqual(merged[0]["q1_structure_readers"], "reader_a=no; reader_b=unclear")
        self.assertEqual(merged[1]["q1_structure_readers"], "agree")


class TestPublishedReadings(unittest.TestCase):
    def test_both_readings_present_and_valid(self):
        rows = ct.load(ct.DATA / "texts.csv")
        for who in ct.READERS:
            path = ct.DATA / f"reading_{who[-1]}.csv"
            self.assertTrue(path.exists(), path)
            self.assertEqual(ct.check_reading(rows, ct.load(path), who), [])


if __name__ == "__main__":
    unittest.main()

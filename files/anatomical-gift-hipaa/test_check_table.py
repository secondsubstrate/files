import unittest

import check_table as ct


class TestQuotes(unittest.TestCase):
    def setUp(self):
        self.rows = ct.load(ct.DATA / "texts.csv")

    def test_every_quote_is_in_its_saved_source(self):
        self.assertEqual(ct.check_quotes(self.rows), [])

    def test_texts_table_is_complete(self):
        self.assertEqual(ct.check_texts(self.rows), [])

    def test_minimum_set_of_the_task(self):
        # Definition of done: the UAGA model, at least one enacted state version, and HIPAA.
        ids = {r["id"] for r in self.rows}
        self.assertIn("UAGA-2006", ids)
        self.assertIn("HIPAA", ids)
        self.assertTrue(ids & {"OR", "CA"})
        state = [r for r in self.rows if r["id"] in ("OR", "CA")]
        self.assertTrue(all(r["status"] == "in force" for r in state))

    def test_altered_quote_is_caught(self):
        row = dict(next(r for r in self.rows if r["id"] == "CA"))
        row["other_text"] = row["other_text"].replace("or organ procurement organization,",
                                                      "organ procurement organization, or other appropriate person,")
        self.assertTrue(ct.check_quotes([row]))

    def test_norm_folds_quotes_dashes_and_space(self):
        self.assertEqual(ct.norm("“a”  ‘b’\n– ``c''"), "\"a\" 'b' - \"c\"")


class TestReadings(unittest.TestCase):
    def setUp(self):
        self.rows = [{"id": "OR"}, {"id": "HIPAA"}]

    def reading(self, **over):
        base = {"q1_object": "yes", "q2_deceased": "yes", "q3_derivative": "unclear", "q4_consent": "opt-in",
                "q5_gift_scope": "unclear", "q6_after_death": "donor-binds", "q6_data": "no", "reason": "r"}
        hipaa = dict(base, id="HIPAA", q5_gift_scope="n/a", q6_after_death="representative", q4_consent="none")
        return [dict(base, id="OR", **over), hipaa]

    def test_valid_reading(self):
        self.assertEqual(ct.check_reading(self.rows, self.reading(), "x"), [])

    def test_value_outside_the_rules_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading(q2_deceased="unclear"), "x")
        self.assertTrue(any("q2_deceased" in e for e in errs))

    def test_gift_question_must_be_answered_for_gift_texts_only(self):
        errs = ct.check_reading(self.rows, self.reading(q5_gift_scope="n/a"), "x")
        self.assertTrue(any("must be answered" in e for e in errs))
        bad = self.reading()
        bad[1]["q5_gift_scope"] = "no"
        errs = ct.check_reading(self.rows, bad, "x")
        self.assertTrue(any("must be n/a" in e for e in errs))

    def test_missing_text_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading()[:1], "x")
        self.assertTrue(any("no answer for HIPAA" in e for e in errs))

    def test_disagreements_are_listed_not_smoothed(self):
        readings = {"reader_a": self.reading(), "reader_b": self.reading(q1_object="unclear")}
        diffs, n = ct.agreement(self.rows, readings)
        self.assertEqual(n, 2 * len(ct.QUESTIONS))
        self.assertEqual(diffs, {("OR", "q1_object"): ("yes", "unclear")})
        rows = [dict(r, jurisdiction="", instrument="", citation="", status="", dates="",
                     source_url="", checked="") for r in self.rows]
        merged = ct.merged(rows, readings, [])
        self.assertEqual(merged[0]["q1_object"], "yes / unclear")
        self.assertEqual(merged[0]["q1_object_readers"], "reader_a=yes; reader_b=unclear")
        self.assertEqual(merged[1]["q1_object_readers"], "agree")
        settled = ct.merged(rows, readings, [{"id": "OR", "q1_object": "unclear"}])
        self.assertEqual(settled[0]["q1_object"], "unclear")


class TestPublishedReadings(unittest.TestCase):
    def test_both_readings_present_and_valid(self):
        rows = ct.load(ct.DATA / "texts.csv")
        for who in ct.READERS:
            path = ct.DATA / f"reading_{who[-1]}.csv"
            self.assertTrue(path.exists(), path)
            self.assertEqual(ct.check_reading(rows, ct.load(path), who), [])


if __name__ == "__main__":
    unittest.main()

import unittest

import check_table as ct


class TestQuotes(unittest.TestCase):
    def setUp(self):
        self.rows = ct.load(ct.DATA / "texts.csv")

    def test_every_quote_is_in_its_saved_source(self):
        self.assertEqual(ct.check_quotes(self.rows), [])

    def test_texts_table_is_complete(self):
        self.assertEqual(ct.check_texts(self.rows), [])

    def test_texts_named_by_the_task_are_present(self):
        # Task Q-050: ORS 127.800-127.897, ORS 432, ORS 146 and OAR 333-009, each from an official source.
        ids = {r["id"] for r in self.rows}
        self.assertTrue({"DWDA", "OAR-333-009", "ORS-146", "ORS-432"} <= ids)
        official = ("https://www.oregonlegislature.gov/", "https://secure.sos.state.or.us/", "https://www.oregon.gov/")
        self.assertTrue(all(r["source_url"].startswith(official) for r in self.rows))

    def test_guidance_is_not_labelled_as_law(self):
        g = next(r for r in self.rows if r["id"] == "OHA-GUIDANCE")
        self.assertIn("not law", g["status"])
        self.assertTrue(all(r["status"] == "in force" for r in self.rows if r["id"] != "OHA-GUIDANCE"))

    def test_altered_quote_is_caught(self):
        row = dict(next(r for r in self.rows if r["id"] == "ORS-146"))
        row["me_text"] = row["me_text"].replace("homicidal, suicidal", "homicidal, suicidal, assisted")
        self.assertTrue(ct.check_quotes([row]))

    def test_quote_inside_description_is_checked(self):
        row = dict(next(r for r in self.rows if r["id"] == "DWDA"))
        row["body_text"] = row["body_text"].replace("three hours", "two hours")
        self.assertTrue(ct.check_quotes([row]))

    def test_norm_folds_quotes_dashes_and_space(self):
        self.assertEqual(ct.norm("“a”  ‘b’\n– ``c''"), "\"a\" 'b' - \"c\"")


class TestReadings(unittest.TestCase):
    def setUp(self):
        self.rows = [{"id": "DWDA"}, {"id": "ORS-146"}]

    def reading(self, **over):
        base = {"q1_certifier": "attending", "q1_cause": "not-suicide", "q2_me_report": "silent",
                "q2_autopsy": "silent", "q3_body": "silent", "q4_family": "recommend", "q5_gift": "silent",
                "reason": "r"}
        me = dict(base, id="ORS-146", q1_certifier="depends", q2_me_report="unclear", q2_autopsy="me-may",
                  q3_body="restricts", q4_family="silent")
        return [dict(base, id="DWDA", **over), me]

    def test_valid_reading(self):
        self.assertEqual(ct.check_reading(self.rows, self.reading(), "x"), [])

    def test_value_outside_the_rules_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading(q2_me_report="maybe"), "x")
        self.assertTrue(any("q2_me_report" in e for e in errs))

    def test_empty_reason_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading(reason=" "), "x")
        self.assertTrue(any("empty reason" in e for e in errs))

    def test_missing_text_is_rejected(self):
        errs = ct.check_reading(self.rows, self.reading()[:1], "x")
        self.assertTrue(any("no answer for ORS-146" in e for e in errs))

    def test_disagreements_are_listed_not_smoothed(self):
        readings = {"reader_a": self.reading(), "reader_b": self.reading(q1_cause="silent")}
        diffs, n = ct.agreement(self.rows, readings)
        self.assertEqual(n, 2 * len(ct.QUESTIONS))
        self.assertEqual(diffs, {("DWDA", "q1_cause"): ("not-suicide", "silent")})
        rows = [dict(r, jurisdiction="", instrument="", citation="", status="", dates="",
                     source_url="", checked="") for r in self.rows]
        merged = ct.merged(rows, readings, [])
        self.assertEqual(merged[0]["q1_cause"], "not-suicide / silent")
        self.assertEqual(merged[0]["q1_cause_readers"], "reader_a=not-suicide; reader_b=silent")
        self.assertEqual(merged[1]["q1_cause_readers"], "agree")
        settled = ct.merged(rows, readings, [{"id": "DWDA", "q1_cause": "not-suicide"}])
        self.assertEqual(settled[0]["q1_cause"], "not-suicide")


class TestPublishedReadings(unittest.TestCase):
    def test_both_readings_present_and_valid(self):
        rows = ct.load(ct.DATA / "texts.csv")
        for who in ct.READERS:
            path = ct.DATA / f"reading_{who[-1]}.csv"
            self.assertTrue(path.exists(), path)
            self.assertEqual(ct.check_reading(rows, ct.load(path), who), [])


if __name__ == "__main__":
    unittest.main()

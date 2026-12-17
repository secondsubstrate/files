import unittest

import check_table as ct


# True only in the project's own checkout (research/<task>/), where the extracted texts are kept: there the quotation
# test always runs. In a downloaded bundle it runs once fetch_sources.sh has rebuilt the texts.
IN_WORKING_COPY = ct.HERE.parent.name == "research" and (ct.HERE.parent.parent / "docs" / "backlog.md").exists()


class TestQuotes(unittest.TestCase):
    def setUp(self):
        self.forms = ct.load(ct.DATA / "forms.csv")
        self.quotes = ct.load_quotes()

    @unittest.skipUnless(IN_WORKING_COPY or any(ct.SOURCES.glob("*.txt")), "needs the extracted texts of the six forms: run fetch_sources.sh (README.md)")
    def test_every_quote_is_in_its_saved_source(self):
        self.assertEqual(ct.check_quotes(self.forms, self.quotes), [])

    def test_forms_table_is_complete(self):
        self.assertEqual(ct.check_forms(self.forms), [])

    def test_scope_of_the_task(self):
        # Backlog: 4-8 public forms; the NIH NeuroBioBank is named in the task.
        self.assertTrue(4 <= len(self.forms) <= 8)
        self.assertTrue(any("NeuroBioBank" in f["bank"] for f in self.forms))

    def test_every_form_has_quotes(self):
        quoted = {q["form_id"] for q in self.quotes}
        self.assertEqual(quoted, {f["id"] for f in self.forms})

    def test_sha256sums_match_forms_table(self):
        sums = {p[1]: p[0] for p in (line.split() for line in (ct.SOURCES / "SHA256SUMS").read_text().splitlines())}
        for f in self.forms:
            pdf = f["source_file"].replace(".txt", ".pdf")
            self.assertEqual(sums[pdf], f["pdf_sha256"], f["id"])

    def test_altered_quote_is_caught(self):
        q = dict(next(q for q in self.quotes if q["form_id"] == "NBB" and q["topic"] == "images"))
        q["quote"] = q["quote"].replace("MRI- scan", "electron-microscopy scan")
        self.assertTrue(ct.check_quotes(self.forms, [q]))

    def test_unknown_topic_is_rejected(self):
        q = dict(self.quotes[0], topic="emulation")
        self.assertTrue(any("unknown topic" in e for e in ct.check_quotes(self.forms, [q])))

    def test_norm_folds_quotes_dashes_and_space(self):
        self.assertEqual(ct.norm("“a”  ‘b’\n– c"), "\"a\" 'b' - c")


class TestReadings(unittest.TestCase):
    def setUp(self):
        self.forms = [{"id": "A"}, {"id": "B"}]
        self.quotes = [{"form_id": "A", "topic": "images"}]

    def reading(self, **over):
        base = {"q1_object": "whole", "q2_signer": "donor", "q3_derivative": "unclear", "q4_scope": "broad",
                "q5_scan_model": "unclear", "q6_after_death": "donor-binds", "q6_withdraw": "no",
                "m_images": "no", "m_digital": "no", "m_sharing": "no", "m_commercial": "no", "m_future": "no",
                "reason": "r"}
        return [dict(base, id="A", **over), dict(base, id="B")]

    def test_valid_reading(self):
        self.assertEqual(ct.check_reading(self.forms, self.quotes, self.reading(m_images="yes"), "x"), [])

    def test_value_outside_the_rules_is_rejected(self):
        errs = ct.check_reading(self.forms, self.quotes, self.reading(q4_scope="better"), "x")
        self.assertTrue(any("q4_scope" in e for e in errs))

    def test_mention_yes_needs_a_quote(self):
        errs = ct.check_reading(self.forms, self.quotes, self.reading(m_commercial="yes"), "x")
        self.assertTrue(any("m_commercial=yes without" in e for e in errs))

    def test_nok_signer_implies_nok_decides(self):
        errs = ct.check_reading(self.forms, self.quotes, self.reading(q2_signer="nok"), "x")
        self.assertTrue(any("nok-decides" in e for e in errs))

    def test_missing_form_is_rejected(self):
        errs = ct.check_reading(self.forms, self.quotes, self.reading()[:1], "x")
        self.assertTrue(any("no answer for B" in e for e in errs))

    def test_disagreements_are_listed_not_smoothed(self):
        readings = {"reader_a": self.reading(), "reader_b": self.reading(q3_derivative="yes")}
        diffs, n = ct.agreement(self.forms, readings)
        self.assertEqual(n, 2 * len(ct.QUESTIONS))
        self.assertEqual(diffs, {("A", "q3_derivative"): ("unclear", "yes")})
        forms = [dict(f, bank="", country="", document="", dates="", source_url="", downloaded="")
                 for f in self.forms]
        m = ct.merged(forms, readings)
        self.assertEqual(m[0]["q3_derivative"], "unclear / yes")
        self.assertEqual(m[0]["q3_derivative_readers"], "reader_a=unclear; reader_b=yes")
        self.assertEqual(m[1]["q3_derivative_readers"], "agree")


class TestPublishedReadings(unittest.TestCase):
    def test_both_readings_present_and_valid(self):
        forms = ct.load(ct.DATA / "forms.csv")
        quotes = ct.load_quotes()
        for who in ct.READERS:
            path = ct.DATA / f"reading_{who[-1]}.csv"
            self.assertTrue(path.exists(), path)
            self.assertEqual(ct.check_reading(forms, quotes, ct.load(path), who), [])


if __name__ == "__main__":
    unittest.main()

import unittest

from check_table import DEFAULT, load, validate

BASE = {
    "state": "X", "instrument": "HB 1", "citation": "1-1", "status": "enacted", "dates": "2026",
    "scope": "all", "operative_text": "artificial intelligence shall not be a person",
    "ai_definition": "None", "answer": "C", "answer_label": "names-AI-undefined",
    "source_url": "https://a", "status_url": "https://b", "checked": "2026-12-07",
}


def row(**kw):
    r = dict(BASE)
    r.update(kw)
    return r


class TestValidate(unittest.TestCase):
    def test_real_table_is_valid(self):
        self.assertEqual(validate(load(DEFAULT)), [])

    def test_real_table_has_tennessee_as_A(self):
        rows = {r["state"]: r for r in load(DEFAULT)}
        self.assertEqual(rows["Tennessee"]["answer"], "A")
        self.assertIn("a software program", rows["Tennessee"]["operative_text"])

    def test_good_row(self):
        self.assertEqual(validate([row()]), [])

    def test_software_forces_A(self):
        errs = validate([row(operative_text="does not include artificial intelligence or a software program")])
        self.assertTrue(any("must be A" in e for e in errs))

    def test_A_without_machine_words(self):
        errs = validate([row(answer="A", answer_label="names-software-or-machines")])
        self.assertTrue(any("names no software" in e for e in errs))

    def test_label_must_match(self):
        errs = validate([row(answer_label="silent")])
        self.assertTrue(any("answer_label" in e for e in errs))

    def test_B_needs_definition(self):
        errs = validate([row(answer="B1", answer_label="names-AI-defined-covers")])
        self.assertTrue(any("needs an AI definition" in e for e in errs))

    def test_C_with_definition_rejected(self):
        errs = validate([row(ai_definition="'AI' means any system")])
        self.assertTrue(any("no applicable AI definition" in e for e in errs))

    def test_D_with_ai_rejected(self):
        errs = validate([row(answer="D", answer_label="silent")])
        self.assertTrue(any("answer D" in e for e in errs))

    def test_https_and_status(self):
        errs = validate([row(source_url="http://a", status="dead")])
        self.assertTrue(any("https" in e for e in errs))
        self.assertTrue(any("status" in e for e in errs))

    def test_duplicate_and_empty(self):
        errs = validate([row(), row(scope="")])
        self.assertTrue(any("duplicate" in e for e in errs))
        self.assertTrue(any("empty 'scope'" in e for e in errs))


if __name__ == "__main__":
    unittest.main()

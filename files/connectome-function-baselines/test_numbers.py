"""Tests of check_numbers.py (python3 -m unittest test_numbers)."""
import csv, os, unittest
import check_numbers

HERE = os.path.dirname(os.path.abspath(__file__))
IN_WORKING_COPY = os.path.exists(check_numbers.PAGE)


class Check(unittest.TestCase):
    ROW = dict(row="1", quantity="q", text_on_this_page="+0.006 (a", source="p", text_on_source="0.006 (b")

    def run_check(self, page="x +0.006 (a y", source="z 0.006 (b"):
        return check_numbers.check([self.ROW], page, lambda src: source)

    def test_clean(self):
        self.assertEqual(self.run_check(), [])

    def test_missing_on_page(self):
        self.assertEqual(len(self.run_check(page="x +0.007 (a")), 1)

    def test_missing_in_source(self):
        self.assertEqual(len(self.run_check(source="z 0.006 (c")), 1)

    def test_spaces_are_normalised(self):
        self.assertEqual(self.run_check(page="x +0.006\n(a", source="z 0.006 (b"), [])

    def test_registry_text_includes_notes_and_sources(self):
        e = {"claim": "c1", "notes": "n2", "sources": [{"supports": "s3"}]}
        t = check_numbers.registry_text(e)
        self.assertIn("n2", t)
        self.assertIn("s3", t)


class Files(unittest.TestCase):
    def test_screening_has_eight_cases(self):
        with open(os.path.join(HERE, "screening.csv"), encoding="utf-8", newline="") as f:
            cases = {r["case"] for r in csv.DictReader(f) if r["decision"].startswith("include")}
        self.assertEqual(cases, {f"C{i}" for i in range(1, 9)})

    @unittest.skipUnless(IN_WORKING_COPY, "needs the working copy (pages as Markdown)")
    def test_page_matches_sources(self):
        self.assertEqual(check_numbers.main(), 0)


if __name__ == "__main__":
    unittest.main()

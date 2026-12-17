"""Checks for Q-047. Run: .venv/bin/python -m unittest test_q047 (from this folder).

Quote and data tests are skipped when the sources are absent (published copy on the site),
because the saved source texts and the authors' data file are not republished.
"""
import csv
import json
import pathlib
import re
import unicodedata
import unittest

HERE = pathlib.Path(__file__).resolve().parent


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).replace("​", "")
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("—", "-").replace("–", "-").replace("-\n", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def questions():
    with open(HERE / "questions.csv", newline="") as f:
        return list(csv.DictReader(f))


class QuestionTable(unittest.TestCase):
    def test_ten_rows_unique_ids(self):
        rows = questions()
        self.assertEqual(len(rows), 10)
        self.assertEqual(len({r["id"] for r in rows}), 10)

    def test_every_row_names_one_of_the_questions(self):
        for r in questions():
            self.assertTrue(r["which_question"], r["id"])

    def test_questions_verbatim_in_saved_sources(self):
        checked = 0
        for r in questions():
            src = (HERE / r["source_file"]).resolve()
            if not src.exists():
                continue
            text = norm(src.read_text(errors="ignore"))
            self.assertIn(norm(r["question"]), text, r["id"])
            if r.get("scenario_verbatim"):
                self.assertIn(norm(r["scenario_verbatim"]), text, r["id"] + " scenario")
            checked += 1
        if checked == 0:
            self.skipTest("source texts not present")

    def test_published_numbers_in_saved_sources(self):
        expect = {
            "PNAS-Q16": "21.85%", "PNAS-Q15": "38.34%",
            "PP-uploading": "27.46%", "PP-teletransporter": "35.24%",
            "CS-types": "median estimate of 88%", "CS-possible": "median estimate was a 90%",
            "CS-first": "median probability of 15%",
        }
        rows = {r["id"]: r for r in questions()}
        checked = 0
        for qid, needle in expect.items():
            src = (HERE / rows[qid]["source_file"]).resolve()
            if src.exists():
                self.assertIn(norm(needle), norm(src.read_text(errors="ignore")), qid)
                checked += 1
        if not checked:
            self.skipTest("source texts not present: no published number was checked")


class Recount(unittest.TestCase):
    def test_summary_reproduces_published_shares(self):
        s = json.loads((HERE / "results" / "pnas_summary.json").read_text())
        for item, published in (("p16", 21.85), ("p15", 38.34)):
            self.assertLessEqual(abs(s["items"][item]["share_agree_valid"] - published), 0.05)
        self.assertEqual(s["items"]["p16"]["agree_3_4"], 572)
        self.assertEqual(s["items"]["p16"]["n_valid"], 2617)

    def test_distribution_sums(self):
        with open(HERE / "results" / "pnas_distribution.csv", newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["item"] == "p16"]
        self.assertEqual(sum(int(r["count"]) for r in rows), 2617)

    def test_cuts_add_up(self):
        with open(HERE / "results" / "pnas_cuts.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        for var in ("research_area", "age_range", "lived"):
            sub = [r for r in rows if r["variable"] == var]
            self.assertEqual(sum(int(r["n"]) for r in sub), 2617, var)
            self.assertEqual(sum(int(r["agree_3_4"]) for r in sub), 572, var)

    def test_common_measure_uses_q036_values(self):
        with open(HERE / "results" / "common_measure.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["value"] for r in rows], ["21.86", "49.12", "69.96", "42.6"])

    def test_scale_value_rejects_out_of_range(self):
        import analyze
        self.assertIsNone(analyze.scale_value(""))
        self.assertEqual(analyze.scale_value(3.0), 3)
        with self.assertRaises(ValueError):
            analyze.scale_value(5.0)

    def test_rerun_identical(self):
        data = HERE / "raw" / "database.xls"
        try:
            import xlrd  # noqa: F401
        except ImportError:
            self.skipTest("xlrd not installed")
        if not data.exists():
            self.skipTest("database.xls not downloaded (run fetch_data.py)")
        import fetch_data
        fetch_data.verify(data.read_bytes())
        before = {p.name: p.read_bytes() for p in (HERE / "results").iterdir()}
        import analyze
        analyze.main()
        after = {p.name: p.read_bytes() for p in (HERE / "results").iterdir()}
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()

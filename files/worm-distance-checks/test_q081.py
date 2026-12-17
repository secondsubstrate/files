"""Tests of check_numbers.py and make_table.py (python3 -m unittest test_q081)."""
import os, unittest
import check_numbers, make_table

HERE = os.path.dirname(os.path.abspath(__file__))
IN_WORKING_COPY = os.path.exists(make_table.PAGE)


class Matches(unittest.TestCase):
    def test_rounding_and_sign(self):
        self.assertTrue(check_numbers.matches("0.766", [0.76583]))
        self.assertFalse(check_numbers.matches("0.766", [0.7651]))
        self.assertTrue(check_numbers.matches("0.027", [-0.0268]))
        self.assertTrue(check_numbers.matches("11010", [11010.0]))
        self.assertFalse(check_numbers.matches("11010", [11011.0]))

    def test_decimals_set_the_tolerance(self):
        self.assertTrue(check_numbers.matches("0.57", [0.5651]))
        self.assertFalse(check_numbers.matches("0.570", [0.5651]))


class Check(unittest.TestCase):
    ROW = dict(row="1", quantity="q", text_on_this_page="+0.006", source_page="p",
               text_on_source_page="+0.006 (", result_file="f", numbers_in_file="0.006")

    def run_check(self, page="x +0.006 y", source="a +0.006 (b", values=(0.0061,)):
        return check_numbers.check([self.ROW], page, lambda slug: source, lambda rel: list(values))

    def test_clean(self):
        self.assertEqual(self.run_check(), [])

    def test_each_failure_is_reported(self):
        self.assertEqual(len(self.run_check(page="nothing")), 1)
        self.assertEqual(len(self.run_check(source="nothing")), 1)
        self.assertEqual(len(self.run_check(values=(0.02,))), 1)


class Table(unittest.TestCase):
    PAGE = ("intro\n\n| Question | Data | Predictor | Baseline | Number | What it shows | What it does not show |\n"
            "|---|---|---|---|---|---|---|\n"
            "| **1. First?** [Page](/articles/a/) (7 Dec; [SS-0001](/registry/#SS-0001)) | d | p | b | **0.5** (x) | s | n [link](#x) |\n"
            "| **2. Second?** Same page | d2 | p2 | b2 | n2 | s2 | ns2 |\n\nafter\n")

    def test_rows(self):
        rows = make_table.rows_of(self.PAGE)
        self.assertEqual(rows[0], ["1", "First?", "/articles/a/", "SS-0001", "d", "p", "b", "0.5 (x)", "s", "n link"])
        self.assertEqual(rows[1][:4], ["2", "Second?", "/articles/a/", "SS-0001"])

    @unittest.skipUnless(IN_WORKING_COPY, "needs the page's Markdown source (our working copy)")
    def test_page_has_nine_rows_and_file_is_current(self):
        with open(make_table.PAGE, encoding="utf-8") as f:
            rows = make_table.rows_of(f.read())
        self.assertEqual([r[0] for r in rows], [str(i) for i in range(1, 10)])
        with open(os.path.join(HERE, "table.csv"), encoding="utf-8") as f:
            self.assertEqual(f.read(), make_table.render(rows))

    @unittest.skipUnless(IN_WORKING_COPY, "needs the pages and result files (our working copy)")
    def test_numbers_csv_passes(self):
        self.assertEqual(check_numbers.main(), 0)


if __name__ == "__main__":
    unittest.main()

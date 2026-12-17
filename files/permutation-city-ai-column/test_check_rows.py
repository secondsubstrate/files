import unittest

import check_rows as c


def row(i, label="R", **kw):
    r = {"row": str(i), "element": "e", "novel": "n", "label": label, "source": "S",
         "url": "https://x.org", "quote": "q", "not_shown": "ns"}
    r.update(kw)
    return r


def fc(**kw):
    f = {"id": "F1", "who": "W", "stated": "2025-04", "quote": "q", "rows": "1",
         "check_by": "2027-03-31", "url": "https://x.org"}
    f.update(kw)
    return f


class Rows(unittest.TestCase):
    def test_good_table_passes(self):
        self.assertEqual(c.check_rows([row(i) for i in range(1, 7)]), [])

    def test_too_few_changes_is_kill_b(self):
        rows = [row(i) for i in range(1, 6)] + [row(6, "N", url="", quote="", source="")]
        self.assertTrue(any("kill criterion (b)" in e for e in c.check_rows(rows)))

    def test_bad_label(self):
        self.assertTrue(any("bad label" in e for e in c.check_rows([row(1, "X")])))

    def test_change_row_needs_quote(self):
        errs = c.check_rows([row(1, quote="")] + [row(i) for i in range(2, 8)])
        self.assertTrue(any("needs source" in e for e in errs))

    def test_source_url_count_mismatch(self):
        errs = c.check_rows([row(1, url="https://a | https://b")] + [row(i) for i in range(2, 8)])
        self.assertTrue(any("sources" in e for e in errs))

    def test_missing_not_shown(self):
        errs = c.check_rows([row(1, not_shown=" ")] + [row(i) for i in range(2, 8)])
        self.assertTrue(any("does not show" in e for e in errs))

    def test_n_row_needs_no_quote(self):
        rows = [row(i) for i in range(1, 7)] + [row(7, "N", url="", quote="", source="")]
        self.assertEqual(c.check_rows(rows), [])


class Forecasts(unittest.TestCase):
    def test_good(self):
        self.assertEqual(c.check_forecasts([fc()], {"1"}), [])

    def test_check_date_outside_window(self):
        self.assertTrue(c.check_forecasts([fc(check_by="2030-01-01")], {"1"}))

    def test_unknown_row(self):
        self.assertTrue(c.check_forecasts([fc(rows="12")], {"1"}))

    def test_more_than_eight(self):
        self.assertTrue(any("> 8" in e for e in c.check_forecasts([fc(id=f"F{i}") for i in range(9)], {"1"})))

    def test_real_data_passes(self):
        rows = c.load(c.HERE / "data" / "rows.csv")
        self.assertEqual(c.check_rows(rows), [])
        self.assertFalse((c.HERE / "data" / "forecasts.csv").exists())  # section withdrawn


if __name__ == "__main__":
    unittest.main()

import unittest

import build_map as bm

PAGE = bm.HERE.parent.parent / "site" / "content" / "articles" / "legal-map.md"
# Outside the project's working copy (for example in the bundle downloaded from the site) some inputs are absent.
IN_WORKING_COPY = bm.HERE.parent.name == "research" and (bm.HERE.parent.parent / "docs" / "backlog.md").exists()
needs_page = unittest.skipUnless(IN_WORKING_COPY, "needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
needs_tables = unittest.skipIf(not IN_WORKING_COPY and bm.missing_tables(), "needs the tables of the five other notes: download their bundles next to this one (README.md)")


class TestMap(unittest.TestCase):
    def setUp(self):
        self.answers = bm.load(bm.DATA / "map_answers.csv")
        self.cells = bm.load(bm.DATA / "map_cells.csv")
        self.tables = bm.task_tables()

    @needs_tables
    def test_every_coded_answer_matches_its_task_table(self):
        self.assertEqual(bm.verify(self.answers, self.cells, self.tables), [])

    @needs_tables
    def test_changed_answer_is_caught(self):
        bad = [dict(a) for a in self.answers]
        bad[0]["expected"] = "something-else"
        self.assertTrue(any("task table says" in e for e in bm.verify(bad, self.cells, self.tables)))

    def test_unknown_text_is_caught(self):
        bad = [dict(self.answers[0], text_id="NO-SUCH-TEXT")]
        self.assertTrue(any("text not in" in e for e in bm.verify(bad, self.cells, self.tables)))

    def test_every_task_layer_is_on_the_map(self):
        # Q-034, Q-046, Q-048, Q-050, Q-051 and Q-052 each have at least one cell with wording.
        self.assertEqual({c["layer"] for c in self.cells}, set(bm.LAYERS))

    def test_unread_cells_say_not_read(self):
        rows = bm.build(self.answers, self.cells)
        self.assertEqual(len(rows), len(bm.STAGES) * len(bm.LAYERS))
        unread = [r for r in rows if r["says"] == bm.NOT_READ]
        self.assertEqual(len(unread), len(rows) - len(self.cells))
        self.assertTrue(all(r["answers"] == "" for r in unread))

    def test_disagreements_are_shown_as_both_answers(self):
        # Where the two readers of a task differed and the task left it unsettled, the map shows "a / b".
        shown = {a["expected"] for a in self.answers}
        self.assertIn("donor-binds / others-may", shown)

    @needs_page
    def test_page_table_is_the_built_table(self):
        built = bm.markdown(bm.build(self.answers, self.cells))
        page = PAGE.read_text(encoding="utf-8")
        self.assertIn(built.strip(), page)


class TestPageQuotesOutsideTheTable(unittest.TestCase):
    """Quotations on the page from texts that are not rows of texts.csv are checked against their saved source."""
    QUOTES = {
        "or-oar830-040.txt": ["within 24 hours after taking possession unless exigent circumstances exist",
                              "within 48 hours unless exigent circumstances exist"],
        "../../q-048-anatomical-gift-hipaa-preserved-brain/sources/or-ors097-951-987.txt": [
            "a person who accepts an anatomical gift of an entire body may allow embalming",
            "before embalming, burial, cremation or reduction"],
    }

    @needs_page
    def test_quotes_are_in_saved_sources(self):
        import check_table as ct
        page = ct.norm(PAGE.read_text(encoding="utf-8"))
        for name, quotes in self.QUOTES.items():
            text = ct.norm((ct.SOURCES / name).read_text(encoding="utf-8"))
            for q in quotes:
                self.assertIn(ct.norm(q), text)
                self.assertIn(ct.norm(q), page)


if __name__ == "__main__":
    unittest.main()

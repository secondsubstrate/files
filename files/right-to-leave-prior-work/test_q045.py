"""Checks for Q-045. Run: python3 -m unittest test_q045 (from this directory)."""
import csv, filecmp, os, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
# True only in the project's own checkout (research/<task>/): the published bundle, wherever it is downloaded or
# committed, lacks the page sources, the registry and this history, and the tests that need them are skipped there.
IN_WORKING_COPY = (os.path.basename(os.path.dirname(HERE)) == "research"
                   and os.path.exists(os.path.join(HERE, "..", "..", "docs", "backlog.md")))
sys.path.insert(0, HERE)
import quotes

SITE_COPY = os.path.join(HERE, "..", "..", "site", "public", "files", "right-to-leave-prior-work")
ESSAY = os.path.join(HERE, "..", "..", "site", "content", "articles", "right-to-leave.md")
NOTE = os.path.join(HERE, "..", "..", "site", "content", "articles", "right-to-leave-prior-work.md")
rd = lambda *p: list(csv.DictReader(open(os.path.join(HERE, *p), encoding="utf-8")))
HAVE_TEXTS = os.path.exists(os.path.join(HERE, "texts", "W01.txt"))


def first_commit(path):
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", path],
                         cwd=HERE, capture_output=True, text=True).stdout.split()
    return int(out[-1]) if out else None


class Protocol(unittest.TestCase):
    def test_protocol_committed_before_table(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the history of the project's repository, which is not part of the published bundle")
        p, t = first_commit("PROTOCOL.md"), first_commit("coding/final_table.csv")
        self.assertIsNotNone(p)
        if t is not None:
            self.assertLess(p, t)


class Screening(unittest.TestCase):
    def test_every_candidate_screened_once(self):
        cands = [r["id"] for r in rd("search", "candidates.csv")]
        screened = [r["id"] for r in rd("search", "screening.csv")]
        self.assertEqual(sorted(cands), sorted(screened))
        self.assertEqual(len(set(screened)), len(screened))

    def test_included_match_works(self):
        inc = {r["work_id"] for r in rd("search", "screening.csv") if r["included"] == "yes"}
        self.assertEqual(inc, {r["work_id"] for r in rd("coding", "works.csv")})
        self.assertLessEqual(len(inc), 25)
        self.assertTrue({"W01", "W02"} <= inc)


@unittest.skipUnless(HAVE_TEXTS, "saved texts are not republished")
class Quotes(unittest.TestCase):
    def test_final_quotes_verbatim(self):
        for r in rd("coding", "final_table.csv"):
            if r["code"] == "silent":
                self.assertEqual(r["quote"], "")
            else:
                self.assertTrue(r["quote"] and r["location"], (r["work_id"], r["q"]))
                self.assertTrue(quotes.found(r["work_id"], r["quote"]), (r["work_id"], r["q"]))

    def test_coder_quotes_verbatim(self):
        for coder in ("coder_a", "coder_b"):
            for r in rd("coding", f"codes_{coder[-1]}.csv"):
                if r["quote"]:
                    self.assertTrue(quotes.found(r["work_id"], r["quote"]), (coder, r["work_id"], r["q"]))

    def test_essay_and_note_quotes(self):
        essay, note = quotes.norm(open(ESSAY).read()), quotes.norm(open(NOTE).read())
        for r in rd("essay_quotes.csv"):
            self.assertTrue(quotes.found(r["source"], r["quote"]), r["quote"])
            if r["use"] == "essay":
                self.assertIn(quotes.norm(r["quote"]), essay, r["quote"])
            if r["use"] == "note":
                self.assertIn(quotes.norm(r["quote"]), note, r["quote"])


class Coding(unittest.TestCase):
    def test_complete_and_reconciled(self):
        f, g = rd("coding", "codes_a.csv"), rd("coding", "codes_b.csv")
        final = rd("coding", "final_table.csv")
        works = {r["work_id"] for r in rd("coding", "works.csv")}
        for t in (f, g, final):
            self.assertEqual({(r["work_id"], r["q"]) for r in t}, {(w, f"Q{i}") for w in works for i in range(1, 6)})
        sys.path.insert(0, os.path.join(HERE, "coding"))
        import build_final
        rebuilt = build_final.main()
        self.assertEqual([(r["work_id"], r["q"], r["code"], r["quote"]) for r in rebuilt],
                         [(r["work_id"], r["q"], r["code"], r["quote"]) for r in final])

    def test_page_tables_match_csv(self):
        import render_table
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        self.assertTrue(render_table.main(check=True), "run python3 render_table.py")


class PublishedCopies(unittest.TestCase):
    def test_site_copies_identical(self):
        if not os.path.isdir(SITE_COPY):
            self.skipTest("compares with the site copy in the project's working copy; not applicable to a downloaded bundle")
        for rel in ["PROTOCOL.md", "README.md", "test_q045.py", "quotes.py", "render_table.py", "essay_quotes.csv",
                    "search/candidates.csv", "search/screening.csv", "search/search_log.md", "search/fetch_log.csv",
                    "coding/codebook.md", "coding/principles.md", "coding/prompt_template.md", "coding/works.csv",
                    "coding/codes_a.csv", "coding/codes_b.csv", "coding/agreement.json", "coding/reconciliation.csv",
                    "coding/quote_overrides.csv", "coding/overrides.csv", "coding/final_table.csv"]:
            self.assertTrue(filecmp.cmp(os.path.join(HERE, rel), os.path.join(SITE_COPY, rel), shallow=False), rel)


if __name__ == "__main__":
    unittest.main()

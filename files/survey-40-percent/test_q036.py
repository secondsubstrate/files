"""Checks for Q-036. Run: python3 -m unittest test_q036 (from this folder).
The recount tests need numpy, scipy and diptest (requirements.txt) and are skipped without them."""
import csv
import filecmp
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
# True only in the project's own checkout (research/<task>/): the published bundle, wherever it is downloaded or
# committed, lacks the page sources, the registry and this history, and the tests that need them are skipped there.
IN_WORKING_COPY = (os.path.basename(os.path.dirname(HERE)) == "research"
                   and os.path.exists(os.path.join(HERE, "..", "..", "docs", "backlog.md")))
sys.path.insert(0, os.path.join(HERE, "retellings"))
sys.path.insert(0, os.path.join(HERE, "coding"))
import build_table  # noqa: E402

try:
    import analyze  # noqa: E402
    HAVE_STATS = True
except ImportError:
    HAVE_STATS = False

SITE_COPY = os.path.join(HERE, "..", "..", "site", "public", "files", "survey-40-percent")


def read_csv(*parts):
    with open(os.path.join(HERE, *parts), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Recount(unittest.TestCase):
    @unittest.skipUnless(HAVE_STATS, "numpy/scipy/diptest not installed")
    def test_recount_matches_saved_results(self):
        out, dist = analyze.analyze()
        with open(os.path.join(HERE, "results", "summary.json")) as f:
            self.assertEqual(json.loads(json.dumps(out, sort_keys=True)), json.load(f))

    def test_published_medians_reproduced(self):
        with open(os.path.join(HERE, "results", "summary.json")) as f:
            s = json.load(f)
        for key in ("Q14_decode", "Q18_emulation_with_recordings", "Q19_emulation_without_recordings"):
            self.assertTrue(s["questions"][key]["median_reproduced"], key)
        self.assertTrue(s["dip_q14_reproduced"])
        for c in ("ENGRAM", "GENERAL"):
            self.assertEqual(s["cohorts"][c]["Q14_median"], s["cohorts"][c]["Q14_published_median"])


class Retellings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_csv("retellings", "retellings.csv")
        cls.screen = read_csv("retellings", "screening.csv")
        cls.cands = read_csv("retellings", "candidates.csv")

    def test_table_is_built_from_texts(self):
        if not IN_WORKING_COPY and not os.path.isdir(os.path.join(HERE, "retellings", "texts")):
            self.skipTest("needs the saved page texts, which are other authors' work and are not republished")
        built = build_table.build()
        self.assertEqual([r["passage"] for r in built], [r["passage"] for r in self.rows])

    def test_passages_verbatim(self):
        if not IN_WORKING_COPY and not os.path.isdir(os.path.join(HERE, "retellings", "texts")):
            self.skipTest("needs the saved page texts, which are other authors' work and are not republished")
        for r in self.rows:
            self.assertIn(build_table.norm(r["passage"]), build_table.text(r["id"]), r["id"])

    def test_at_least_15(self):
        self.assertGreaterEqual(len(self.rows), 15)
        self.assertEqual(len({r["id"] for r in self.rows}), len(self.rows))

    def test_every_candidate_screened_once(self):
        ids = [r["id"] for r in self.screen]
        self.assertEqual(sorted(ids), sorted(c["id"] for c in self.cands))
        inc = {r["id"] for r in self.screen if r["included"] == "yes"}
        self.assertEqual(inc, {r["id"] for r in self.rows})

    def test_passage_has_survey_number(self):
        import re
        for r in self.rows:
            self.assertRegex(r["passage"], re.compile(r"(40|41|62)\s?(%|percent)|Forty percent"), r["id"])

    def test_window_and_https(self):
        for r in self.rows:
            self.assertTrue("2024-11-01" <= r["date"] <= "2026-12-07", r["id"])
            self.assertTrue(r["url"].startswith("https://"), r["id"])

    def test_protocol_committed_before_table(self):
        def first_commit(path):
            out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", path],
                                 cwd=HERE, capture_output=True, text=True).stdout.split()
            return int(out[-1]) if out else None
        if not IN_WORKING_COPY:
            self.skipTest("needs the history of the project's repository, which is not part of the published bundle")
        p = first_commit("PROTOCOL.md")
        t = first_commit("retellings/retellings.csv")
        self.assertIsNotNone(p)
        if t is not None:
            self.assertLess(p, t)


class Coding(unittest.TestCase):
    def test_final_codes_cover_table(self):
        final = read_csv("coding", "final_codes.csv")
        self.assertEqual({r["id"] for r in final}, {r["id"] for r in read_csv("retellings", "retellings.csv")})
        for r in final:
            others = sum(int(r[c]) for c in r if c not in ("id", "exact"))
            self.assertTrue((int(r["exact"]) == 1) != (others > 0), r["id"])


class Page(unittest.TestCase):
    def test_page_table_matches_csv(self):
        sys.path.insert(0, HERE)
        import render_table
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        self.assertTrue(render_table.main(check=True), "run python3 render_table.py")


class PublishedCopies(unittest.TestCase):
    def test_site_copies_identical(self):
        if not os.path.isdir(SITE_COPY):
            self.skipTest("compares with the site copy in the project's working copy; not applicable to a downloaded bundle")
        for rel in ["results/summary.json", "results/distribution.csv", "retellings/retellings.csv",
                    "retellings/screening.csv", "coding/final_codes.csv", "coding/agreement.json",
                    "PROTOCOL.md", "analyze.py", "README.md", "test_q036.py"]:
            self.assertTrue(filecmp.cmp(os.path.join(HERE, rel), os.path.join(SITE_COPY, rel), shallow=False), rel)


if __name__ == "__main__":
    unittest.main()

"""Checks for Q-062. Run: python3 -m unittest test_q062 (from this directory)."""
import csv, filecmp, json, os, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
# True only in the project's own checkout (research/<task>/): the published bundle, wherever it is downloaded or
# committed, lacks the page sources, the registry and this history, and the tests that need them are skipped there.
IN_WORKING_COPY = (os.path.basename(os.path.dirname(HERE)) == "research"
                   and os.path.exists(os.path.join(HERE, "..", "..", "docs", "backlog.md")))
sys.path.insert(0, HERE)
import quotes, render_table

SITE_COPY = os.path.join(HERE, "..", "..", "site", "public", "files", "emulation-and-ai-risk")
PAGE = render_table.PAGE
rd = lambda *p: list(csv.DictReader(open(os.path.join(HERE, *p), encoding="utf-8")))
HAVE_TEXTS = os.path.exists(os.path.join(HERE, "texts", "C01.txt"))
TYPES = {"established", "argument", "open", "forecast"}
VERDICTS = {"confirmed", "confirmed_in_part", "source_says_otherwise", "no_source"}


def first_commit(path):
    out = subprocess.run(["git", "log", "--follow", "--diff-filter=A", "--format=%ct", "--", path],
                         cwd=HERE, capture_output=True, text=True).stdout.split()
    return int(out[-1]) if out else None


class Protocol(unittest.TestCase):
    def test_protocol_committed_before_tables(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the history of the project's repository, which is not part of the published bundle")
        p = first_commit("PROTOCOL.md")
        self.assertIsNotNone(p)
        for later in ("search/candidates.csv", "coding/premises.csv", "coding/final_table.csv"):
            t = first_commit(later)
            if t is not None:
                self.assertLess(p, t, later)

    def test_first_coding_committed_before_second(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the history of the project's repository, which is not part of the published bundle")
        a, b = first_commit("coding/codes_a.csv"), first_commit("coding/codes_b.csv")
        if a is not None and b is not None:
            self.assertLess(a, b)


class Screening(unittest.TestCase):
    def test_every_candidate_screened_once(self):
        cands = [r["id"] for r in rd("search", "candidates.csv")]
        screened = [r["id"] for r in rd("search", "screening.csv")]
        self.assertEqual(sorted(cands), sorted(screened))
        self.assertEqual(len(set(screened)), len(screened))

    def test_included_match_works_and_ceiling(self):
        inc = {r["work_id"] for r in rd("search", "screening.csv") if r["included"] == "yes"}
        self.assertEqual(inc, {r["work_id"] for r in rd("coding", "works.csv")})
        self.assertLessEqual(len(inc), 20)
        self.assertTrue({"C01", "C02"} <= inc)
        for r in rd("search", "screening.csv"):
            self.assertTrue(r["reason"], r["id"])


class Coding(unittest.TestCase):
    def setUp(self):
        self.final = rd("coding", "final_table.csv")

    def test_premise_counts_per_work(self):
        works = {r["work_id"] for r in rd("coding", "works.csv")}
        for w in works:
            own = [r for r in self.final if r["work_id"] == w and r["added_by"] == "coder_a"]
            added = [r for r in self.final if r["work_id"] == w and r["added_by"] == "coder_b"]
            self.assertTrue(1 <= len(own) <= 8, w)
            self.assertLessEqual(len(added), 3, w)

    def test_both_codings_complete(self):
        ids = [r["premise_id"] for r in rd("coding", "premises.csv")]
        for coder in ("coder_a", "coder_b"):
            codes = {r["premise_id"]: r for r in rd("coding", f"codes_{coder[-1]}.csv")}
            self.assertEqual(sorted(codes), sorted(ids))
            for r in codes.values():
                self.assertIn(r["type"], TYPES)
                self.assertIn(r["checkable"], {"yes", "no"})

    def test_every_disagreement_reconciled(self):
        rec = {(r["premise_id"], r["field"]) for r in rd("coding", "reconciliation.csv")}
        need = set()
        for r in self.final:
            for field in ("type", "checkable"):
                if r[f"coder_a_{field}"] != r[f"coder_b_{field}"]:
                    need.add((r["premise_id"], field))
        self.assertEqual(rec, need)
        for r in rd("coding", "reconciliation.csv"):
            self.assertTrue(r["reason"])
            self.assertIn(r["final"], {r["coder_a"], r["coder_b"]})

    def test_verdicts(self):
        for r in self.final:
            self.assertIn(r["type"], TYPES)
            self.assertIn(r["side"], {"risk", "safety", "moot"})
            if r["checkable"] == "yes":
                self.assertIn(r["verdict"], VERDICTS, r["premise_id"])
                self.assertNotEqual(r["type"], "forecast", r["premise_id"])
                self.assertTrue(r["sources"], r["premise_id"])
                if r["verdict"] != "no_source":
                    self.assertTrue(r["source_quotes"], r["premise_id"])
                if r["verdict"] != "confirmed":
                    self.assertTrue(r["note"], r["premise_id"])
            else:
                self.assertEqual(r["verdict"], "", r["premise_id"])
        self.assertGreaterEqual(sum(r["checkable"] == "yes" for r in self.final), 5)  # kill criterion (b)

    def test_agreement_file_matches(self):
        a = json.load(open(os.path.join(HERE, "coding", "agreement.json")))
        self.assertEqual(a["final"]["premises"], len(self.final))
        self.assertEqual(a["final"]["checkable"], sum(r["checkable"] == "yes" for r in self.final))


@unittest.skipUnless(HAVE_TEXTS, "saved texts are not republished")
class Quotes(unittest.TestCase):
    def test_premise_quotes_verbatim(self):
        for r in rd("coding", "final_table.csv"):
            self.assertTrue(quotes.found("texts", r["work_id"], r["quote"]), r["premise_id"])

    def test_source_quotes_verbatim(self):
        for r in rd("verification.csv"):
            if r["verdict"] == "no_source":
                self.assertEqual(r["source_quote"], "", r["premise_id"])
            else:
                self.assertTrue(quotes.found(r["source_kind"], r["source_id"], r["source_quote"]),
                                (r["premise_id"], r["source_id"]))

    def test_page_quotes_from_2011_report_and_roadmap(self):
        page = quotes.norm(open(PAGE, encoding="utf-8").read())
        for kind, ident, q in rd("page_quotes.csv") and [(r["kind"], r["id"], r["quote"]) for r in rd("page_quotes.csv")]:
            self.assertTrue(quotes.found(kind, ident, q), q)
            self.assertIn(quotes.norm(q), page, q)


class Page(unittest.TestCase):
    def test_tables_match_csv(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        text = open(PAGE, encoding="utf-8").read()
        self.assertEqual(text, render_table.render(text))

    def test_numbers_in_prose(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        text = open(PAGE, encoding="utf-8").read()
        final = rd("coding", "final_table.csv")
        a = json.load(open(os.path.join(HERE, "coding", "agreement.json")))
        t = a["final"]["type"]
        chk = [r for r in final if r["checkable"] == "yes"]
        for s in (f"{len(final)} premises, {t['argument']} are arguments, {t['forecast']} are forecasts, {t['open']} are marked open",
                  f"{t['established']} are offered as established fact",
                  f"{sum(r['type'] == 'established' for r in chk)} offered as fact, and the factual part of {sum(r['type'] == 'argument' for r in chk)} arguments",
                  f"For {len(chk)}, a source could in principle", f"We checked {sum(r['verdict'] != 'no_source' for r in chk)} of the {len(chk)} against a source",
                  f"the other {sum(r['verdict'] == 'no_source' for r in chk)} have the verdict",
                  f"{t['argument']} were coded as arguments and {t['forecast']} as forecasts",
                  f"for {a['type']['same']} of {a['type']['of']}", f"for {a['checkable']['same']} of {a['checkable']['of']}",
                  f"{len(rd('search', 'candidates.csv'))} candidates were screened",
                  f"added {a['n_added_by_second_coder']} premises"):
            self.assertIn(s, text, s)

    def test_no_position_words(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        text = open(PAGE, encoding="utf-8").read().lower()
        for bad in ("we believe", "we predict", "we expect", "in our view", "we conclude that emulation"):
            self.assertNotIn(bad, text)

    def test_site_copy_in_sync(self):
        if not os.path.isdir(SITE_COPY):
            self.skipTest("compares with the site copy in the project's working copy; not applicable to a downloaded bundle")
        for rel in ("PROTOCOL.md", "README.md", "verification.csv", "coding/final_table.csv", "coding/premises.csv",
                    "coding/codes_a.csv", "coding/codes_b.csv", "coding/reconciliation.csv",
                    "search/screening.csv", "search/candidates.csv"):
            self.assertTrue(filecmp.cmp(os.path.join(HERE, rel), os.path.join(SITE_COPY, rel), shallow=False), rel)
        self.assertFalse(os.path.exists(os.path.join(SITE_COPY, "texts")))
        self.assertFalse(os.path.exists(os.path.join(SITE_COPY, "sources")))


if __name__ == "__main__":
    unittest.main()

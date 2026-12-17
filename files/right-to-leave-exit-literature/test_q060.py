"""Checks for Q-060. Run: python3 -m unittest test_q060 (from this directory)."""
import csv, filecmp, hashlib, os, re, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
# True only in the project's own checkout (research/<task>/): the published bundle, wherever it is downloaded or
# committed, lacks the page sources, the registry and this history, and the tests that need them are skipped there.
IN_WORKING_COPY = (os.path.basename(os.path.dirname(HERE)) == "research"
                   and os.path.exists(os.path.join(HERE, "..", "..", "docs", "backlog.md")))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "coding"))
import quotes

ROOT = os.path.join(HERE, "..", "..")
ESSAY = os.path.join(ROOT, "site", "content", "articles", "right-to-leave.md")
NOTE = os.path.join(ROOT, "site", "content", "articles", "right-to-leave-prior-work.md")
CORRECTIONS = os.path.join(ROOT, "site", "content", "corrections.md")
SITE_COPY = os.path.join(ROOT, "site", "public", "files", "right-to-leave-exit-literature")
HAVE_TEXTS = os.path.exists(os.path.join(HERE, "texts", "X06.txt"))
NEW = ("**Objection 6: a right to leave is not enough.**", "*Reply.* **Argument.** Carrying these objections",
       "*Open:* three questions we take from this literature")
# SHA-256 of each principle's opening paragraph as published before Q-059 (same values as test_q059.py).
PRINCIPLES = {
    "P1": "d8f16e5a482ae8e09c6de2d541e167c807df62361ace05aa33cef07005b81deb",
    "P2": "139ebc19441150313e18f7782cfccb60a4c2977bf3f28451ad08fb1130c34e0d",
    "P3": "4b66dac430e303a2186174444100d0e20a948ba3b6f3827d3f50453bf7aa4f0a",
    "P4": "57fbc01350f35ed1d1ed06f8ae7087bc778f60db44d975e4889be6e9eb0b1974",
    "P5": "a3e2fc54a10fc9ceafbf0d5f531f2a52f97bd01b2dd067eae7940bd4586877a6",
}
PUBLISHED = ["PROTOCOL.md", "README.md", "test_q060.py", "quotes.py", "render_table.py", "objections.csv",
             "essay_quotes.csv", "page_notes.csv", "search/fetch_log.csv", "search/search_log.md",
             "coding/codebook.md", "coding/coder_prompt.md", "coding/essay_snapshot.md", "coding/build.py",
             "coding/codes_a.csv", "coding/codes_b.csv", "coding/agreement.json",
             "coding/reconciliation.csv", "coding/final_table.csv"]


def rd(*p):
    with open(os.path.join(HERE, *p), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def first_commit(path):
    out = subprocess.run(["git", "log", "--follow", "--diff-filter=A", "--format=%ct", "--", path],
                         cwd=HERE, capture_output=True, text=True).stdout.split()
    return int(out[-1]) if out else None


def new_paragraphs():
    paras = [p for p in open(ESSAY, encoding="utf-8").read().split("\n") if p.startswith(NEW)]
    assert len(paras) == 3, len(paras)
    return paras


class Protocol(unittest.TestCase):
    def test_order_of_first_commits(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the history of the project's repository, which is not part of the published bundle")
        t = [first_commit(p) for p in ("PROTOCOL.md", "objections.csv", "coding/codes_a.csv", "coding/codes_b.csv")]
        self.assertTrue(all(x is not None for x in t), t)
        self.assertLess(t[0], t[1])
        self.assertLess(t[1], t[2])
        self.assertLess(t[2], t[3])
        self.assertLessEqual(t[3], first_commit("coding/final_table.csv"))

    def test_limits(self):
        works = [r for r in rd("search", "fetch_log.csv")]
        self.assertLessEqual(len(works), 12)
        objections = {r["id"] for r in rd("objections.csv")}
        self.assertLessEqual(len(objections), 12)
        self.assertEqual({r["id"] for r in rd("objections.csv") if r["role"] == "main"}, objections)


@unittest.skipUnless(HAVE_TEXTS, "saved texts are not republished")
class Quotes(unittest.TestCase):
    def test_objection_quotes_verbatim(self):
        saved = {r["id"] for r in rd("search", "fetch_log.csv") if r["status"] == "saved"}
        for r in rd("objections.csv"):
            self.assertIn(r["source_text"], saved)
            self.assertIn(r["basis"], ("primary", "secondary"))
            self.assertTrue(r["quote"] and r["location"])
            self.assertTrue(quotes.found(r["source_text"], r["quote"]), (r["id"], r["quote"]))

    def test_essay_and_note_quotes(self):
        essay = quotes.norm("\n".join(new_paragraphs()))
        note = quotes.norm(open(NOTE, encoding="utf-8").read())
        for r in rd("essay_quotes.csv"):
            if r["source"].startswith("hit_"):
                src = quotes.norm(open(os.path.join(HERE, "search", r["source"] + ".txt"), encoding="utf-8").read())
                self.assertTrue(quotes.found_in(src, r["quote"]), r["quote"])
            else:
                self.assertTrue(quotes.found(r["source"], r["quote"]), r["quote"])
            self.assertIn(quotes.norm(r["quote"]), essay if r["use"] == "essay" else note, r["quote"])

    def test_every_quotation_in_new_paragraphs_is_listed(self):
        listed = {quotes.norm(r["quote"]) for r in rd("essay_quotes.csv") if r["use"] == "essay"}
        quoted = re.findall(r'"([^"]+)"', "\n".join(new_paragraphs()))
        self.assertGreaterEqual(len(quoted), 10)
        for q in quoted:
            self.assertIn(quotes.norm(q), listed, q)


class Coding(unittest.TestCase):
    def test_essay_quotes_of_both_coders(self):
        for name in ("codes_a.csv", "codes_b.csv"):
            rows = rd("coding", name)
            self.assertEqual([r["id"] for r in rows], [f"O{i:02d}" for i in range(1, 13)])
            for r in rows:
                if r["code"] in ("answers", "partly"):
                    self.assertTrue(quotes.found("essay", r["essay_quote"]), (name, r["id"]))
                if r["code"] != "not_applicable":
                    self.assertTrue(r["bears_on"], (name, r["id"]))

    def test_final_table_rebuilds(self):
        import build
        final, agreement = build.main(write=False)
        self.assertEqual([(r["id"], r["final_code"]) for r in final],
                         [(r["id"], r["final_code"]) for r in rd("coding", "final_table.csv")])
        import json
        self.assertEqual(agreement, json.load(open(os.path.join(HERE, "coding", "agreement.json"), encoding="utf-8")))

    def test_page_table_matches_csv(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        import render_table
        self.assertTrue(render_table.main(check=True), "run python3 render_table.py")

    def test_page_figures(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        import json
        a = json.load(open(os.path.join(HERE, "coding", "agreement.json"), encoding="utf-8"))
        note = open(NOTE, encoding="utf-8").read()
        self.assertIn(f"agreed on {a['code_agree']} of {a['objections']} (Cohen's κ {a['cohen_kappa']:.2f})", note)
        self.assertIn(f"for {a['bears_on_identical']} of {a['objections']} (mean overlap {a['bears_on_mean_jaccard']:.2f})", note)
        self.assertEqual(a["final_counts"], {"partly": 9, "answers": 2, "does_not_answer": 1})
        self.assertIn("answered two, answered nine in part and did not answer one", open(CORRECTIONS, encoding="utf-8").read())


@unittest.skipUnless(IN_WORKING_COPY, "needs the essay's Markdown source and the corrections log, which are in the project's working copy, not in the published bundle")
class Essay(unittest.TestCase):
    def test_principles_unchanged(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        got = {}
        for p in open(ESSAY, encoding="utf-8").read().split("\n"):
            m = re.match(r"\*\*(P[1-5])\. ", p)
            if m:
                got[m.group(1)] = hashlib.sha256(p.encode("utf-8")).hexdigest()
        self.assertEqual(got, PRINCIPLES)

    def test_only_three_paragraphs_added_below_the_header(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        old = open(os.path.join(HERE, "coding", "essay_snapshot.md"), encoding="utf-8").read().split("\n")
        new = open(ESSAY, encoding="utf-8").read().split("\n")
        added = [p for p in new if p and p not in old]
        # three paragraphs, the "Updated" note and, since 8 December 2026 (Q-073), the closing paragraph,
        # whose last sentence "We log every correction." was replaced
        self.assertEqual(len(added), 5, [p[:40] for p in added])
        self.assertEqual(sum(p.startswith(NEW) for p in added), 3)
        self.assertEqual(sum(p.startswith("If you work on consent") for p in added), 1)
        self.assertEqual([p for p in old if p and p not in new],
                         [p for p in old if p.startswith(("*Updated 7 December 2026", "If you work on consent"))])

    def test_labels_and_caveat(self):
        a, b, c = new_paragraphs()
        self.assertIn("**Established.**", a)
        self.assertIn("**Argument.**", b)
        self.assertTrue(c.startswith("*Open:*"))
        self.assertIn("not about minds that could be copied", a)
        self.assertIn("is our step, not these authors'", b)

    def test_corrections_entry(self):
        text = open(CORRECTIONS, encoding="utf-8").read()
        self.assertIn("The wording of P1 to P5 is unchanged. This is an omission we found ourselves", text)


class PublishedCopies(unittest.TestCase):
    def test_site_copies_identical(self):
        if not os.path.isdir(SITE_COPY):
            self.skipTest("compares with the site copy in the project's working copy; not applicable to a downloaded bundle")
        for rel in PUBLISHED:
            self.assertTrue(filecmp.cmp(os.path.join(HERE, rel), os.path.join(SITE_COPY, rel), shallow=False), rel)
        self.assertFalse(os.path.exists(os.path.join(SITE_COPY, "texts")))


if __name__ == "__main__":
    unittest.main()

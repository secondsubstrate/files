"""Checks for Q-061. Run: python3 -m unittest test_q061 (from this directory)."""
import csv, hashlib, json, os, re, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
# True only in the project's own checkout (research/<task>/): the published bundle, wherever it is downloaded or
# committed, lacks the page sources, the registry and this history, and the tests that need them are skipped there.
IN_WORKING_COPY = (os.path.basename(os.path.dirname(HERE)) == "research"
                   and os.path.exists(os.path.join(HERE, "..", "..", "docs", "backlog.md")))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "coding"))
import quotes, select_statements as sel, wikitext  # noqa: E402
from agreement import final_code, kappa  # noqa: E402

REVID, SHA1 = 1389689900, "53dd7babc8806afd01b4d99048a74282d168f769"
# What the published bundle does not carry (see README.md, "What a reader can rerun").
HAVE_ARTICLE = IN_WORKING_COPY or (os.path.exists(wikitext.SRC) and os.path.exists(os.path.join(HERE, "plain", "refs.csv")))
NEED_ARTICLE = "needs the article's wikitext and plain text: run python3 fetch.py && python3 wikitext.py first"
REGISTRY = os.path.join(HERE, "..", "..", "docs", "registry", "claims.json")
PAGE = os.path.join(HERE, "..", "..", "site", "content", "articles", "wikipedia-mind-uploading-check.md")


def have_sources():
    """True if every source text that references.csv marks as saved by us is here (they are not republished)."""
    saved = [r["marker"] for r in rows("references.csv") if r["text_saved_by_us"] == "yes"]
    return all(os.path.exists(os.path.join(HERE, "sources", m + ".txt")) for m in saved)


# Dates in correction lines that the saved source text does not spell out (publication years and the year a plan refers to).
DATES_NOT_IN_SOURCE_TEXT = {("W38", "2026"), ("W38", "2027"), ("W36", "2009"), ("W54", "2011"), ("W22", "2025")}


def rows(*path):
    with open(os.path.join(HERE, *path), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def strip_markers(s):
    return wikitext.norm(re.sub(r" ?\[r\d+\]", "", s))


@unittest.skipUnless(IN_WORKING_COPY or os.path.exists(wikitext.SRC), "needs the article's wikitext: run python3 fetch.py first")
class Article(unittest.TestCase):
    def setUp(self):
        with open(wikitext.SRC, encoding="utf-8") as f:
            self.raw = f.read()

    def test_pinned_revision(self):
        self.assertEqual(hashlib.sha1(self.raw.encode("utf-8")).hexdigest(), SHA1)

    def test_plain_text_is_reproduced(self):
        if not HAVE_ARTICLE:
            self.skipTest(NEED_ARTICLE)
        secs, refs = wikitext.sections(self.raw)
        with open(os.path.join(HERE, "plain", "sections.json"), encoding="utf-8") as f:
            saved = json.load(f)
        self.assertEqual(saved, {"revid": REVID, "sections": secs})
        self.assertEqual([r["marker"] for r in rows("plain", "refs.csv")], [r["marker"] for r in refs])
        joined = "\n".join(s["text"] for s in secs)
        for junk in ("{{", "}}", "[[", "]]", "<ref", "</ref>"):
            self.assertNotIn(junk, joined)

    def test_every_candidate_and_statement_is_verbatim(self):
        secs = {s["section"]: strip_markers(s["text"]) for s in wikitext.sections(self.raw)[0]}
        for name in (("extraction", "candidates_extractor.csv"), ("statements.csv",), ("final_table.csv",)):
            for r in rows(*name):
                self.assertIn(wikitext.norm(r["quote"]), secs[r["section"]], (name, r.get("id") or r.get("n")))

    def test_scope(self):
        allowed = ("Lead", "Theoretical benefits and applications > Speed", "Relevant technologies and techniques",
                   "Issues > Emulation timelines and AI risk")
        for r in rows("statements.csv"):
            self.assertTrue(r["section"] == allowed[0] or r["section"] == allowed[1] or r["section"].startswith(allowed[2])
                            or r["section"] == allowed[3], r["section"])

    def test_what_the_page_says_is_absent(self):
        text = "\n".join(s["text"] for s in wikitext.sections(self.raw)[0]).lower()
        for word in ("flywire", "microns", "eon systems", "state of brain emulation", "h01", "oregon"):
            self.assertNotIn(word, text)
        self.assertEqual(len(re.findall(r"connectom", text)), 2)  # "connectomics" in the lead, "Connectome" in See also
        self.assertIn("around 100 trillion", text)
        self.assertIn("10^15 synapses", text)
        self.assertIn("update section: date=june 2024", text)


class Selection(unittest.TestCase):
    def test_statements_reproduced(self):
        if not HAVE_ARTICLE:
            self.skipTest("needs the article's wikitext and plain text: run python3 fetch.py && python3 wikitext.py first")
        before = open(os.path.join(HERE, "statements.csv"), encoding="utf-8").read()
        subprocess.run([sys.executable, os.path.join(HERE, "select_statements.py")], check=True, capture_output=True)
        self.assertEqual(open(os.path.join(HERE, "statements.csv"), encoding="utf-8").read(), before)
        self.assertEqual(len(rows("statements.csv")), 60)

    def test_quotas(self):
        self.assertEqual(sel.quotas({"a": 3, "b": 2}, 60), {"a": 3, "b": 2})
        q = sel.quotas({"a": 50, "b": 30, "c": 20}, 10)
        self.assertEqual(q, {"a": 5, "b": 3, "c": 2})
        q = sel.quotas({"a": 1, "b": 1, "c": 1}, 2)
        self.assertEqual(sum(q.values()), 2)
        self.assertEqual(q["a"], 1)  # ties go to the earlier section

    def test_attached(self):
        text = "First fact. [r1] Second fact (a number [r2]), and a clause. Third fact. [r3]\nAlone."
        self.assertEqual(sel.attached(text, "First fact."), (["r1"], "own"))
        self.assertEqual(sel.attached(text, "Third fact."), (["r3"], "own"))
        self.assertEqual(sel.attached(text, "Second fact (a number), and a clause."), (["r2"], "own"))
        self.assertEqual(sel.attached("One. Two. [r5]", "One."), (["r5"], "next"))
        self.assertEqual(sel.attached(text, "Alone."), ([], "none"))


class Coding(unittest.TestCase):
    def test_final_code_rule(self):
        self.assertEqual(final_code("differs", "yes"), "differs")
        self.assertEqual(final_code("supported", "yes"), "outdated")
        self.assertEqual(final_code("unsourced", "no"), "unsourced")
        self.assertEqual(final_code("uncheckable", "na"), "uncheckable")

    def test_kappa(self):
        self.assertEqual(kappa(list("aabb"), list("aabb")), (1.0, 1.0))
        po, k = kappa(list("aabb"), list("abab"))
        self.assertEqual((po, round(k, 6)), (0.5, 0.0))

    def test_both_coders_coded_all_rows_with_valid_values(self):
        ids = [r["id"] for r in rows("statements.csv")]
        for name in ("codes_a.csv", "codes_b.csv"):
            coded = rows("coding", name)
            self.assertEqual([r["id"] for r in coded], ids)
            for r in coded:
                self.assertIn(r["source_check"], ("supported", "differs", "unsourced", "uncheckable"))
                self.assertIn(r["outdated"], ("yes", "no", "na"))
                self.assertEqual(bool(r["differs_kind"]), r["source_check"] == "differs", r["id"])

    def test_final_table_is_built_from_the_inputs(self):
        subprocess.run([sys.executable, os.path.join(HERE, "build_final.py"), "--check"], check=True, capture_output=True)

    def test_source_quotations_are_in_the_saved_sources(self):
        if not (IN_WORKING_COPY or have_sources()):
            self.skipTest("needs the saved texts of the cited sources, which are other authors' work and are not republished")
        n = 0
        for r in rows("final_table.csv"):
            cell = r["evidence"] + " ; " + r["notes"]
            n += len(list(quotes.segments(cell)))
            self.assertEqual(quotes.missing(cell), [], r["id"])
            if r["code"] in ("supported", "differs", "outdated"):
                self.assertTrue(list(quotes.segments(r["evidence"])) or "Table" in r["evidence"] or "title" in r["evidence"], r["id"])
            if r["differs_kind"] == "not_in_source":   # Deviation 4: absence needs the whole source, and it must be the sentence's own marker
                self.assertEqual(r["refs_rule"], "own", r["id"])
        self.assertGreater(n, 50)

    def test_unsourced_and_uncheckable_follow_the_rules(self):
        for r in rows("final_table.csv"):
            if r["code"] == "unsourced":
                self.assertIn(r["refs_rule"], ("none", "next"), r["id"])       # Deviation 3: never for the sentence's own marker
            if r["source_check"] == "differs" and r["differs_kind"] == "not_in_source":
                self.assertEqual(r["refs_rule"], "own", r["id"])
            if r["outdated"] == "yes":
                self.assertTrue(r["later_source"], r["id"])

    def test_corrections(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the claims registry and the saved source texts from the project's working copy")
        table = {r["id"]: r for r in rows("final_table.csv")}
        with open(REGISTRY, encoding="utf-8") as f:
            registry = {c["id"] for c in json.load(f)["claims"]}
        cor = rows("coding", "corrections.csv")
        for r in cor:
            want = "differs" if r["kind"] == "difference" else "outdated"
            self.assertEqual(table[r["id"]]["code"], want, r["id"])
            for sid in r["registry"].split():
                self.assertIn(sid, registry)
            src = " ".join(quotes.source(s) for s in r["saved_source"].split())
            # words quoted in a correction line, and passages given as the source's words, are in the saved source
            for frag in re.findall(r'"([^"]*)"', r["correction_line"]) + re.findall(r"“([^”]*)”", r["source_says"] + " " + r["cited_source"]):
                self.assertIn(quotes.norm(frag).strip("'."), src, (r["id"], frag))
            for num in re.findall(r"\d[\d,.]*\d", r["correction_line"]):
                if (r["id"], num) in DATES_NOT_IN_SOURCE_TEXT:
                    continue
                self.assertIn(num.replace(",", ""), src.replace(",", ""), (r["id"], num))
        self.assertEqual(sorted(r["id"] for r in cor), sorted(i for i, r in table.items() if r["code"] in ("differs", "outdated")))

    def test_review_changes_and_details(self):
        if not (IN_WORKING_COPY or have_sources()):
            self.skipTest("needs the saved texts of the cited sources, which are other authors' work and are not republished")
        table = {r["id"]: r for r in rows("final_table.csv")}
        for r in rows("coding", "review_changes.csv"):
            self.assertEqual(table[r["id"]]["source_check"] + (":" + table[r["id"]]["differs_kind"] if table[r["id"]]["differs_kind"] else ""),
                             r["after_review"], r["id"])
        for r in rows("coding", "details.csv"):
            self.assertEqual(table[r["id"]]["code"], "supported", r["id"])   # a flagged detail only on a supported row
            for frag in re.findall(r"'([^']{12,})'", r["what"]):
                refs = [m for m in table[r["id"]]["refs"].split() if os.path.exists(os.path.join(HERE, "sources", m + ".txt"))]
                self.assertTrue(any(quotes.norm(frag).strip("'.") in quotes.source(m) for m in refs), (r["id"], frag))

    def test_page_tables_are_rendered_from_the_data(self):
        if not IN_WORKING_COPY:
            self.skipTest("needs the page's Markdown source, which is in the project's working copy, not in the published bundle")
        subprocess.run([sys.executable, os.path.join(HERE, "render_table.py"), "--check"], check=True, capture_output=True)

    def test_stop_rule_a(self):
        res = json.load(open(os.path.join(HERE, "results.json")))
        self.assertGreaterEqual(res["statements"], 30)
        self.assertGreaterEqual(res["differs_plus_outdated"], 5)
        self.assertGreaterEqual(res["codes_before_review"]["differs"] + res["codes_before_review"]["outdated"], 5)  # the rule was met before the review too
        self.assertEqual(sum(res["codes"].values()), 60)


if __name__ == "__main__":
    unittest.main()

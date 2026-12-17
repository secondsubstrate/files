"""Tests for Q-058. Run: python3 -m unittest test_scorecard"""
import csv
import filecmp
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scorecard as sc  # noqa: E402

PUBLISHED = HERE.parent.parent / "site" / "public" / "files" / "connectome-forecasts"


def norm(s: str) -> str:
    """Whitespace-insensitive comparison; page numbers that pdftotext leaves between lines are dropped."""
    s = re.sub(r"\n\s*\d{1,3}\s*\n", "\n", s)
    return re.sub(r"\s+", " ", s).strip()


def M(id="m", when="2020-01-01", covers="x", kind="connectome", teams="a", proofread="part", activity="no", report="paper"):
    return sc.Map(id, date.fromisoformat(when), "fly", frozenset(covers.split(";")), kind, frozenset(teams.split(";")), proofread, activity, report)


def T(objects="x", deliverable="connectome", own="", proof=False, act=""):
    return sc.Target("t", "main", "fly", tuple(objects.split("+")), deliverable, own, proof, act)


class Rules(unittest.TestCase):
    def test_object_kind_team(self):
        self.assertTrue(sc.delivers(M(), T(), "x"))
        self.assertFalse(sc.delivers(M(covers="y"), T(), "x"))
        self.assertFalse(sc.delivers(M(kind="image"), T(), "x"))                    # an image volume is not a connectome
        self.assertTrue(sc.delivers(M(kind="connectome"), T(deliverable="image"), "x"))  # a connectome implies the images
        self.assertFalse(sc.delivers(M(teams="b"), T(own="a"), "x"))
        self.assertTrue(sc.delivers(M(teams="a;b"), T(own="b"), "x"))

    def test_proofreading_and_activity(self):
        self.assertFalse(sc.delivers(M(proofread="part"), T(proof=True), "x"))
        self.assertTrue(sc.delivers(M(proofread="full"), T(proof=True), "x"))
        self.assertFalse(sc.delivers(M(), T(act="part"), "x"))
        self.assertTrue(sc.delivers(M(activity="part"), T(act="part"), "x"))
        self.assertFalse(sc.delivers(M(activity="part"), T(act="whole"), "x"))
        self.assertTrue(sc.delivers(M(activity="whole"), T(act="whole"), "x"))

    def test_automated_segmentation_is_not_a_connectome(self):
        self.assertFalse(sc.delivers(M(kind="auto"), T(), "x"))
        self.assertTrue(sc.delivers(M(kind="auto"), T(deliverable="auto"), "x"))
        self.assertTrue(sc.delivers(M(kind="connectome"), T(deliverable="auto"), "x"))
        self.assertTrue(sc.delivers(M(kind="auto"), T(deliverable="image"), "x"))

    def test_only_reports_strictly_after_the_forecast_and_by_status_date(self):
        made = date(2020, 1, 1)
        self.assertIsNone(sc.first_meeting(T(), [M(when="2020-01-01")], made))
        self.assertEqual(sc.first_meeting(T(), [M(when="2020-01-02")], made)[0], date(2020, 1, 2))
        self.assertIsNone(sc.first_meeting(T(), [M(when="2026-12-08")], made))
        self.assertTrue(sc.existed_before(T(), [M(when="2020-01-01")], made))
        self.assertFalse(sc.existed_before(T(), [M(when="2020-01-02")], made))

    def test_composite_target_needs_every_part(self):
        maps = [M("a", "2021-01-01", "x"), M("b", "2022-01-01", "y")]
        self.assertEqual(sc.first_meeting(T("x+y"), maps, date(2020, 1, 1)), (date(2022, 1, 1), ["a", "b"]))
        self.assertIsNone(sc.first_meeting(T("x+z"), maps, date(2020, 1, 1)))
        # a part that already existed is credited; the date is that of the outstanding part
        self.assertEqual(sc.first_meeting(T("x+y"), maps, date(2021, 6, 1)), (date(2022, 1, 1), ["a (earlier)", "b"]))
        self.assertIsNone(sc.first_meeting(T("x+y"), maps, date(2023, 1, 1)))     # nothing outstanding
        self.assertTrue(sc.existed_before(T("x+y"), maps, date(2023, 1, 1)))

    def test_verdicts(self):
        dl = date(2022, 12, 31)
        self.assertEqual(sc.verdict(date(2022, 12, 31), dl)[0], "on time")
        self.assertEqual(sc.verdict(date(2023, 1, 1), dl)[0], "late")
        self.assertEqual(sc.verdict(date(2023, 12, 31), dl, sc.GRACE_DAYS)[0], "on time")
        self.assertEqual(sc.verdict(date(2024, 1, 1), dl, sc.GRACE_DAYS)[0], "late")
        self.assertEqual(sc.verdict(None, dl), ("not reached", None))
        self.assertAlmostEqual(sc.verdict(date(2025, 10, 5), dl)[1], 2.76, places=2)

    def test_month_precision_dates(self):
        self.assertEqual(sc.made_after("2012-02"), date(2012, 2, 29))
        self.assertEqual(sc.made_after("2019-12"), date(2019, 12, 31))
        self.assertEqual(sc.d("2012-02"), date(2012, 2, 1))


class Data(unittest.TestCase):
    def setUp(self):
        self.f = sc.read(sc.DATA / "forecasts.csv")
        self.t = sc.read(sc.DATA / "targets.csv")
        self.m = sc.read(sc.DATA / "maps.csv")

    def test_inputs_regenerate_from_build_inputs(self):
        spec = importlib.util.spec_from_file_location("build_inputs", sc.DATA / "build_inputs.py")
        b = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(b)
        with tempfile.TemporaryDirectory() as tmp:
            b.HERE = Path(tmp)
            b.main()
            for name in ("forecasts.csv", "targets.csv", "maps.csv"):
                self.assertTrue(filecmp.cmp(Path(tmp) / name, sc.DATA / name, shallow=False), name)

    def check_quote(self, row_id: str, quote: str, source: str):
        path = sc.DATA / "sources" / f"{source}.txt"
        self.assertTrue(path.exists(), f"{row_id}: no saved passage {path.name}")
        text = norm(path.read_text(encoding="utf-8"))
        for part in quote.split("[...]"):
            part = norm(part)
            self.assertTrue(part and part in text, f"{row_id}: not found in {path.name}: {part[:80]!r}")

    def test_every_quotation_is_in_its_saved_passage(self):
        for r in self.f:
            self.check_quote(r["id"], r["quote"], r["source"])
        for r in self.m:
            self.check_quote(r["id"], r["quote"], r["source"])

    def test_forecasts_complete(self):
        ids = [r["id"] for r in self.f]
        self.assertEqual(len(ids), len(set(ids)))
        for r in self.f:
            for k in ("author", "work", "date_made", "url", "locator", "quote", "kind"):
                self.assertTrue(r[k], f"{r['id']}: empty {k}")
            self.assertTrue(r["url"].startswith("https://"))
            self.assertIn(r["kind"], ("forecast", "goal", "retelling"))
            if r["scored"] == "yes":
                self.assertTrue(r["deadline"] and r["deadline_text"] and not r["why_not_scored"], r["id"])
                self.assertNotEqual(r["kind"], "retelling", r["id"])
            else:
                self.assertTrue(r["why_not_scored"] and not r["deadline"], r["id"])

    def test_at_least_eight_due_forecasts(self):   # the task's threshold (kill criterion b)
        due = [r for r in self.f if r["scored"] == "yes" and sc.d(r["deadline"]) <= sc.AS_OF]
        self.assertGreaterEqual(len(due), 8)

    def test_targets_and_maps_valid(self):
        scored = {r["id"] for r in self.f if r["scored"] == "yes"}
        self.assertEqual({r["id"] for r in self.t if r["reading"] == "main"}, scored)
        covered = {c for m in self.m for c in m["covers"].split(";")}
        for r in self.t:
            self.assertIn(r["reading"], ("main", "strict", "loose"))
            self.assertIn(r["deliverable"], sc.KINDS)
        for m in self.m:
            self.assertTrue(m["url"].startswith("https://"), m["id"])
            self.assertLessEqual(sc.d(m["date"]), sc.AS_OF)
        # targets with no map at all must be the ones we report as not delivered
        missing = {o for r in self.t for o in r["objects"].split("+")} - covered
        self.assertEqual(missing, {"mouse_brain", "mouse_tenth", "human_brain", "mouse_hippocampus_2pct"})


class Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = sc.score()
        cls.v = {r["id"]: r for r in cls.res["rows"]}

    def test_tally(self):
        E = {sc.EXISTED: 0}
        self.assertEqual(self.res["tallies"]["main"], {"on time": 5, "late": 5, "not reached": 2, **E})
        self.assertEqual(self.res["tallies"]["grace_1y"], {"on time": 7, "late": 3, "not reached": 2, **E})
        self.assertEqual(self.res["tallies"]["no_abstracts"], {"on time": 4, "late": 6, "not reached": 2, **E})
        self.assertEqual(self.res["tallies"]["permissive"], {"on time": 5, "late": 4, "not reached": 2, sc.EXISTED: 1})
        self.assertEqual(sum(self.res["tallies"]["strict"].values()), 12)
        self.assertEqual(len(self.res["not_due"]), 6)

    def test_key_verdicts(self):
        self.assertEqual(self.v["RUBIN17"]["met_by"], "FLYWIRE")
        self.assertEqual(self.v["RUBIN17"]["delay_years"], "0.65")
        self.assertEqual(self.v["RUBIN17"]["met_on"], "2023-06-27")
        self.assertEqual(self.v["HHMI20a"]["met_on"], "2025-10-05")
        self.assertEqual(self.v["DENK12"]["verdict"], "not reached")
        self.assertEqual(self.v["WT23"]["verdict"], "on time")
        self.assertEqual(self.v["WT23"]["met_by"], "FLYWIRE+MANC (earlier)")
        self.assertEqual(self.v["MIC17"]["verdict"], "not reached")
        self.assertEqual(self.v["JAN23b"]["met_by"], "OL_ABS")
        sens = {(s["id"], s["reading"]): s for s in self.res["sens"]}
        self.assertEqual(sens[("MIC17", "loose")]["delay_years"], "0.49")
        self.assertEqual(sens[("HHMI20a", "loose")]["met_by"], "FLYWIRE+MANC_ABS")
        self.assertEqual(sens[("BRAIN14", "loose")]["met_by"], "ZF22")
        self.assertEqual(self.v["BRAIN14"]["met_by"], "FFW_ABS")
        self.assertEqual(self.v["BRAIN14"]["delay_years"], "5.77")
        self.assertEqual(sens[("MIC17", "permissive")]["verdict"], "not reached")
        self.assertEqual(sens[("WT23b", "permissive")]["verdict"], "on time")   # proofreading still required
        self.assertEqual(self.v["SEUNG20"]["delay_years"], "0.57")
        self.assertEqual(sens[("RUBIN17", "permissive")]["met_by"], "FAFB_AUTO")
        self.assertEqual(sens[("ECK23", "permissive")]["verdict"], sc.EXISTED)
        self.assertEqual(sens[("JAN23b", "no_abstracts")]["verdict"], "late")

    def test_fly_brain_abstract_of_2022(self):
        """Q-064. Main entry (central brain only) changes nothing; read as a whole-brain connectome with
        proofreading unfinished it moves RUBIN17 and removes ECK23; read as fully proofread it would also
        remove the three forecasts of 2023 that ask for a finished connectome."""
        sens = {(s["id"], s["reading"]): s for s in self.res["sens"]}
        self.assertEqual(sens[("RUBIN17", "abstract_alt")]["met_by"], "FLYWIRE_ABS")
        self.assertEqual(sens[("RUBIN17", "abstract_alt")]["verdict"], "late")
        self.assertEqual(sens[("RUBIN17", "abstract_alt")]["delay_years"], "0.03")
        self.assertEqual(sens[("ECK23", "abstract_alt")]["verdict"], sc.EXISTED)
        self.assertEqual({i for (i, r) in sens if r == "abstract_alt"}, {"RUBIN17", "ECK23"})
        self.assertEqual(self.res["tallies"]["abstract_alt"], {"on time": 4, "late": 5, "not reached": 2, sc.EXISTED: 1})
        self.assertEqual((sc.d("2022-11-13") - sc.d(self.v["RUBIN17"]["deadline"])).days, 10)
        full = [sc.Map(m.id, m.when, m.species, m.covers, m.kind, m.teams, "full", m.activity, m.report)
                if m.id == "FLYWIRE_ABS" else m for m in sc.load_maps(alt=True)]
        main = {t.id: t for t in sc.load_targets() if t.reading == "main"}
        made = {f["id"]: sc.made_after(f["date_made"]) for f in self.res["forecasts"].values()}
        existed = {i for i in self.v if sc.existed_before(main[i], full, made[i])}
        self.assertEqual(existed, {"WT23", "WT23b", "JAN23a", "ECK23"})
        # the other abstracts found by the search meet nothing in any reading
        for rows in (self.res["rows"], self.res["sens"]):
            for i in ("FANC_ABS", "ZF_IMG23", "ZF_ABS25"):
                self.assertFalse([r for r in rows if i in r["met_by"]], i)

    def test_committed_results_are_current(self):
        before = {p.name: p.read_bytes() for p in sc.RESULTS.iterdir()}
        subprocess.run([sys.executable, str(HERE / "scorecard.py")], check=True, capture_output=True)
        after = {p.name: p.read_bytes() for p in sc.RESULTS.iterdir()}
        self.assertEqual(before, after)

    def test_published_copies_identical(self):
        if not PUBLISHED.exists():
            self.skipTest("compares with the site copy in the project's working copy; not applicable to a downloaded bundle")
        for rel in ("scorecard.py", "test_scorecard.py", "RULES.md", "ABSTRACT_SEARCH.md", "abstract_search.py", "test_abstract_search.py",
                    "abstract_search/log.csv", "abstract_search/volumes.tsv", "abstract_search/files.csv", "abstract_search/read.csv",
                    "abstract_search/readers/passages_read.csv", "abstract_search/readers/reader-E.md",
                    "abstract_search/readers/reader-part2-06.md", "abstract_search/coding_first.csv",
                    "data/forecasts.csv", "data/targets.csv", "data/maps.csv",
                    "data/build_inputs.py", "results/scorecard.csv", "results/summary.txt"):
            self.assertTrue(filecmp.cmp(HERE / rel, PUBLISHED / rel, shallow=False), rel)
        self.assertTrue(filecmp.cmp(sc.RESULTS / "fig-timeline.svg", PUBLISHED / "fig-timeline.svg", shallow=False))
        self.assertEqual(len(list((PUBLISHED / "data" / "sources").glob("*.txt"))), len(list((sc.DATA / "sources").glob("*.txt"))))


if __name__ == "__main__":
    unittest.main()

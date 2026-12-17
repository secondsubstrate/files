"""Tests for Q-033 (python3 -m unittest test_scorecard). No network."""
from __future__ import annotations

import filecmp
import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

import scorecard as sc

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent.parent / "site" / "public" / "files" / "brain-simulation-forecasts"


def sim(**kw) -> sc.Sim:
    base = dict(id="X", when=date(2020, 1, 1), team="t", species="human", extent="whole_brain", structure="whole_brain",
                detail="point", neurons=86e9, synapses=1e14, rtf=10.0, status="preprint")
    base.update(kw)
    return sc.Sim(**base)


def target(**kw) -> sc.Target:
    base = dict(pred="P", reading="main", species="human", extent="whole_brain", structure="any", detail="point",
                neurons_nominal=86e9, neurons_min=7.74e10, synapses_min=None, rtf_max=None)
    base.update(kw)
    return sc.Target(**base)


class Rules(unittest.TestCase):
    def test_detail_extent_species(self):
        self.assertFalse(sc.satisfies(sim(detail="point"), target(detail="detailed")))
        self.assertTrue(sc.satisfies(sim(detail="detailed"), target(detail="point")))
        self.assertFalse(sc.satisfies(sim(extent="whole_cortex"), target()))
        self.assertFalse(sc.satisfies(sim(species="mouse"), target()))
        self.assertTrue(sc.satisfies(sim(species="generic", extent="network"), target(species="any", extent="any")))

    def test_structure_and_unstated_detail(self):
        column = target(species="rat", extent="microcircuit", structure="neocortex", detail="detailed", neurons_min=9000)
        hippo = sim(species="rat", extent="region", structure="hippocampus", detail="detailed", neurons=3e5)
        self.assertFalse(sc.satisfies(hippo, column))
        self.assertTrue(sc.satisfies(sim(species="rat", extent="region", structure="neocortex", detail="detailed", neurons=3e5), column))
        unstated = sim(species="rat", extent="microcircuit", structure="neocortex", detail="unstated", neurons=1e4)
        self.assertFalse(sc.satisfies(unstated, column))
        self.assertTrue(sc.satisfies(unstated, target(species="rat", extent="microcircuit", structure="neocortex", detail="any", neurons_min=9000)))
        self.assertFalse(sc.satisfies(sim(detail="reduced"), target(detail="detailed")))
        self.assertTrue(sc.satisfies(sim(detail="reduced"), target(detail="point")))

    def test_mammal_team_and_validation(self):
        mammal = target(species="mammal", detail="detailed", neurons_min=0)
        self.assertFalse(sc.satisfies(sim(species="fly", detail="detailed"), mammal))
        self.assertFalse(sc.satisfies(sim(species="generic", detail="detailed"), mammal))
        self.assertTrue(sc.satisfies(sim(species="mouse", detail="detailed"), mammal))
        self.assertTrue(sc.satisfies(sim(species="macaque", detail="detailed"), mammal))
        own = target(team="Jianfeng Feng")
        self.assertFalse(sc.satisfies(sim(team="Another lab at Fudan University"), own))
        self.assertFalse(sc.satisfies(sim(team="Guangnan Feng et al."), own))
        self.assertTrue(sc.satisfies(sim(team="Lu, ..., Jianfeng Feng et al."), own))
        calibrated = target(needs_validation=True)
        self.assertFalse(sc.satisfies(sim(validated=False), calibrated))
        self.assertTrue(sc.satisfies(sim(validated=True), calibrated))

    def test_bbp22_more_than_half_of_synapses(self):
        t = next(x for x in sc.load_targets() if x.pred == "BBP22")
        full = dict(species="mouse", extent="whole_brain", structure="whole_brain", detail="detailed", neurons=1e8)
        self.assertFalse(sc.satisfies(sim(synapses=5e11, **full), t))
        self.assertTrue(sc.satisfies(sim(synapses=5.01e11, **full), t))

    def test_month_precision_forecast_excludes_its_month(self):
        self.assertEqual(sc.made_after("2006-02"), date(2006, 2, 28))
        self.assertEqual(sc.made_after("2012-12"), date(2012, 12, 31))
        self.assertIsNone(sc.first_meeting(target(), [sim(when=date(2006, 2, 2))], sc.made_after("2006-02")))

    def test_minimums_and_unknowns(self):
        self.assertFalse(sc.satisfies(sim(neurons=1e10), target()))
        self.assertFalse(sc.satisfies(sim(synapses=None), target(synapses_min=1e13)))
        self.assertFalse(sc.satisfies(sim(rtf=None), target(rtf_max=10)))
        self.assertFalse(sc.satisfies(sim(rtf=65), target(rtf_max=10)))
        self.assertTrue(sc.satisfies(sim(rtf=10), target(rtf_max=10)))

    def test_verdicts(self):
        dl = date(2020, 1, 1)
        self.assertEqual(sc.verdict(None, dl), ("not reached", None))
        self.assertEqual(sc.verdict(sim(when=dl), dl)[0], "on time")
        v, delay = sc.verdict(sim(when=date(2020, 7, 1)), dl)
        self.assertEqual(v, "late")
        self.assertAlmostEqual(delay, 182 / 365.25)
        self.assertEqual(sc.verdict(sim(when=date(2020, 7, 1)), dl, 365)[0], "on time")

    def test_only_reports_strictly_after_the_forecast_count(self):
        early = sim(when=date(2005, 10, 27))
        self.assertIsNone(sc.first_meeting(target(), [early], date(2009, 11, 18)))
        self.assertIsNone(sc.first_meeting(target(), [early], date(2005, 10, 27)))   # same day does not count
        self.assertEqual(sc.first_meeting(target(), [early], date(2005, 1, 1)), early)

    def test_month_precision_dates(self):
        self.assertEqual(sc.d("2006-02"), date(2006, 2, 1))

    def test_reports_after_status_date_ignored(self):
        self.assertIsNone(sc.first_meeting(target(), [sim(when=date(2027, 1, 1))], date(2000, 1, 1)))


class Data(unittest.TestCase):
    def setUp(self):
        self.preds = sc.read("predictions.csv")
        self.sims = sc.read("simulations.csv")
        self.targets = sc.read("targets.csv")

    def test_inputs_regenerate_from_build_inputs(self):
        spec = importlib.util.spec_from_file_location("build_inputs", HERE / "data" / "build_inputs.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as tmp:
            mod.HERE = Path(tmp)
            mod.main()
            for name in ("predictions.csv", "targets.csv", "simulations.csv", "reference.csv"):
                self.assertTrue(filecmp.cmp(Path(tmp) / name, HERE / "data" / name, shallow=False), name)

    def test_predictions_complete(self):
        ids = [p["id"] for p in self.preds]
        self.assertEqual(len(ids), len(set(ids)))
        for p in self.preds:
            self.assertTrue(p["source"].startswith("http"), p["id"])
            self.assertGreater(len(p["quote"]), 20, p["id"])
            self.assertTrue(p["locator"], p["id"])
            if p["scored"] == "yes" or p["deadline"]:
                date.fromisoformat(p["deadline"])
            self.assertIn(p["kind"], {"forecast", "paraphrase", "variant", "unverifiable"})
            self.assertEqual(p["scored"] == "yes", p["kind"] == "forecast", p["id"])
        self.assertGreaterEqual(sum(p["scored"] == "yes" for p in self.preds), 5)   # kill criterion (b)

    def test_targets_refer_to_scored_forecasts(self):
        scored = {p["id"] for p in self.preds if p["scored"] == "yes"}
        mains = [t["id"] for t in self.targets if t["reading"] == "main"]
        self.assertEqual(sorted(mains), sorted(scored))
        for t in self.targets:
            self.assertIn(t["id"], scored)
            self.assertIn(t["reading"], {"main", "loose"})
            if float(t["neurons_nominal"]):
                self.assertAlmostEqual(float(t["neurons_min"]), 0.9 * float(t["neurons_nominal"]), delta=1)

    def test_simulations_sourced_and_valid(self):
        for s in self.sims:
            self.assertTrue(s["source"].startswith("http"), s["id"])
            self.assertIn(s["detail"], sc.DETAIL_RANK)
            self.assertIn(s["status"], sc.ADMISSIBLE)
            self.assertIn(s["extent"], sc.EXTENT_RANK)
            self.assertLessEqual(date.fromisoformat(s["date"]), sc.AS_OF)

    def test_ted_wording(self):
        m09 = next(p for p in self.preds if p["id"] == "M09")
        self.assertIn("not impossible to build a brain. We can do it within 10 years", m09["quote"])


class Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = sc.score()

    def test_tally(self):
        self.assertEqual(self.res["tally"], {"on time": 1, "late": 1, "not reached": 10})
        self.assertEqual(self.res["tally_grace"], {"on time": 2, "late": 0, "not reached": 10})
        self.assertEqual(self.res["tally_loose"], {"on time": 4, "late": 5, "not reached": 3})

    def test_key_verdicts(self):
        v = {(r["id"], r["reading"]): r for r in self.res["rows"] + self.res["sens"]}
        self.assertEqual(v[("BB05", "main")]["first_met_by"], "S02")
        self.assertEqual(v[("BB05", "loose")]["first_met_by"], "S01a")
        self.assertEqual(v[("M06a", "main")]["verdict"], "on time")
        self.assertEqual(v[("FENG21", "main")]["verdict"], "not reached")
        self.assertEqual(v[("FENG21", "loose")]["verdict"], "late")
        self.assertEqual(v[("M09", "loose")]["first_met_on"], "2022-05-06")
        self.assertEqual(v[("DIE13", "main")]["verdict"], "not reached")
        self.assertEqual(v[("DIE13", "loose")]["verdict"], "on time")
        self.assertEqual(v[("MOD09", "main")]["verdict"], "not reached")
        self.assertEqual(v[("HBPm", "main")]["verdict"], "not reached")      # point neurons do not meet the main reading
        self.assertEqual(v[("HBPm", "loose")]["first_met_by"], "S11b")       # Q-072: the MouseDTB manuscript
        self.assertEqual(v[("HBPm", "loose")]["verdict"], "late")

    def test_committed_results_are_current(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = sc.RESULTS
            try:
                sc.RESULTS = Path(tmp)
                with redirect_stdout(io.StringIO()):
                    sc.main()
                for f in Path(tmp).iterdir():
                    self.assertTrue(filecmp.cmp(f, HERE / "results" / f.name, shallow=False), f.name)
            finally:
                sc.RESULTS = old

    def test_figure_plots_nominal_targets(self):
        import math, re
        svg = (HERE / "results" / "fig-scale.svg").read_text(encoding="utf-8")
        m = re.search(r'<rect x="[0-9.]+" y="([0-9.]+)" width="12" height="12"[^>]*><title>MOD09:', svg)
        self.assertIsNotNone(m)
        expected = 40 + 336 - (math.log10(2e10) - 3) / 9 * 336 - 6     # nominal 2e10, not the 90% minimum
        self.assertAlmostEqual(float(m.group(1)), expected, delta=0.06)
        for t in self.res["targets"]:
            if t.reading == "main" and t.neurons_nominal:
                self.assertIn(f">{t.pred}", svg.replace(", ", ">"))

    def test_published_copies_identical(self):
        if not PUBLIC.exists():
            self.skipTest("compares with the site copy in the project's working copy; not applicable to a downloaded bundle")
        pairs = [(HERE / "scorecard.py", PUBLIC / "scorecard.py"), (HERE / "test_scorecard.py", PUBLIC / "test_scorecard.py")]
        pairs += [(f, PUBLIC / "data" / f.name) for f in (HERE / "data").iterdir() if f.suffix in (".csv", ".md", ".py")]
        pairs += [(f, PUBLIC / "results" / f.name) for f in (HERE / "results").iterdir() if f.suffix in (".csv", ".txt")]
        pairs += [(f, PUBLIC / f.name) for f in (HERE / "results").glob("*.svg")]
        for a, b in pairs:
            self.assertTrue(b.exists() and filecmp.cmp(a, b, shallow=False), b.name)


if __name__ == "__main__":
    unittest.main()

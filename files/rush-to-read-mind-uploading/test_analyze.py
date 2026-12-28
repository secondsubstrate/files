#!/usr/bin/env python3
"""Tests of analyze.py on synthetic series: python3 test_analyze.py"""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze as A  # noqa: E402

D = dt.date.fromisoformat


def flat(start="2015-07-01", end="2026-12-18", total=1_000_000, a1=100):
    s, d = {}, D(start)
    while d <= D(end):
        s[d] = {"total": total, "a1": a1, "a1_target": a1, "a2": a1, "a3": a1}
        d += A.ONE
    return s


def ev(i, lst, date):
    return {"id": i, "list": lst, "date": D(date), "event": i}


class T(unittest.TestCase):
    def test_flat_ratio_is_one(self):
        s = flat()
        self.assertAlmostEqual(A.ratio(s, D("2019-06-01")), 1.0)
        self.assertIsNone(A.ratio(s, D("2015-07-10")))   # fewer than 28 days before
        self.assertIsNone(A.ratio(s, D("2026-12-15")))   # fewer than 7 days after

    def test_known_spike(self):
        s = flat()
        d0 = D("2019-06-01")
        for k in range(7):
            s[d0 + k * A.ONE]["a1"] = 200
        self.assertAlmostEqual(A.ratio(s, d0), 2.0)
        # normalisation: a rise of all of Wikipedia on the same days is not a rise of the share
        for k in range(7):
            s[d0 + k * A.ONE]["total"] = 2_000_000
        self.assertAlmostEqual(A.ratio(s, d0), 1.0)
        self.assertAlmostEqual(A.ratio(s, d0, normalized=False), 2.0)

    def test_breaks(self):
        self.assertTrue(A.break_flag(D("2020-05-01")))    # 2020-04-29 in the 28 days before
        self.assertTrue(A.break_flag(D("2021-07-29")))    # period 2021-06-04..2022-01-27
        self.assertFalse(A.break_flag(D("2019-06-01")))
        self.assertFalse(A.break_flag(D("2026-06-08")))   # window ends on 06-14; 06-20 is outside
        self.assertTrue(A.break_flag(D("2026-07-10")))    # 06-20 in the 28 days before

    def test_overlap_and_pairs(self):
        es = [ev("S1", "science", "2025-04-09"), ev("F1", "fiction", "2025-04-10"),
              ev("F2", "fiction", "2025-05-01"), ev("S2", "science", "2019-01-01")]
        self.assertEqual(A.cross_pairs(es), {"S1", "F1"})
        self.assertEqual(sorted(A.overlap_ids(es[2], es)), ["F1", "S1"])
        self.assertEqual(A.overlap_ids(es[3], es), [])

    def test_known_in_advance(self):
        self.assertTrue(A.known_in_advance(D("2017-12-29")))   # the 7-day window reaches January 2018
        self.assertFalse(A.known_in_advance(D("2017-12-20")))
        self.assertTrue(A.known_in_advance(D("2020-05-01")))

    def test_random_dates_avoid_events(self):
        s = flat()
        avoid = [D("2019-06-01"), D("2022-01-01")]
        rnd, n = A.random_dates(s, avoid, n=200)
        self.assertEqual(len(rnd), 200)
        self.assertTrue(all(abs((d - a).days) >= A.GAP for d in rnd for a in avoid))
        # a date exactly GAP days away is allowed, GAP-1 is not
        rnd_all, n_all = A.random_dates(s, [D("2019-06-01")], n=10)
        elig = [d for d in sorted(s) if A.ratio(s, d) is not None]
        self.assertEqual(n_all, len(elig) - (2 * A.GAP - 1))
        self.assertEqual(rnd, A.random_dates(s, avoid, n=200)[0])   # reproducible

    def test_run_detects_planted_spikes(self):
        s = flat()
        fic = ["2016-10-21", "2018-02-02", "2020-02-27", "2022-03-11"]
        sci = ["2016-02-09", "2019-06-01", "2021-03-01", "2023-03-10"]
        for d in fic:
            for k in range(7):
                s[D(d) + k * A.ONE]["a1"] = 300
        es = [ev(f"F{i}", "fiction", d) for i, d in enumerate(fic)] + \
             [ev(f"S{i}", "science", d) for i, d in enumerate(sci)]
        rows, res = A.run(s, es)
        m = res["main"][0]
        self.assertEqual((m["k_fiction"], m["n_fiction"], m["k_science"], m["n_science"]), (4, 4, 0, 4))
        self.assertEqual(m["reading"], "fiction more often")
        self.assertEqual(res["random"]["p0"][1.5], 0.0)
        self.assertAlmostEqual(m["fisher_p"], 2 / 70)

    def test_fisher(self):
        self.assertAlmostEqual(A.fisher_two_sided(3, 1, 1, 3), 34 / 70)

    def rows(self, ks, ns, kf, nf):
        r = [{"list": "science", "R": 2.0 if i < ks else 1.0} for i in range(ns)]
        return r + [{"list": "fiction", "R": 2.0 if i < kf else 1.0} for i in range(nf)]

    def test_30pp_boundary_exact(self):
        c = A.compare(self.rows(4, 10, 7, 10), {1.5: 0.0}, 1.5)   # 70% vs 40%: exactly 30 points
        self.assertEqual(c["reading"], "fiction more often")
        c = A.compare(self.rows(4, 10, 6, 10), {1.5: 0.0}, 1.5)
        self.assertEqual(c["reading"], "not distinguished")

    def test_undefined_R_dropped(self):
        r = self.rows(0, 3, 1, 3) + [{"list": "science", "R": None}]
        c = A.compare(r, {1.5: 0.0}, 1.5)
        self.assertEqual((c["n_science"], c["n_undefined"]), (3, 1))

    def test_zero_total_gives_none(self):
        s = flat()
        s[D("2019-06-03")]["total"] = 0
        self.assertIsNone(A.ratio(s, D("2019-06-01")))

    def test_zero_difference_is_not_stable(self):
        s = flat()
        fic = ["2016-10-21", "2018-02-02", "2020-02-27", "2022-03-11"]
        sci = ["2016-02-09", "2019-06-01", "2021-03-01", "2023-03-10"]
        for d in sci:                       # science R = 1.6: spikes at 1.25 and 1.5, none at 2
            for k in range(7):
                s[D(d) + k * A.ONE]["a1"] = 160
        es = [ev(f"F{i}", "fiction", d) for i, d in enumerate(fic)] + \
             [ev(f"S{i}", "science", d) for i, d in enumerate(sci)]
        rows, res = A.run(s, es)
        self.assertEqual(res["main"][0]["reading"], "science more often")
        self.assertEqual(res["main"][2]["diff_pp"], 0)       # threshold 2: 0 of 4 in both lists
        self.assertEqual(res["verdict"], "unstable")


if __name__ == "__main__":
    unittest.main()

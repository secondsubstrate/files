"""Tests of Q-088 (PROTOCOL.md section 7). Run: python3 -m unittest test_q088"""

import csv

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis as A  # noqa: E402

m = A.metrics


class approx:
    def __init__(self, v):
        self.v = v

    def __eq__(self, o):
        return abs(o - self.v) < 1e-12


def test_known_answers():
    y = [1, 0, 1, 0]
    assert m.average_precision([4, 3, 2, 1], y) == approx((1 / 1 + 2 / 3) / 2)
    assert m.auroc([4, 3, 2, 1], y) == approx(0.75)
    assert m.auroc([1, 1, 1, 1], y) == approx(0.5)
    assert m.average_precision([1, 1, 1, 1], y) == approx(0.5)


def test_table_joins():
    rows, draws, n = A.load_table()
    assert n == 106 and len(rows) == 106
    assert sum(r["label"] for r in rows) == 14
    assert len(draws) == 22 and {d[0] for d in draws} == set(A.ARMS)


def test_draw_files_match_by_type():
    _, draws, _ = A.load_table()
    assert A.check_draw_files(draws) == []


def test_reproduces_q083b():
    rows, _, _ = A.load_table()
    y = np.array([r["label"] for r in rows])
    model = np.array([r["published"] for r in rows])
    o5 = np.array([r["O_frac_5"] for r in rows])
    with open(A.Q083B / "results" / "bootstrap.csv", newline="") as f:
        want = next(r for r in csv.DictReader(f) if r["set"] == "106 types (primary)"
                    and r["predictor"] == "O_frac_5" and r["comparison"] == "model_minus")
    b = A.boot(model, o5, y)
    assert f"{b['dAP']:+.4f}" == want["dAP"]
    assert f"{b['dAP_ci'][0]:+.4f}" == want["dAP_lo"] and f"{b['dAP_ci'][1]:+.4f}" == want["dAP_hi"]
    assert f"{b['dAUROC']:+.4f}" == want["dAUROC"]
    assert f"{b['dAUROC_ci'][0]:+.4f}" == want["dAUROC_lo"] and f"{b['dAUROC_ci'][1]:+.4f}" == want["dAUROC_hi"]
    with open(A.Q083B / "results" / "bootstrap.csv", newline="") as f:
        ch = next(r for r in csv.DictReader(f) if r["set"] == "106 types (primary)"
                  and r["predictor"] == "O_frac_5" and r["comparison"] == "minus_chance")
    c = A.boot(o5, np.zeros(len(rows)), y)
    assert f"{c['dAUROC_ci'][0]:+.4f}" == ch["dAUROC_lo"] and f"{c['dAP_ci'][0]:+.4f}" == ch["dAP_lo"]
    with open(A.Q083B / "results" / "metrics.csv", newline="") as f:
        pts = {r["predictor"]: r for r in csv.DictReader(f) if r["set"] == "106 types (primary)"}
    for name, col in (("model", model), ("O_frac_5", o5), ("O_gauss_5", np.array([r["O_gauss_5"] for r in rows])),
                      ("P2", np.array([r["P2"] for r in rows]))):
        assert f"{m.average_precision(col, y):.4f}" == pts[name]["AP"]
        assert f"{m.auroc(col, y):.4f}" == pts[name]["AUROC"]


def test_verdict_rule():
    ch_yes = {"dAUROC_ci": (0.01, 0.3)}
    ch_no = {"dAUROC_ci": (-0.01, 0.3)}
    assert A.verdict({"dAP_ci": (-0.2, 0.05), "dAUROC_ci": (-0.1, 0.09)}, ch_yes)[0] == 1
    assert A.verdict({"dAP_ci": (0.1, 0.5), "dAUROC_ci": (0.01, 0.2)}, ch_yes)[0] == 2
    assert A.verdict({"dAP_ci": (0.1, 0.5), "dAUROC_ci": (-0.05, 0.2)}, ch_yes)[0] == 3
    assert A.verdict({"dAP_ci": (0.1, 0.5), "dAUROC_ci": (-0.05, 0.2)}, ch_no)[0] == 4


def test_words():
    arm = lambda a, n, k, j, i: {"comparison": "O_frac_5", "arm": a, "n_draws": n, "dAP_lo_above_0": k,
                                 "dAUROC_hi_below_0": j, "dAUROC_lo_above_0": i}
    rows = [arm(a, 3, 3, 0, 0) for a in A.ARMS]
    rows[0] = arm("A", 8, 6, 1, 0)
    rows += [dict(r, comparison=c) for c in A.SECONDARY for r in rows]
    lines = A.words(rows)
    assert lines[0] == ("O_frac_5, arm A: the model's advantage over overlap by AP holds in 6 of 8 draws; "
                        "in 1 draw overlap ranks better by AUROC.")
    assert lines[1].startswith("O_frac_5, arm B [draws, numbers only]: ΔAP interval above 0 in 3 of 3")
    assert "survives" not in lines[1] and "survives" not in lines[2]
    assert "survives noise of this size" in lines[3]


class T(unittest.TestCase):
    def test_known_answers(self):
        test_known_answers()

    def test_table_joins(self):
        test_table_joins()

    def test_draw_files_match_by_type(self):
        test_draw_files_match_by_type()

    def test_reproduces_q083b(self):
        test_reproduces_q083b()

    def test_verdict_rule(self):
        test_verdict_rule()

    def test_words(self):
        test_words()


if __name__ == "__main__":
    unittest.main()

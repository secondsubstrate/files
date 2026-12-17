"""Tests of Q-089: neuron lists, the seeds of the weight draws, Shilo's rule on hand cases, the gate, the wording rule.

python -m unittest test_q089
The test that regenerates a Q-080 weight file and compares its SHA-256 needs the model inputs ($Q080_RUN/external) and
runs only with Q089_SLOW=1 (about a minute); otherwise it is skipped with the reason.
"""

import json
import os
import tempfile
import unittest
from pathlib import Path

import numpy as np

import analyze

HERE = Path(__file__).resolve().parent
LOST = "lost: ratio > 0.5"


def counts(sugar, bitter, ir94e):
    one = lambda hz: (np.full(30, hz), np.full(30, hz))  # noqa: E731
    return {"P1": one(sugar), "P2": one(bitter), "P3": one(ir94e)}


def row(run, p2, lo=0.2, hi=0.4):
    return {"run": run, "P2_verdict": p2, "P3_verdict": "kept", "P2_boot_lo": lo, "P2_boot_hi": hi,
            "P3_boot_lo": lo, "P3_boot_hi": hi}


NN = [row("R0", "kept"), row("C1", "kept"), row("C2", "kept"), row("C3", "kept")]


class TestInputs(unittest.TestCase):
    def test_neuron_lists(self):
        d = json.loads((HERE / "data" / "neurons.json").read_text())
        g = d["groups"]
        self.assertEqual([len(g[k]) for k in ("neu_sugar", "neu_bitter", "neu_ir94e")], [21, 21, 18])
        self.assertEqual(d["id_mn9"], 720575940660219265)
        allids = g["neu_sugar"] + g["neu_bitter"] + g["neu_ir94e"]
        self.assertEqual(len(set(allids)), len(allids))

    def test_seeds_are_q080s(self):
        import run_runs
        self.assertEqual(run_runs.noise.seed("A", 1), 20261208101)
        self.assertEqual(run_runs.noise.seed("B", 3), 20261208203)
        self.assertEqual(run_runs.noise.seed("F", 4), 20261208404)
        self.assertEqual(run_runs.noise.seed("H", 2), 20261208502)
        for run in ("A1", "B3", "F4", "H2"):
            self.assertEqual(run_runs.q080_record(run)["seed"], run_runs.noise.seed(run[0], int(run[1:])))

    def test_same_factors(self):
        import run_runs
        ref = {"factor_mean": 1.0, "factor_sd_log": 0.7, "factor_min": 0.01, "factor_max": 30.0}
        self.assertTrue(run_runs.same_factors(dict(ref), ref))
        self.assertFalse(run_runs.same_factors(dict(ref, factor_max=30.0001), ref))

    @unittest.skipUnless(os.environ.get("Q089_SLOW") == "1", "slow: set Q089_SLOW=1 (needs the model inputs)")
    def test_regenerated_weights_match_q080(self):
        import run_runs
        if not (run_runs.EXTERNAL / run_runs.CON).exists():
            self.skipTest("model inputs not present")
        with tempfile.TemporaryDirectory() as d:
            run_runs.RUN = Path(d)
            _, rec, usable = run_runs.connectivity("A1")
        self.assertTrue(rec["sha256_matches_q080"] and usable)


class TestRule(unittest.TestCase):
    def test_hand_cases(self):
        v = analyze.verdict
        self.assertEqual(v(67, 20, 67), "kept")                      # ratio 0.30
        self.assertEqual(v(67, 33.5, 67), "kept")                    # ratio exactly 0.5
        self.assertEqual(v(67, 34, 67), LOST)
        self.assertEqual(v(33.5, 5, 67), "kept")                     # sugar exactly half of the reference
        self.assertEqual(v(30, 5, 67), "lost: sugar response below half")
        self.assertEqual(v(30, 20, 67), "lost: sugar response below half and ratio > 0.5")
        self.assertEqual(v(0, 0, 67), "lost: sugar response below half and ratio > 0.5")
        self.assertEqual(v(140, 60, 67), "kept")                     # a stronger sugar response is not a loss

    def test_vectorised_matches(self):
        rng = np.random.default_rng(1)
        s, x = rng.uniform(0, 140, 500), rng.uniform(0, 80, 500)
        vec = analyze.kept_vec(s, x, 67.0)
        self.assertTrue(all(vec[i] == (analyze.verdict(s[i], x[i], 67.0) == "kept") for i in range(500)))

    def test_gate(self):
        self.assertTrue(analyze.gate(counts(67, 5, 20)))
        self.assertFalse(analyze.gate(counts(50, 5, 20)))            # sugar below 53.6 Hz
        self.assertFalse(analyze.gate(counts(67, 5, 34)))            # Ir94e ratio above 0.5

    def test_wording_rule(self):
        w = analyze.word
        a = [row(f"A{k}", LOST if k <= 5 else "kept") for k in range(1, 9)]
        self.assertEqual(w("P2", "A", NN + a)[0], 2)                 # lost in 5 of 8, all no-noise kept
        a4 = [row(f"A{k}", LOST if k <= 4 else "kept") for k in range(1, 9)]
        self.assertEqual(w("P2", "A", NN + a4)[0], 4)                # 4 of 8 is not a majority
        allk = [row(f"A{k}", "kept") for k in range(1, 9)]
        self.assertEqual(w("P2", "A", NN + allk)[0], 3)
        self.assertEqual(w("P2", "A", NN[:3] + [row("C3", LOST)] + a)[0], 1)          # a no-noise run lost
        self.assertEqual(w("P2", "A", [row("R0", "kept", hi=0.55)] + NN[1:] + a)[0], 1)  # R0 interval covers 0.5
        b = [row(f"B{k}", LOST if k <= 2 else "kept") for k in range(1, 4)]
        self.assertEqual(w("P2", "B", NN + b)[0], 2)                 # 2 of 3 is a majority
        f = [row(f"F{k}", LOST if k <= 2 else "kept") for k in range(1, 5)]
        self.assertEqual(w("P2", "F", NN + f)[0], 4)                 # 2 of 4 is not
        # Q-092 (PROTOCOL.md, change 3): arm A with 16 runs
        a16 = lambda lost: [row(f"A{k}", LOST if k <= lost else "kept") for k in range(1, 17)]  # noqa: E731
        self.assertEqual(w("P2", "A", NN + a16(9))[0], 2)            # lost in 9 of 16
        self.assertEqual(w("P2", "A", NN + a16(8))[0], 4)            # 8 of 16: neither majority
        self.assertEqual(w("P2", "A", NN + a16(7))[0], "3a")         # kept in 9 of 16
        self.assertEqual(w("P2", "A", NN + a16(0))[0], 3)

    def test_resample_reproducible(self):
        c = {"P1": (np.arange(30) % 7 + 60, np.zeros(30)), "P2": (np.arange(30) % 5, np.zeros(30)),
             "P3": (np.arange(30) % 11 + 15, np.zeros(30))}
        r1 = analyze.resample(c, 63.0, np.random.default_rng(5))
        r2 = analyze.resample(c, 63.0, np.random.default_rng(5))
        self.assertEqual(r1, r2)
        self.assertEqual(r1["P2"][2], 0.0)
        self.assertLess(r1["P2"][0], r1["P2"][1])
        self.assertLess(r1["P2"][1], 0.5)


if __name__ == "__main__":
    unittest.main()

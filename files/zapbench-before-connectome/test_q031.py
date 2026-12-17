"""Tests for Q-031.

Three kinds: unit tests on synthetic arrays (no downloads needed); consistency tests on the published
result tables (always run); tests that need files we do not publish — the downloaded data in data/ and
the saved source texts in sources/ — which are skipped, with the reason, when those are absent.
"""
import csv
import json
import os
import pathlib
import re
import unittest

import numpy as np

import analysis as an
import baselines as bl
import fetch_data as fd
import zapbench_splits as zs

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
HAVE_DATA = os.path.exists(os.path.join(HERE, "data", "traces.npy"))
HAVE_SOURCES = os.path.exists(os.path.join(HERE, "sources", "S01.txt"))


def read_csv(name):
    with open(os.path.join(RESULTS, name), newline="") as f:
        return list(csv.DictReader(f))


class TestSplits(unittest.TestCase):
    def test_bounds_of_first_condition(self):
        self.assertEqual(zs.get_condition_bounds(0), (1, 648))
        self.assertEqual(zs.adjust_condition_bounds_for_split("test", 1, 648, 4), (515, 648))

    def test_targets_do_not_depend_on_context(self):
        for cond in range(9):
            s4, n4 = bl.test_windows(cond, 4)
            s256, n256 = bl.test_windows(cond, 256)
            self.assertEqual(n4, n256)
            self.assertEqual(s4 + 4, s256 + 256)

    def test_test_part_is_inside_the_condition_and_after_train_and_val(self):
        for cond in zs.constants.CONDITIONS_TRAIN:
            lo, hi = zs.get_condition_bounds(cond)
            _, val_hi = zs.adjust_condition_bounds_for_split("val", lo, hi, 4)
            start, n = bl.test_windows(cond, 4)
            self.assertEqual(start + 4, val_hi)            # first target step is the first test step
            self.assertEqual(start + 4 + n - 1 + 32, hi)   # last target step is the condition's last step

    def test_copy_matches_installed_package(self):
        try:
            from zapbench import constants, data_utils
        except Exception:  # noqa: BLE001
            self.skipTest("zapbench package not installed; the verbatim copy is used")
        for name in ("CONDITION_OFFSETS", "CONDITION_PADDING", "CONDITIONS_TRAIN", "CONDITIONS_HOLDOUT",
                     "CONDITION_NAMES", "VAL_FRACTION", "TEST_FRACTION", "MAX_CONTEXT_LENGTH",
                     "PREDICTION_WINDOW_LENGTH"):
            self.assertEqual(getattr(constants, name), getattr(zs.constants, name))
        for cond in range(9):
            lo, hi = data_utils.get_condition_bounds(cond)
            self.assertEqual((lo, hi), zs.get_condition_bounds(cond))
            for split in ("train", "val", "test", "test_holdout"):
                for c in (4, 256):
                    try:
                        want = data_utils.adjust_condition_bounds_for_split(split, lo, hi, c)
                    except AssertionError:
                        continue
                    self.assertEqual(want, zs.adjust_condition_bounds_for_split(split, lo, hi, c))


class TestBaselinesOnSyntheticData(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.traces = rng.normal(size=(400, 7)).astype(np.float32)

    def brute_force(self, start, n, context, w):
        out = np.zeros(32)
        for k in range(n):
            t = start + k
            pred = self.traces[t + context - w:t + context].astype(np.float64).mean(axis=0)
            for h in range(32):
                out[h] += np.abs(self.traces[t + context + h] - pred).mean()
        return out / n

    def test_mean_baseline_matches_brute_force(self):
        for context, w in ((4, 4), (4, 1), (256, 128)):
            got = bl.mean_baseline_mae(self.traces, 20, 30, context, w)
            np.testing.assert_allclose(got, self.brute_force(20, 30, context, w), rtol=1e-10)

    def test_constant_series_has_zero_error(self):
        const = np.ones((400, 5), dtype=np.float32) * 0.3
        np.testing.assert_allclose(bl.mean_baseline_mae(const, 10, 20, 4, 4), 0, atol=1e-12)

    def test_lookup_baseline_matches_brute_force(self):
        rng = np.random.default_rng(1)
        lookup = rng.normal(size=self.traces.shape).astype(np.float32)
        got = bl.lookup_baseline_mae(self.traces, lookup, 20, 30, 4)
        want = np.zeros(32)
        for k in range(30):
            for h in range(32):
                want[h] += np.abs(self.traces[20 + k + 4 + h] - lookup[20 + k + 4 + h]).mean()
        np.testing.assert_allclose(got, want / 30, rtol=1e-6)

    def test_perfect_lookup_has_zero_error(self):
        np.testing.assert_allclose(bl.lookup_baseline_mae(self.traces, self.traces, 5, 10, 4), 0, atol=1e-12)


class TestChunkReader(unittest.TestCase):
    def test_chunks_are_placed_and_edges_cropped(self):
        full = np.arange(5 * 7, dtype="<f4").reshape(5, 7)
        out = np.full((5, 7), -1, dtype="<f4")
        chunk = (4, 4)
        for i, j in fd.chunk_grid((5, 7), chunk):
            block = np.zeros(chunk, dtype="<f4")
            part = full[i * 4:(i + 1) * 4, j * 4:(j + 1) * 4]
            block[:part.shape[0], :part.shape[1]] = part
            fd.place_chunk(out, i, j, block.tobytes(), chunk)
        np.testing.assert_array_equal(out, full)

    def test_missing_chunk_is_fill_value(self):
        out = np.full((5, 7), -1, dtype="<f4")
        fd.place_chunk(out, 1, 1, None, (4, 4))
        self.assertTrue((out[4:, 4:] == 0).all() and (out[:4, :4] == -1).all())

    def test_unexpected_layout_is_refused(self):
        meta = {"zarr_format": 3, "node_type": "array", "shape": [7879, 71721], "data_type": "float32",
                "chunk_grid": {"configuration": {"chunk_shape": [512, 512]}},
                "chunk_key_encoding": {"name": "default"},
                "codecs": [{"name": "bytes", "configuration": {"endian": "little"}}, {"name": "gzip"}],
                "fill_value": 0.0}
        with self.assertRaises(AssertionError):
            fd.check_meta(meta)


class TestAggregation(unittest.TestCase):
    def setUp(self):
        self.windows = {"a": 10, "b": 30, "taxis": 60}
        self.series = {("m", 4, "a"): [1.0] * 32, ("m", 4, "b"): [3.0] * 32, ("m", 4, "taxis"): [5.0] * 32}
        self.series[("m", 4, "a")][0] = 0.0

    def test_unweighted_and_pooled(self):
        agg = lambda conv, h: an.aggregate(self.series, self.windows, "m", 4, conv, h)  # noqa: E731
        self.assertAlmostEqual(agg("K1", 2), 2.0)                       # (1 + 3) / 2
        self.assertAlmostEqual(agg("K1", 1), 1.5)                       # (0 + 3) / 2
        self.assertAlmostEqual(agg("K2", 2), (0.5 + 3) / 2)
        self.assertAlmostEqual(agg("K3", 32), ((31 / 32) * 10 + 3 * 30) / 40)
        self.assertAlmostEqual(agg("K1p", 2), (1 * 10 + 3 * 30) / 40)
        self.assertAlmostEqual(agg("K4", 32), ((31 / 32) * 10 + 3 * 30 + 5 * 60) / 100)

    def test_pct_below(self):
        self.assertAlmostEqual(an.pct_below(0.9, 1.0), 10.0)
        self.assertLess(an.pct_below(1.1, 1.0), 0)


class TestPublishedTables(unittest.TestCase):
    """The committed result files agree with each other and with the numbers the page quotes."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(RESULTS, "summary.json")) as f:
            cls.summary = json.load(f)
        with open(os.path.join(RESULTS, "baseline_summary.json")) as f:
            cls.base = json.load(f)

    def test_baselines_reproduced_within_tolerance(self):
        self.assertEqual(self.base["tolerance"], 1e-4)
        for name, b in self.base["baselines"].items():
            self.assertTrue(b["reproduced"], name)
            self.assertLessEqual(b["max_abs_diff_test"], 1e-6, name)
            self.assertEqual(b["n_compared_test"], 8 * 32)

    def test_baseline_check_rows(self):
        rows = read_csv("baseline_check.csv")
        self.assertEqual(len(rows), 2 * 2 * 9 * 32)
        self.assertLessEqual(max(abs(float(r["diff"])) for r in rows), 1e-6)

    def test_grand_average_is_mean_of_eight_conditions(self):
        rows = read_csv("baselines.csv")
        per = [float(r["mae"]) for r in rows if r["baseline"] == "mean" and r["context"] == "4"
               and r["steps_ahead"] == "32" and r["held_out"] == "0" and not r["condition"].startswith("grand")]
        grand = [float(r["mae"]) for r in rows if r["baseline"] == "mean" and r["context"] == "4"
                 and r["steps_ahead"] == "32" and r["condition"].startswith("grand")]
        self.assertEqual(len(per), 8)
        self.assertAlmostEqual(sum(per) / 8, grand[0], places=7)
        self.assertAlmostEqual(grand[0], self.summary["main"]["C4_h32"]["mean_baseline"], places=6)

    def test_short_context_baselines_equal_long_context_where_defined_so(self):
        rows = read_csv("baselines.csv")
        get = lambda b, c, h: [float(r["mae"]) for r in rows if r["baseline"] == b and r["context"] == c  # noqa: E731
                               and r["steps_ahead"] == h and r["condition"] == "gain"][0]
        self.assertEqual(get("stimulus", "4", "7"), get("stimulus", "256", "7"))
        self.assertEqual(get("mean", "4", "10"), get("mean", "256", "10"))       # W = 4 for steps 1-10
        self.assertNotEqual(get("mean", "4", "11"), get("mean", "256", "11"))    # W = 128 from step 11
        self.assertEqual(get("mean_w128", "256", "11"), get("mean", "256", "11"))

    def test_main_numbers(self):
        m = self.summary["main"]
        for key, cell in m.items():
            better = min(cell["mean_baseline"], cell["stimulus_baseline"])
            self.assertAlmostEqual(cell["pct_below_better_naive"], 100 * (1 - cell["best_mae"] / better), places=9)
            self.assertGreater(cell["pct_below_better_naive"], 0, key)
        self.assertEqual(round(m["C4_h1"]["pct_below_better_naive"], 1), 10.4)
        self.assertEqual(round(m["C4_h32"]["pct_below_better_naive"], 1), 3.3)
        self.assertEqual(round(m["C256_h1"]["pct_below_better_naive"], 1), 8.4)
        self.assertEqual(round(m["C256_h32"]["pct_below_better_naive"], 1), 14.5)
        self.assertEqual(m["C4_h32"]["better_naive"], "stimulus")
        self.assertEqual(m["C4_h1"]["better_naive"], "mean")

    def test_main_table_matches_summary(self):
        rows = read_csv("main_table.csv")
        self.assertEqual(len(rows), 12)
        r = next(r for r in rows if r["context"] == "4" and r["steps_ahead"] == "32")
        self.assertAlmostEqual(float(r["best_mae"]), self.summary["main"]["C4_h32"]["best_mae"], places=6)
        self.assertTrue(all(r["third_party_comparable_results"] == "0" for r in rows))

    def test_recount(self):
        r = self.summary["recount_53_of_120"]
        self.assertEqual((r["C4"]["beat_stimulus"], r["C4"]["runs"]), (53, 120))
        self.assertEqual((r["C256"]["beat_stimulus"], r["C256"]["runs"]), (117, 120))
        self.assertEqual(sum(int(v.split("/")[0]) for v in r["C4"]["by_condition"].values()), 53)

    def test_census_counts(self):
        rows = read_csv("census.csv")
        self.assertEqual([r["id"] for r in rows], [f"R{i}" for i in range(8)])
        third = [r for r in rows if r["comparable"] != "reference"]
        c = self.summary["census"]
        self.assertEqual(c["third_party_works"], len(third))
        self.assertEqual(len(third), 7)
        self.assertEqual(c["third_party_no_shared_author"], sum(r["authors_overlap"] == "no" for r in third))
        self.assertEqual(sum(r["comparable"].startswith("comparable") for r in third), 0)
        for r in third:
            self.assertIn(r["comparable"], ("no", "protocol followed, no number"))
            self.assertTrue(r["why_not"] and r["number_verbatim"] and r["where"] and r["verified"])
            self.assertIn(r["why_not"].split(":")[0], ("split", "metric", "context", "averaging", "number"))

    def test_conventions_table(self):
        rows = read_csv("conventions.csv")
        self.assertEqual(len(rows), 7)
        for r in rows:
            better = min(float(r["mean_baseline"]), float(r["stimulus_baseline"]))
            self.assertAlmostEqual(float(r["reported_pct_below_better_naive"]),
                                   100 * (1 - float(r["reported"]) / better), places=2)
        s = self.summary["simpletes_vs_unet"]
        self.assertGreater(s["1"]["pct_below_unet_if_at_step_H"], 9)
        self.assertLess(s["4"]["pct_below_unet_if_mean_of_steps_1_H"], 0)
        self.assertGreater(s["32"]["pct_below_unet_if_mean_of_steps_1_H"], 3)
        # The U-Net value SimpleTES prints for H = 32 is the U-Net's MAE at step 32 alone.
        self.assertEqual(round(self.summary["unet_C4"]["step32_K1"], 4), self.summary["simpletes_quoted_unet_H32"])
        self.assertEqual(round(self.summary["unet_C4"]["mean_1_32_K2"], 4), 0.0264)

    def test_benchmark_models_grand_average(self):
        rows = read_csv("benchmark_models.csv")
        per = [float(r["mae_seed_mean"]) for r in rows if r["method"] == "unet" and r["context"] == "4"
               and r["steps_ahead"] == "1" and r["held_out"] == "0" and not r["condition"].startswith("grand")]
        self.assertEqual(len(per), 8)
        self.assertAlmostEqual(sum(per) / 8, self.summary["main"]["C4_h1"]["best_mae"], places=6)

    def test_screening_lists_every_census_source(self):
        screened = " ".join(r["source_ids"] for r in read_csv("screening.csv"))
        for r in read_csv("census.csv"):
            for sid in r["source_ids"].split(";"):
                self.assertIn(sid, screened)


class TestAgainstUnpublishedFiles(unittest.TestCase):
    def test_quotations_are_in_the_saved_sources(self):
        if not HAVE_SOURCES:
            self.skipTest("saved source texts are not published (other authors' texts)")
        norm = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
        for r in read_csv("census.csv"):
            texts = [norm(pathlib.Path(HERE, "sources", f"{sid}.txt").read_text())
                     for sid in r["source_ids"].split(";")]
            self.assertTrue(any(norm(r["number_verbatim"]) in t for t in texts), r["id"])

    def test_recomputation_matches_committed_baselines(self):
        if not HAVE_DATA:
            self.skipTest("data/ not downloaded (run fetch_data.py; about 4.6 GB)")
        traces = np.load(os.path.join(HERE, "data", "traces.npy"), mmap_mode="r")
        start, n = bl.test_windows(0, 4)
        got = bl.mean_baseline_mae(traces, start, n, 4, 4)
        want = [float(r["mae"]) for r in read_csv("baselines.csv")
                if r["baseline"] == "mean" and r["context"] == "4" and r["condition"] == "gain"]
        np.testing.assert_allclose(got, want, atol=1e-7)

    def test_data_manifest(self):
        if not HAVE_DATA:
            self.skipTest("data/ not downloaded (run fetch_data.py; about 4.6 GB)")
        with open(os.path.join(HERE, "raw", "data_manifest.sha256")) as f:
            lines = [ln.split() for ln in f if ln.strip()]
        self.assertEqual(len(lines), 3)
        for digest, path, size in lines:
            self.assertEqual(os.path.getsize(os.path.join(HERE, path)), int(size))
            if path.endswith("combined.json"):
                self.assertEqual(fd.sha256(pathlib.Path(HERE) / path), digest)


if __name__ == "__main__":
    unittest.main()

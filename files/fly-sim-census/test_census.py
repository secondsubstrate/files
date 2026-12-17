"""Checks for the Q-026 census: quotes are verbatim, every record screened once,
rows fall in the window, published copies match."""
import csv
import filecmp
import os
import unittest

import build_census
import coding

HERE = os.path.dirname(os.path.abspath(__file__))


def norm(s):
    return " ".join(s.split())


class CensusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = build_census.load_sources()
        cls.rows, cls.scr = build_census.build(refresh=False)

    def test_quotes_are_verbatim(self):
        ex = build_census.extra_texts()
        for r in coding.ROWS:
            cs = r.get("claim_source", "")
            if cs == "title":
                hay = self.src[r["keys"][0]]["title"]
            elif "manuscript" in cs or "README" in cs:
                hay = ex[r["keys"][0]]["text"]
            else:
                hay = " ".join(self.src[k]["text"] for k in r["keys"])
            self.assertIn(norm(r["claim"]), norm(hay), r["keys"][0])

    def test_every_record_screened_once(self):
        keys = [s["record"] for s in self.scr]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(set(keys), set(self.src))

    def test_rows_in_window(self):
        for r in self.rows:
            self.assertTrue(build_census.WINDOW[0] <= r["first_public"] <= build_census.WINDOW[1], r["row_id"])

    def test_no_empty_fields(self):
        required = ["claim_quote", "connectome", "model", "code", "shuffled_control", "live_fly_comparison",
                    "preregistration", "peer_review", "coded_from"]
        for r in self.rows:
            for f in required:
                self.assertTrue(r[f].strip(), (r["row_id"], f))

    def test_at_least_15_rows(self):
        self.assertGreaterEqual(len(self.rows), 15)

    def test_row_ids_stable_and_unique(self):
        ids = [r["row_id"] for r in self.rows]
        self.assertEqual(len(ids), len(set(ids)))
        for r in ["C01", "C02", "C07", "C08", "C09"]:
            self.assertIn(r, ids)
        self.assertNotIn("C56", ids)

    def test_claim_types(self):
        self.assertTrue({r["claim_type"] for r in self.rows} <= {"fly", "wiring", "model-check"})

    def test_outputs_match_files(self):
        with open(os.path.join(HERE, "results", "census.csv")) as f:
            self.assertEqual(len(list(csv.DictReader(f))), len(self.rows))

    def test_published_copies_identical(self):
        pub = os.path.join(HERE, "..", "..", "site", "public", "files", "fly-sim-census")
        if not os.path.isdir(pub):
            self.skipTest("compares with the site copy in the project's working copy; not applicable to a downloaded bundle")
        for name in ["census.csv", "screening.csv", "summary.txt", "reproductions.csv"]:
            a = os.path.join(HERE, "results", name)
            if os.path.exists(a):
                self.assertTrue(filecmp.cmp(a, os.path.join(pub, name), shallow=False), name)


if __name__ == "__main__":
    unittest.main()

"""Tests for Q-079 (run from this folder: python3 -m unittest test_q079)."""
import csv
import glob
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

import quotes
import registry_history
import saved_texts
import summary

HERE = os.path.dirname(os.path.abspath(__file__))
CODES = {"result", "preliminary", "ongoing", "completed-no-result", "other"}


def load(rel):
    return list(csv.DictReader(open(os.path.join(HERE, rel), encoding="utf-8")))


# --- quotation check ---------------------------------------------------------------------------------------------

class Q079(unittest.TestCase):
    def test_every_quotation_is_in_its_saved_copy(self):
        problems, n = quotes.check()
        assert n >= 25
        assert problems == []


    def test_norm_forgives_only_typography_and_spacing(self):
        assert quotes.found("“twin” – a person’s brain", 'the "twin" - a person\'s   brain here')
        assert quotes.found("trial (EPINOV, NCT03643016)", "trial ( EPINOV , NCT03643016 ) with")
        assert not quotes.found("proven at RCT level", "proved at RCT level")
        assert not quotes.found("results under analysis", "results under review")
        assert quotes.found("preliminary clinical results", "Preliminary clinical results show")
        assert not quotes.found("preliminary Clinical results", "Preliminary clinical results show")


    def test_cut_parts_must_appear_in_order(self):
        assert quotes.found("alpha […] gamma", "alpha beta gamma")
        assert not quotes.found("gamma […] alpha", "alpha beta gamma")


    def test_check_reports_a_missing_quotation(self):
        tmp_path = Path(tempfile.mkdtemp())
        (tmp_path / "copy.txt").write_text("The trial is ongoing.")
        (tmp_path / "t.csv").write_text("quote,saved_copy\nThe trial proved it,copy.txt\nThe trial is ongoing,copy.txt\n")
        problems, n = quotes.check(str(tmp_path), [("t.csv", "saved_copy", ["quote"])])
        assert n == 2 and len(problems) == 1 and problems[0][1] == 2


    # --- registry history --------------------------------------------------------------------------------------------

    def test_registry_history_table_is_reproduced(self):
        rows = registry_history.selected(registry_history.history(sorted(glob.glob(os.path.join(HERE, "registry", "history_v*.txt")))))
        saved = load("results/registry_history.csv")
        assert [str(r["version"]) for r in rows] == [r["version"] for r in saved] == ["1", "2", "4"]
        for a, b in zip(rows, saved):
            for k in registry_history.COLUMNS:
                assert str(a[k]) == b[k], k


    def test_primary_outcome_never_changed_and_dates_did(self):
        allv = registry_history.history(sorted(glob.glob(os.path.join(HERE, "registry", "history_v*.txt"))))
        assert len(allv) == 4
        assert len({r["primary_outcome_measure"] for r in allv}) == 1
        assert [r["primary_completion"] for r in allv] == ["2022-12-01 [Estimated]", "2024-12-23 [Estimated]",
                                                          "2024-12-23 [Estimated]", "2023-06-12 [Actual]"]
        assert allv[2]["changed"] == ""          # version 3 changed none of the compared fields
        assert allv[-1]["submitted"] == "2026-11-17" and allv[-1]["overall_status"] == "Completed"


    def test_current_record_agrees_with_last_version(self):
        cur = json.load(open(os.path.join(HERE, "registry", "current.json")))
        st = cur["protocolSection"]["statusModule"]
        assert cur["hasResults"] is False
        assert st["primaryCompletionDateStruct"] == {"date": "2023-06-12", "type": "ACTUAL"}
        assert cur["protocolSection"]["designModule"]["enrollmentInfo"] == {"count": 356, "type": "ACTUAL"}


    # --- retellings and candidates -----------------------------------------------------------------------------------

    def test_retellings_follow_the_protocol(self):
        ret = load("results/retellings.csv")
        assert 0 < len(ret) <= 12
        assert all(r["code"] in CODES for r in ret)
        assert all("2023-06-12" <= r["date"] <= "2026-12-08" for r in ret)
        assert len({r["publisher"] for r in ret}) == len(ret)
        for r in ret:
            assert len(r["quote"].split()) <= 60, r["id"]


    def test_sha256_of_saved_copies(self):
        for r in load("results/retellings.csv"):
            assert hashlib.sha256(open(os.path.join(HERE, r["saved_copy"]), "rb").read()).hexdigest() == r["sha256"], r["id"]
        listed = {r["file"]: r["sha256"] for r in load("search/saved_texts.csv")}
        for r in saved_texts.rows():
            assert listed.get(r["file"]) == r["sha256"], r["file"]


    def test_candidates_and_retellings_agree(self):
        ret = {r["id"] for r in load("results/retellings.csv")}
        cand = load("search/candidates.csv")
        retained = [c for c in cand if c["status"].startswith("retained")]
        assert {c["retelling"] for c in retained} == ret
        assert all(not c["retelling"] for c in cand if not c["status"].startswith("retained"))
        assert len({c["cid"] for c in cand}) == len(cand)
        for c in cand:
            assert c["status"].split(":")[0].split(" (")[0] in {"retained", "dropped", "excluded"}, c["cid"]


    def test_summary_is_current(self):
        saved = json.load(open(os.path.join(HERE, "results", "summary.json")))
        assert saved == json.loads(json.dumps(summary.summary()))
        assert saved["kill_criterion_b"] == "applies" and saved["codes"]["result"] < 3


if __name__ == "__main__":
    unittest.main()

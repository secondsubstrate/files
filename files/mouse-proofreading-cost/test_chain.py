"""Tests for chain.py: the printed numbers of each source are reproduced.

Run: python3 -m unittest test_chain (from this folder).
"""

import math
import unittest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain  # noqa: E402

R = chain.compute()


def close(a, b, rel=0.01):
    return math.isclose(a, b, rel_tol=rel)


def test_wellcome_box_cost_matches_printed():
    assert R["box_usd"] == chain.WT_BOX_USD


def test_conclusion5_at_box_rate_is_2bn():
    assert R["conclusion5_usd"] == 2e9
    assert R["box_over_conclusion5"] == (3.0, 10.0)


def test_p20_proofreading_is_box_plus_hosting():
    assert R["box_plus_hosting"] == chain.WT_P20_PROOF_USD


def test_p20_total_is_sum_of_parts():
    assert close(R["total_low"], chain.WT_TOTAL[0]) and close(R["total_high"], chain.WT_TOTAL[1])


def test_pathfinder_800_and_84():
    assert close(R["pt_wellcome_low_end"], 800, rel=0.005)
    assert close(R["factor_vs_low_end"], 84, rel=1e-9)


def test_pathfinder_67200_from_table1_within_2_percent():
    assert R["pf_errors"] == 3564
    assert close(R["pf_pt_recomputed"], chain.PF_PT, rel=0.02)


def test_workforce_is_the_low_end():
    assert R["workforce_check_py"] == chain.WT_BOX_PY[0]


def test_whole_brain_at_pathfinder_pt():
    assert round(R["pf_person_years"]) == 3577
    assert close(R["pf_usd_at_wellcome_rate"], 71.5e6, rel=0.005)


def test_divisions():
    assert close(R["usd_6bn_over_84"], 71.4e6, rel=0.001)
    assert close(R["usd_8bn_over_84"], 95.2e6, rel=0.001)
    assert R["usd_8bn_over_100"] == chain.JAIN_RESULT_USD
    assert 70e6 <= R["usd_6bn_over_84"] and R["usd_8bn_over_84"] <= 95.5e6


def test_table1_no_stage_has_100x_more_errors():
    assert R["table1_max_total_ratio"] < 100
    agglo = R["table1_ratios"]["FFN v1.5 (agglo)"]
    assert close(agglo["total"], 6.49, rel=0.005)
    assert agglo["mergers"] < 1  # PATHFINDER has more mergers than this stage


def test_text_ratios_in_paper():
    t = chain.PF_TABLE1
    # OC lowered mergers 9.9x (v1.5 single -> base), raised splits 1.8x; agglo lowered splits 2.2x
    assert close(t["FFN v1.5 (single)"][2] / t["FFN v1.5 (base)"][2], 9.8, rel=0.02)
    assert close(t["FFN v1.5 (base)"][1] / t["FFN v1.5 (single)"][1], 1.8, rel=0.02)
    assert close(t["FFN v1.5 (base)"][1] / t["FFN v1.5 (agglo)"][1], 2.2, rel=0.02)


def test_block_volume_ratio():
    assert close(R["block_mm3"], 0.000676, rel=0.001)
    assert 735_000 < R["brain_over_block"] < 745_000


def test_mogen_157():
    assert round(R["mogen_saved_py"]) == chain.MOGEN_SAVED_PY


class TestChain(unittest.TestCase):
    pass


for _name, _f in list(globals().items()):
    if _name.startswith("test_") and callable(_f):
        setattr(TestChain, _name, lambda self, f=_f: f())

if __name__ == "__main__":
    unittest.main()

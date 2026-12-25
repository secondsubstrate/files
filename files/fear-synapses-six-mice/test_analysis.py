"""Tests fixed in PREREGISTRATION.md before the code. Synthetic data are deterministic (normal quantile grids).

Usage (from the repository root):
  uv run --with numpy==2.4.6 --with scipy==1.17.1 --with xlrd==2.0.1 \
      python -I research/q-165-a1-fear-synapses/test_analysis.py
"""
from __future__ import annotations

import csv
import hashlib
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.special import ndtri

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis as A  # noqa: E402


def grid(n: int, shift: float = 0.0) -> np.ndarray:
    """n values with exactly normal quantiles: mean = shift, SD close to 1."""
    return ndtri((np.arange(n) + 0.5) / n) + shift


def make_blocks(spec) -> list[dict]:
    """spec: (animal, group, [(shift, n), ...]) -> blocks in the shape the analysis uses."""
    blocks = []
    for animal, group, parts in spec:
        for i, (shift, n) in enumerate(parts):
            x = grid(n, shift)
            blocks.append({"animal": animal, "group": group, "block": str(i), "x": x, "y": float(x.mean()), "n": n})
    return blocks


def t01_article_p_values():
    s1 = A.table_s1()
    for fig, item, printed, digits in (("4F", "MSB synapse", 0.0022, 4), ("S4D", "MSB>2 synapse", 0.0087, 4),
                                       ("4G", "MSS synapse", 0.5887, 4), ("S3J", "vesicle cloud area", 0.535, 3),
                                       ("S6E", "shaft synapse", 0.0095, 4)):
        p = A.exact_mwu(s1[(fig, item, "control")], s1[(fig, item, "conditioned")])
        assert round(p, digits) == printed, (fig, p)


def t02_permutation_floor():
    assert abs(A.perm_test([1, 2], [3, 4])[0] - 1 / 3) < 1e-12
    assert abs(A.perm_test([1, 2, 3], [4, 5, 6])[0] - 0.1) < 1e-12
    assert abs(A.perm_test([1, 2, 3, 4], [5, 6, 7, 8])[0] - 2 / 70) < 1e-12
    assert A.perm_test([1, 2], [3, 4])[1] == 1 / 3


def t03_shift_in_synapses_not_in_animals():
    e = 0.001
    spec = [("a1", "control", [(e, 20000), (-e, 20000)]), ("a2", "control", [(e, 20000), (-e, 20000)]),
            ("a3", "control", [(e, 20000), (-e, 20000)]),
            ("b1", "conditioned", [(0.2 + e, 200000), (0.2 - e, 200000)]),
            ("b2", "conditioned", [(-0.1 + e, 20000), (-0.1 - e, 20000)]),
            ("b3", "conditioned", [(-0.1 + e, 20000), (-0.1 - e, 20000)])]
    blocks = make_blocks(spec)
    naive = A.naive_synapse_tests(blocks)
    assert naive["mwu_log10_p"] < -6 and naive["welch_p"] < 1e-6, naive
    u = A.unit_analysis(blocks, "y", "n")
    assert abs(u["m2"]["delta"]) < 0.01, u["m2"]
    assert not u["wide"]["excludes_zero"]
    assert u["m2"]["lo"] < 0 < u["m2"]["hi"]


def t04_known_shift():
    e = 0.001
    spec = [(f"a{i}", "control", [(e, 20000), (-e, 20000)]) for i in range(3)]
    spec += [(f"b{i}", "conditioned", [(0.2 + e, 20000), (0.2 - e, 20000)]) for i in range(3)]
    blocks = make_blocks(spec)
    u = A.unit_analysis(blocks, "y", "n")
    s_w = A.pooled_sd(blocks)
    assert abs(u["m2"]["delta"] / s_w - 0.2) < 0.02
    assert u["m2"]["lo"] - 1e-12 <= 0.2 <= u["m2"]["hi"] + 1e-12
    assert u["wide"]["lo"] > 0


def t05_reml_equals_anova_when_balanced():
    y = [5.0, 5.4, 4.9, 6.1, 6.3, 5.8, 4.2, 4.5, 4.4, 7.9, 8.3, 8.0, 6.9, 7.2, 7.4, 9.1, 8.8, 9.3]
    cluster = [c for c in "abcdef" for _ in range(3)]
    group = [0.0] * 9 + [1.0] * 9
    m1 = A.reml_random_intercept(y, group, cluster)
    means = [np.mean(y[i:i + 3]) for i in range(0, 18, 3)]
    m2 = A.animal_means_interval(means[:3], means[3:])
    assert abs(m1["beta"] - m2["delta"]) < 1e-6 and abs(m1["se"] - m2["se"]) < 1e-6, (m1, m2)
    assert abs(m1["lo"] - m2["lo"]) < 1e-5 and abs(m1["hi"] - m2["hi"]) < 1e-5
    k = 3
    msw = sum(((np.array(y[i:i + 3]) - means[i // 3]) ** 2).sum() for i in range(0, 18, 3)) / (18 - 6)
    msb = k * (((np.array(means[:3]) - np.mean(means[:3])) ** 2).sum()
               + ((np.array(means[3:]) - np.mean(means[3:])) ** 2).sum()) / (6 - 2)
    assert abs(m1["sigma_u"] ** 2 - (msb - msw) / k) < 1e-6, (m1["sigma_u"] ** 2, (msb - msw) / k)
    assert abs(m1["sigma_e"] ** 2 - msw) < 1e-6 and not m1["boundary"]


def t06_reml_boundary():
    y = [1.0, 2.0, 3.0, 2.0, 3.0, 1.0, 2.0, 1.0, 3.0, 4.0, 5.0, 6.0, 5.0, 6.0, 4.0, 6.0, 4.0, 5.0]
    cluster = [c for c in "abcdef" for _ in range(3)]
    group = [0.0] * 9 + [1.0] * 9
    m1 = A.reml_random_intercept(y, group, cluster)
    assert m1["boundary"] and m1["sigma_u"] == 0.0
    assert abs(m1["beta"] - (np.mean(y[9:]) - np.mean(y[:9]))) < 1e-9


def t07_bootstrap_enumeration():
    a, b = [0.1, 0.4, 0.3], [0.9, 0.5, 0.7]
    boot = A.boot_enum(a, b)
    assert boot["n"] == 729
    assert abs(boot["mean"] - (np.mean(b) - np.mean(a))) < 1e-12
    flat = A.boot_enum([0.2, 0.2, 0.2], [0.5, 0.5, 0.5])
    assert abs(flat["lo"] - 0.3) < 1e-12 and abs(flat["hi"] - 0.3) < 1e-12


def t08_synapse_numbers():
    assert A.n0(1.0) == 6
    assert A.n1(1.0, 0.0, 1.0) == A.n0(1.0)
    assert A.n1(0.2, 0.0, 1.0) == A.n0(0.2)
    tau = 0.2 / (math.sqrt(2) * A.Z95) * 1.01          # ceiling just below 0.95
    assert A.p_pair(0.2, tau, 1.0, math.inf) < 0.95
    assert A.n1(0.2, tau, 1.0) == "unreachable"
    n = A.n1(0.2, tau / 2, 1.0)
    assert A.p_pair(0.2, tau / 2, 1.0, n) >= 0.95 > A.p_pair(0.2, tau / 2, 1.0, n - 1)


def t09_animals_for_power():
    assert A.animals_for_power(1.0) == 17
    assert A.animals_for_power(0.5) == 64 and A.animals_for_power(0.8) == 26      # textbook values
    assert A.animals_for_power(0.0) == "unbounded"


def t10_msb_shares():
    index = np.array([0, 0, 0, 0, 1, 1, 2, 2, 2, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0], dtype=float)
    m = A.msb_measures(index)
    assert m["n_valid"] == 20 and abs(m["d1"] - 35.0) < 1e-12 and abs(m["d2"] - 15.0) < 1e-12
    assert abs(m["gt2_share"] - 100 / 3) < 1e-9 and m["n_singletons"] == 0
    m = A.msb_measures(np.array([0, 1, 1, np.nan]))
    assert m["n_valid"] == 3 and m["n_excluded"] == 1


def t11_rerun_is_identical():
    def digests():
        return [hashlib.sha256((HERE / n).read_bytes()).hexdigest() for n in ("blocks.csv", "animals.csv", "results.csv")]
    if not (HERE / "results.csv").exists():
        raise AssertionError("run analysis.py first")
    before = digests()
    subprocess.run([sys.executable, "-I", str(HERE / "analysis.py")], check=True, stdout=subprocess.DEVNULL)
    assert digests() == before


def main() -> int:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("t") and k[1:3].isdigit()]
    skip = set(sys.argv[1:])
    failed = 0
    for t in tests:
        if t.__name__ in skip:
            print(f"SKIP {t.__name__}")
            continue
        try:
            t()
            print(f"ok   {t.__name__}")
        except AssertionError as err:
            failed += 1
            print(f"FAIL {t.__name__}: {err}")
    print(f"{len(tests) - failed - len(skip)} of {len(tests) - len(skip)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

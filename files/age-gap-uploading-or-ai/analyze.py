"""Age gaps in support for mind uploading and in trust in AI (AIMS 2023 Supplement).

Run from this folder with Python 3.11 and NumPy: python3 analyze.py > results.json
Reads aims.csv only. Same calculation, seed and order as the preregistered plan.
"""
import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TRUST = ["LLMtrust", "chatbottrust", "robottrust", "gameAItrust"]
FIELDS = ["attention", "age", "weight", "upload2", *TRUST]
# Weighted means printed by the survey authors, rounded to two decimals.
PUBLISHED_MEANS = [3.53, 4.01, 3.77, 3.77, 4.17]


def read_aims(path=HERE / "aims.csv"):
    with open(path) as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 1099 or any(r["attention"] != "(2) agree" for r in rows):
        raise ValueError("Check release and attention filter")
    a = np.array([[float(r[k]) for k in FIELDS[1:]] for r in rows
                  if all(r[k] for k in FIELDS[1:])])
    age, w = a[:, :2].T
    items = a[:, 2:]
    if not (np.isfinite(a).all() and min(age) >= 18 and min(w) > 0
            and np.isin(items, range(1, 8)).all()):
        raise ValueError("Unexpected response")
    means = np.average(items, axis=0, weights=w)
    np.testing.assert_allclose(means, PUBLISHED_MEANS, atol=.005)
    # Columns: age, support for uploading (upload2), trust in AI (mean of four items), weight.
    return np.column_stack((age, items[:, 0], items[:, 1:].mean(1), w)), means


def slopes(sample):
    """Weighted correlations of age with support and with trust.

    Equal to the slopes of weighted regressions on standardized values.
    The last axis holds age, support, trust, weight. Works on batches too.
    """
    values, w = sample[..., :3], sample[..., 3:]
    centered = values - (values*w).sum(-2, keepdims=True)/w.sum(-2, keepdims=True)
    unit = centered / np.sqrt((w*centered**2).sum(-2, keepdims=True))
    return (w*unit[..., :1]*unit[..., 1:]).sum(-2)


def decide(d, low, high):
    """Verdict rule fixed before the calculation (unrounded values)."""
    if abs(d) < .05 and low > -.10 and high < .10:
        return "shared gap"
    if abs(d) >= .10 and (high < 0 or low > 0):
        return "uploading has its own gap"
    return "can't tell"


def primary(a):
    u, t = slopes(a)
    # 20,000 resamples of people with replacement, in 200 blocks of 100;
    # each person's age, two answers and weight stay together; weights are not recalibrated.
    rng = np.random.default_rng(181)
    differences = []
    for _ in range(200):
        idx = rng.integers(0, len(a), (100, len(a)))
        b = slopes(a[idx])
        differences.extend(b[:, 0] - b[:, 1])
    ci = np.quantile(differences, [.025, .975])
    groups = []
    bands = np.digitize(a[:, 0], [35, 55])
    for band in range(3):
        part = a[bands == band]
        groups.append([len(part), *np.average(part[:, 1:3], axis=0, weights=part[:, 3])])
    return dict(n=len(a), upload=u, trust=t, delta=u-t, ci=ci.tolist(),
                verdict=decide(u-t, *ci), groups=groups)


if __name__ == "__main__":
    sample, means = read_aims()
    result = primary(sample)
    result["groups_labels"] = ["18-34", "35-54", "55+"]
    result["item_means"] = dict(zip(FIELDS[3:], means))
    print(json.dumps(result, indent=2, allow_nan=False))

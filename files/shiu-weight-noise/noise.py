"""Weight noise of the Q-080 protocol.

sigma: the sample standard deviation of ln(measured / leave-one-out line prediction) over the ten
connections of Holler et al. (2021), from the published Q-078 table (loo_P.csv).
Arm A: one factor exp(sigma*z - sigma^2/2) per connection (row of the connectivity file).
Arm B: a connection with n synapses gets the mean of n such factors (one error per synapse).
Arm C: no noise. Factors are positive and have mean 1; the sign of a weight never changes.
Addendum F (PROTOCOL.md, change 2): arms F and H are arm A with the fly sigma of our Q-082 (commit 219f69b):
F with FlyWire v783 counts, H with hemibrain counts.
"""

import csv
import hashlib
import math
import statistics
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LOO_SHA256 = "5658b988847fd1ba616dac47ceed6d2704c19d7eae1e8516380a13c9fdd12e2f"
WEIGHT = "Excitatory x Connectivity"
ARM_CODE = {"A": 1, "B": 2, "F": 4, "H": 5}
# Q-082 results/summary.json (SHA-256 413de727...7c6a4f), flywire.sigma_loo and hemibrain.sigma_loo
FLY_SIGMA = {"F": 1.1231389555073723, "H": 0.892141415064111}
SEED_BASE = 20261208000


def loo_table():
    for p in (HERE / "q078" / "loo_P.csv", HERE.parent / "q-078-synapse-size-strength" / "results" / "loo_P.csv"):
        if p.exists():
            return p
    raise SystemExit("loo_P.csv of Q-078 not found")


def sigma(path=None):
    path = Path(path) if path else loo_table()
    if hashlib.sha256(path.read_bytes()).hexdigest() != LOO_SHA256:
        raise SystemExit(f"{path} is not the published Q-078 table")
    with open(path, newline="") as f:
        e = [math.log(float(r["measured"]) / float(r["line"])) for r in csv.DictReader(f)]
    if len(e) != 10:
        raise SystemExit("expected ten connections")
    return statistics.stdev(e)


def arm_sigma(arm):
    """Sigma of an arm: the mouse value of Q-078 for A and B, the fly values of Q-082 for F and H."""
    if arm in FLY_SIGMA:
        return FLY_SIGMA[arm]
    if arm in ("A", "B"):
        return sigma()
    raise ValueError(arm)


def seed(arm, k):
    return SEED_BASE + 100 * ARM_CODE[arm] + k


def factors(arm, n_syn, sig, rng):
    """Positive mean-1 factors, one per connection; n_syn = synapses per connection (integers >= 1)."""
    n_syn = np.asarray(n_syn, dtype=np.int64)
    if n_syn.min() < 1:
        raise ValueError("every connection needs at least one synapse")
    if arm in ("A", "F", "H"):
        return np.exp(sig * rng.standard_normal(len(n_syn)) - sig * sig / 2)
    if arm == "B":
        per_syn = np.exp(sig * rng.standard_normal(int(n_syn.sum())) - sig * sig / 2)
        starts = np.concatenate(([0], np.cumsum(n_syn)[:-1]))
        return np.add.reduceat(per_syn, starts) / n_syn
    raise ValueError(arm)


def perturb(df, arm, k, sig):
    """Copy of the connectivity table with the weight column multiplied by the factors of draw (arm, k)."""
    w = df[WEIGHT].to_numpy()
    f = factors(arm, np.abs(w), sig, np.random.default_rng(seed(arm, k)))
    out = df.copy()
    out[WEIGHT] = w * f
    return out, f

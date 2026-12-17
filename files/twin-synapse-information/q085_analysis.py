"""Q-085: precision of «4.7 bits per synapse» (Bartol et al., eLife 2015) and what a size-reading scan could recover.

Implements PROTOCOL.md (rows R1-R5 and the gate). Python 3.9+, standard library only.

Inputs (downloaded into inputs/ on first run, SHA-256 checked, never redistributed):
  - suppfiles.tar.gz of Bartol et al. 2015 (545 MB; set BARTOL_TARBALL=<path> to use a copy you already have)
  - soma_subgraph_synapses_spines_v185.csv of Dorkenwald et al. 2022 (Zenodo 3710459, CC BY 4.0)
  - results/loo_P.csv of our Q-078 (read from the repository, or from the site if absent)

Usage: python3 analysis.py      (writes results/)
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import mmap
import os
import random
import re
import statistics as st
import sys
import tarfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
RESULTS = HERE / "results"
SEED = 20261209
NBOOT = 10_000

BARTOL_URL = "http://www.mcell.cnl.salk.edu/models/hippocampus-spine-analysis-2015-1/suppfiles.tar.gz"
BARTOL_SHA = "86bc9cb10233e1709a9d6cdf6e66b96cb81907c35dc2f83986807302fa455477"
TRIAL_SHA = {
    1: "5e55055f46e6a7f1441ee6718b9426c42c38cbc8880ce45c6ce3350417845ba3",
    2: "fd7a5d67d0e09b0159f54a1824bc5a8f334aaab7e926568265ce69e23f4da4b7",
    3: "8fb9665df47d94c2e67a1b826a6b054619d158034af9e1035fef2db31f990934",
    4: "d991ad3b9f718192a63186643a844cda9da2137b915dd11cbab62b1fb1d89947",
}
BLEND = "neuropil_recon.trial_1.blend"
DORK_URL = "https://zenodo.org/api/records/3710459/files/soma_subgraph_synapses_spines_v185.csv/content"
DORK_SHA = "ac22845bf2078fad27f895b0d4ab1f8b1bf980a2f00056be3f1eec6183770ae4"
LOO_REPO = HERE.parent / "q-078-synapse-size-strength" / "results" / "loo_P.csv"
LOO_URL = "https://secondsubstrate.org/files/synapse-size-strength/results/loo_P.csv"
SIGMA_Q080 = 0.7132  # fixed in research/q-080-shiu-weight-noise/PROTOCOL.md

PAPER_CV, PAPER_R, PAPER_N, PAPER_BITS = 0.083, 60.0, 26.3, 4.72
TRIPLET = ("d000p_sy210", "d000p_sy340P", "d000p_sy434")
SIGN_ERROR = ("d000p_sy131P", 1)  # (spine, trial) with a negative head volume


# ---------------------------------------------------------------- maths

def erfinv(y: float) -> float:
    """Inverse error function by bisection on math.erf (|y| < 1)."""
    lo, hi = -6.0, 6.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.erf(mid) < y:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


Z69 = math.sqrt(2) * erfinv(0.69)


def n_levels(r: float, cv: float, z: float = Z69) -> float:
    """Bartol et al., Methods: N = ln R / ln(1 + 2 CV z)."""
    return math.log(r) / math.log(1 + 2 * cv * z)


def bits(n: float) -> float:
    return math.log2(n)


def n_levels_log(r: float, sigma: float, z: float = Z69) -> float:
    """Log-scale variant: levels spaced 2 z sigma apart in ln(size)."""
    return math.log(r) / (2 * z * sigma)


def pair_cv(values) -> float:
    """Population SD / mean (numpy.std default, as in the paper's Python code); for two values |a-b|/(a+b)."""
    return st.pstdev(values) / st.mean(values)


def percentile(sorted_xs, q: float) -> float:
    """Linear interpolation between order statistics (numpy default), q in [0, 100]."""
    xs = sorted_xs
    pos = (len(xs) - 1) * q / 100
    i = math.floor(pos)
    if i + 1 >= len(xs):
        return xs[-1]
    return xs[i] + (xs[i + 1] - xs[i]) * (pos - i)


def binom_cdf(k: int, n: int, p: float = 0.5) -> float:
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k + 1))


def median_ci_orderstat(n: int, k: int) -> float:
    """Coverage of (x_(k), x_(n+1-k)) as an interval for the median (1-based k)."""
    return 1 - 2 * binom_cdf(k - 1, n)


def gammainc_lower_reg(a: float, x: float) -> float:
    """Regularized lower incomplete gamma P(a, x) (series / continued fraction, Numerical Recipes)."""
    if x <= 0:
        return 0.0
    gln = math.lgamma(a)
    if x < a + 1:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(1000):
            ap += 1
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-15:
                break
        return s * math.exp(-x + a * math.log(x) - gln)
    b = x + 1 - a
    c = 1e300
    d = 1 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
    return 1 - math.exp(-x + a * math.log(x) - gln) * h


def chi2_ppf(p: float, df: int) -> float:
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if gammainc_lower_reg(df / 2, mid / 2) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def bootstrap_median(xs, rng: random.Random, nboot: int = NBOOT):
    n = len(xs)
    meds = sorted(st.median(rng.choices(xs, k=n)) for _ in range(nboot))
    return percentile(meds, 2.5), percentile(meds, 97.5)


# ---------------------------------------------------------------- inputs

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, dest: Path, expected: str) -> Path:
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        print(f"downloading {url}", file=sys.stderr)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
        with urllib.request.urlopen(req) as r, dest.open("wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
    got = sha256(dest)
    if got != expected:
        raise SystemExit(f"SHA-256 mismatch for {dest.name}: {got} != {expected}")
    return dest


def bartol_files():
    """Returns paths of the four .dat tables and the trial-1 .blend, extracting them once from the tarball."""
    want = [f"spine_head_analysis.trial_{t}.dat" for t in range(1, 5)] + [BLEND]
    out = INPUTS / "suppfiles"
    if not all((out / w).exists() for w in want):
        tgz = Path(os.environ["BARTOL_TARBALL"]) if os.environ.get("BARTOL_TARBALL") else INPUTS / "suppfiles.tar.gz"
        fetch(BARTOL_URL, tgz, BARTOL_SHA)
        out.mkdir(parents=True, exist_ok=True)
        with tarfile.open(tgz, "r:gz") as tf:
            for m in tf:
                name = Path(m.name).name
                if name in want and m.isfile():
                    with tf.extractfile(m) as src, (out / name).open("wb") as dst:
                        while True:
                            b = src.read(1 << 20)
                            if not b:
                                break
                            dst.write(b)
    for t, h in TRIAL_SHA.items():
        if sha256(out / f"spine_head_analysis.trial_{t}.dat") != h:
            raise SystemExit(f"SHA-256 mismatch for trial {t}")
    return [out / f"spine_head_analysis.trial_{t}.dat" for t in range(1, 5)], out / BLEND


def read_trial(path: Path):
    """name -> (head_vol, exclude)."""
    d = {}
    header = None
    with path.open() as fh:
        lines = fh.read().splitlines()
    for line in lines:
        if line.startswith("#"):
            header = line[1:].split()
            continue
        f = line.split()
        d[f[0]] = (float(f[header.index("head_vol")]), f[header.index("exclude")] == "True")
    return d


PRINTABLE = re.compile(rb"[\x20-\x7e\t]{6,}")
OBJ = re.compile(r"(OB|ME)\S+")
AXON = re.compile(r"OB(a\d{3})")
SYN = re.compile(r"d\d{3}p_sy\d{3}[A-Za-z]*")


def axon_of_synapse(buf) -> dict:
    """Scan printable runs (as `strings -n 6`) in file order; every synapse name seen after an axon object
    name OBaNNN, and before the next object or mesh name, belongs to that axon's region list."""
    cur = None
    syn2ax: dict = {}
    for m in PRINTABLE.finditer(buf):
        s = m.group().decode("ascii").strip()
        if OBJ.fullmatch(s):
            a = AXON.fullmatch(s)
            cur = a.group(1) if a else None
            continue
        if cur:
            for x in SYN.findall(s):
                syn2ax.setdefault(x, set()).add(cur)
    return syn2ax


def load_bartol():
    dats, blend = bartol_files()
    trials = [read_trial(p) for p in dats]
    with blend.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
        syn2ax = axon_of_synapse(mm)
    blend_sha = sha256(blend)
    return trials, syn2ax, blend_sha


def head_volume(trials, name: str, which="mean") -> float:
    if which == "mean":
        return st.mean(t[name][0] for t in trials if name in t)
    return trials[which - 1][name][0]


def find_groups(syn2ax: dict):
    multi = [s for s, a in syn2ax.items() if len(a) != 1]
    if multi:
        raise SystemExit(f"synapses on more than one axon: {multi[:5]}")
    groups: dict = {}
    for s, a in syn2ax.items():
        groups.setdefault((next(iter(a)), s[:5]), []).append(s)
    return {k: sorted(v) for k, v in groups.items() if len(v) > 1}


def select_pairs(groups, trials):
    """Ten pairs a-j: groups of two spines whose both members have non-zero head volume in trial 1 and are
    not excluded in trial 1, plus SIGN_ERROR's pair (excluded in trial 1 only for its negative volume);
    from a group of three with one invalid member, the two valid spines. The triplet is returned apart."""
    t1 = trials[0]

    def valid(s):
        if s == SIGN_ERROR[0]:
            return all(not t[s][1] and t[s][0] > 0 for t in trials[1:])
        return s in t1 and not t1[s][1] and t1[s][0] > 0

    pairs, triplet, dropped = [], None, []
    for (ax, d), ss in sorted(groups.items()):
        if tuple(ss) == TRIPLET:
            triplet = (ax, ss)
            continue
        v = [s for s in ss if valid(s)]
        if len(v) == 2:
            pairs.append((ax, tuple(v)))
        if len(v) != len(ss):
            dropped.append((ax, ss, [s for s in ss if s not in v]))
    return pairs, triplet, dropped


def load_dorkenwald():
    p = fetch(DORK_URL, INPUTS / "soma_subgraph_synapses_spines_v185.csv", DORK_SHA)
    rows = list(csv.DictReader(p.open()))
    conns: dict = {}
    for r in rows:
        conns.setdefault((r["pre_root_id"], r["post_root_id"]), []).append(r)
    return rows, conns


def load_loo_errors():
    if LOO_REPO.exists():
        text = LOO_REPO.read_text()
        src = str(LOO_REPO.relative_to(HERE.parent.parent))
    else:
        req = urllib.request.Request(LOO_URL, headers={"User-Agent": "Mozilla/5.0 (research script)"})
        text = urllib.request.urlopen(req).read().decode()
        src = LOO_URL
    rows = list(csv.DictReader(io.StringIO(text)))
    e = [-math.log(float(r["ratio_line"])) for r in rows]
    return e, src, hashlib.sha256(text.encode()).hexdigest()


# ---------------------------------------------------------------- rows

def nrow(r, cv):
    n = n_levels(r, cv)
    return {"R": r, "CV": cv, "N": n, "bits": bits(n)}


def interval_row(lo_cv, hi_cv, r=PAPER_R):
    """CV interval -> N and bits interval (N falls as CV rises)."""
    return {"CV": [lo_cv, hi_cv], "N": [n_levels(r, hi_cv), n_levels(r, lo_cv)],
            "bits": [bits(n_levels(r, hi_cv)), bits(n_levels(r, lo_cv))]}


def main():
    RESULTS.mkdir(exist_ok=True)
    trials, syn2ax, blend_sha = load_bartol()
    groups = find_groups(syn2ax)
    pairs, triplet, dropped = select_pairs(groups, trials)
    t1 = trials[0]
    valid287 = sorted(s for s, (v, ex) in t1.items() if not ex)
    out: dict = {"inputs": {"bartol_tarball_sha256": BARTOL_SHA, "trial_sha256": TRIAL_SHA,
                            "blend_trial1_sha256": blend_sha,
                            "dorkenwald_sha256": DORK_SHA},
                 "z": Z69, "paper": {"CV": PAPER_CV, "R": PAPER_R, "N": PAPER_N, "bits": PAPER_BITS},
                 "identification": {"synapses_with_axon": len(syn2ax),
                                    "axons": len({next(iter(a)) for a in syn2ax.values()}),
                                    "same_axon_same_dendrite_groups": len(groups),
                                    "pairs_a_j": len(pairs),
                                    "groups_with_invalid_member": [[a, ss, bad] for a, ss, bad in dropped],
                                    "valid_spines_trial1": len(valid287)}}

    def hv(s, which="mean"):
        # the four-trial mean keeps the negative trial-1 value of SIGN_ERROR (plain mean, as in PROBE-task.md)
        return head_volume(trials, s, which)

    def cvs_for(pairs_, which="mean"):
        return [pair_cv([hv(a, which), hv(b, which)]) for _, (a, b) in pairs_]

    cv10 = cvs_for(pairs)
    med10 = st.median(cv10)
    gate = {"median_CV": med10, "N_at_60": n_levels(60, med10), "bits_at_60": bits(n_levels(60, med10)),
            "pass": abs(med10 - PAPER_CV) <= 0.0005 and abs(n_levels(60, med10) - PAPER_N) <= 1}
    # also with the sign-error value replaced by the mean of trials 2-4
    alt = [pair_cv([st.mean(t[x][0] for t in (trials[1:] if x == SIGN_ERROR[0] else trials)) for x in p])
           for _, p in pairs]
    gate["median_CV_sign_error_dropped"] = st.median(alt)
    out["gate"] = gate

    with (RESULTS / "pairs.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set", "axon", "spine_1", "spine_2", "pair_mean_head_vol_um3", "pair_cv"])
        for (ax, (a, b)), c in sorted(zip(pairs, cv10), key=lambda x: x[1]):
            w.writerow(["a-j", ax, a, b, f"{(hv(a) + hv(b)) / 2:.5f}", f"{c:.4f}"])
        ax, (x, y, zz) = triplet
        for a, b in ((x, zz), (x, y), (y, zz)):
            w.writerow(["k-m", ax, a, b, f"{(hv(a) + hv(b)) / 2:.5f}", f"{pair_cv([hv(a), hv(b)]):.4f}"])

    # R1 sampling
    rng = random.Random(SEED)
    r1 = {}
    lo, hi = bootstrap_median(cv10, rng)
    s10 = sorted(cv10)
    r1["ten_pairs"] = {"median_CV": med10, **nrow(60, med10), "bootstrap95": interval_row(lo, hi),
                       "orderstat_2_9": {"coverage": median_ci_orderstat(10, 2), **interval_row(s10[1], s10[8])},
                       "orderstat_3_8": {"coverage": median_ci_orderstat(10, 3), **interval_row(s10[2], s10[7])},
                       "pair_cvs_sorted": s10}
    trip = [pair_cv([hv(a), hv(b)]) for a, b in ((TRIPLET[0], TRIPLET[2]), (TRIPLET[0], TRIPLET[1]),
                                                   (TRIPLET[1], TRIPLET[2]))]
    for label, xs in (("thirteen_pairs_with_triplet", cv10 + trip),
                      ("nine_pairs_without_sign_error_pair",
                       [c for (ax, p), c in zip(pairs, cv10) if SIGN_ERROR[0] not in p])):
        m = st.median(xs)
        lo_, hi_ = bootstrap_median(xs, rng)
        r1[label] = {"n": len(xs), "median_CV": m, **nrow(60, m), "bootstrap95": interval_row(lo_, hi_)}
    for t in range(1, 5):
        # trial 1: the sign error is taken as its absolute value
        xs = [pair_cv([abs(hv(x, t)) for x in p]) for _, p in pairs]
        m = st.median(xs)
        lo_, hi_ = bootstrap_median(xs, rng)
        r1[f"trial_{t}_only"] = {"median_CV": m, **nrow(60, m), "bootstrap95": interval_row(lo_, hi_)}
    out["R1"] = r1

    # R2 range rules
    v287 = sorted(head_volume(trials, s) for s in valid287)
    paired = sorted(hv(x) for _, p in pairs for x in p)
    allpos = sorted(v for v in (st.mean(t[s][0] for t in trials if s in t) for s in t1) if v > 0)
    rules = {
        "i_paper_60": 60.0,
        "ii_max_min_287": v287[-1] / v287[0],
        "iii_p1_p99_287": percentile(v287, 99) / percentile(v287, 1),
        "iv_p2.5_p97.5_287": percentile(v287, 97.5) / percentile(v287, 2.5),
        "v_max_min_20_paired": paired[-1] / paired[0],
        "vi_max_min_all_positive_incl_clipped": allpos[-1] / allpos[0],
    }
    r2 = {k: nrow(v, med10) for k, v in rules.items()}
    r2["vi_n_spines"] = len(allpos)
    r2["min_max_287_um3"] = [v287[0], v287[-1]]
    rng2 = random.Random(SEED)
    sub = {}
    for n in (20, 50, 100, 200):
        ratios = sorted(max(s) / min(s) for s in (rng2.sample(v287, n) for _ in range(2000)))
        sub[str(n)] = nrow(st.median(ratios), med10)
    r2["vii_subsample_median_max_min"] = sub
    out["R2"] = r2

    # R3 segmentation floor
    def seg_cv(s):
        ts = trials[1:] if s == SIGN_ERROR[0] else trials
        v = [t[s][0] for t in ts]
        return st.stdev(v) / st.mean(v)

    sa = [(seg_cv(a), seg_cv(b)) for _, (a, b) in pairs]
    f4 = 0.5 * math.sqrt(st.mean((x * x + y * y) / 4 for x, y in sa))
    f1 = 0.5 * math.sqrt(st.mean(x * x + y * y for x, y in sa))
    corr = math.sqrt(max(0.0, med10 ** 2 - f4 ** 2))
    all4 = [s for s in t1 if all(s in t and not t[s][1] and t[s][0] > 0 for t in trials)]
    out["R3"] = {"F4": f4, "F1": f1, "corrected_CV": corr, **{f"corrected_{k}": v for k, v in nrow(60, corr).items()},
                 "median_s_20_paired": st.median([x for p in sa for x in p]),
                 "median_s_valid_all_trials": st.median([seg_cv(s) for s in all4]), "n_valid_all_trials": len(all4),
                 "corrected_with_F1": math.sqrt(max(0.0, med10 ** 2 - f1 ** 2))}

    # R4 size -> strength
    e, loo_src, loo_sha = load_loo_errors()
    sigma = st.stdev(e)
    df = len(e) - 1
    sig_lo = sigma * math.sqrt(df / chi2_ppf(0.975, df))
    sig_hi = sigma * math.sqrt(df / chi2_ppf(0.025, df))

    def tot(sg):
        s_tot = math.sqrt(sg ** 2 + math.log(1 + med10 ** 2))
        return s_tot, math.sqrt(math.exp(s_tot ** 2) - 1)

    s_tot, cv_tot = tot(sigma)
    r4 = {"loo_source": loo_src, "loo_sha256": loo_sha, "sigma": sigma, "sigma_q080": SIGMA_Q080,
          "sigma_matches_q080": abs(sigma - SIGMA_Q080) < 5e-5, "sigma_chi2_95": [sig_lo, sig_hi],
          "CV_strength_given_size": math.sqrt(math.exp(sigma ** 2) - 1), "sigma_tot": s_tot, "CV_tot": cv_tot}
    for label, r in (("R60", 60.0), ("R_max_min_287", rules["ii_max_min_287"])):
        n = n_levels(r, cv_tot)
        n_hi = n_levels(r, tot(sig_lo)[1])
        n_lo = n_levels(r, tot(sig_hi)[1])
        r4[label] = {"N": n, "bits": bits(n), "N_95": [n_lo, n_hi], "bits_95": [bits(n_lo), bits(n_hi)],
                     "N_log_variant": n_levels_log(r, s_tot),
                     "N_log_variant_95": [n_levels_log(r, tot(sig_hi)[0]), n_levels_log(r, tot(sig_lo)[0])]}
    out["R4"] = r4

    # R5 cortex
    rows, conns = load_dorkenwald()
    rng5 = random.Random(SEED)
    sv_all = sorted(float(r["spine_vol_um3"]) for r in rows)
    own = {"max_min": sv_all[-1] / sv_all[0], "p1_p99": percentile(sv_all, 99) / percentile(sv_all, 1)}
    r5 = {"rows": len(rows), "connections": len(conns),
          "by_size": {str(k): sum(1 for c in conns.values() if len(c) == k) for k in range(1, 6)},
          "own_range": own}
    for label, col, sel in (("a_dual_spine_vol", "spine_vol_um3", lambda c: len(c) == 2),
                            ("b_multi_spine_vol", "spine_vol_um3", lambda c: len(c) >= 2),
                            ("c_dual_cleft", "cleft_vx", lambda c: len(c) == 2),
                            ("c_multi_cleft", "cleft_vx", lambda c: len(c) >= 2)):
        xs = [pair_cv([float(r[col]) for r in c]) for c in conns.values() if sel(c)]
        m = st.median(xs)
        lo_, hi_ = bootstrap_median(xs, rng5)
        r5[label] = {"n": len(xs), "median_CV": m, **nrow(60, m), "bootstrap95": interval_row(lo_, hi_),
                     "N_own_max_min": n_levels(own["max_min"], m), "N_own_p1_p99": n_levels(own["p1_p99"], m)}
    r5["own_range_bits_dual"] = {k: bits(n_levels(v, r5["a_dual_spine_vol"]["median_CV"])) for k, v in own.items()}
    rngr = random.Random(SEED)
    rand_ctx = []
    for _ in range(NBOOT):
        a, b = rngr.sample(sv_all, 2)
        rand_ctx.append(pair_cv([a, b]))
    r5["d_random_pairs_median_CV"] = st.median(rand_ctx)
    rand_ca1 = []
    for _ in range(NBOOT):
        a, b = rngr.sample(v287, 2)
        rand_ca1.append(pair_cv([a, b]))
    r5["d_random_pairs_median_CV_CA1_287"] = st.median(rand_ca1)
    out["R5"] = r5

    # words (PROTOCOL.md, fixed in advance)
    b_lo, b_hi = r1["ten_pairs"]["bootstrap95"]["bits"]
    n_lo, n_hi = r1["ten_pairs"]["bootstrap95"]["N"]
    words = {
        "W1": "within half a bit" if (4.2 <= b_lo and b_hi <= 5.2) else f"middle of an interval {b_lo:.1f}-{b_hi:.1f} bits",
        "W2": ("range as much as pairs" if not (b_lo <= r2["ii_max_min_287"]["bits"] <= b_hi)
               else f"range moves the number by {r2['ii_max_min_287']['bits'] - r1['ten_pairs']['bits']:+.2f} bits, less than sampling"),
        "W3": "segmentation does not explain 0.083" if abs(corr - med10) < 0.005 else f"corrected CV {corr:.4f}",
        "W4": ("scan reads less" if r4["R60"]["N_95"][1] < n_lo else "overlap; no claim"),
    }
    d5 = r5["a_dual_spine_vol"]["bootstrap95"]["N"]
    words["W5"] = ("cortex higher" if d5[0] > n_hi else "cortex lower" if d5[1] < n_lo else "intervals overlap")
    out["words"] = words

    (RESULTS / "summary.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    write_table(out)
    print(json.dumps({"gate": gate, "words": words}, indent=2))


def write_table(out):
    """One flat table of the rows that the page shows."""
    rows = []
    t = out["R1"]["ten_pairs"]

    def add(row, what, r, cv, n, b, lo="", hi=""):
        rows.append([row, what, f"{r:.1f}" if r != "" else "", f"{cv:.4f}" if cv != "" else "",
                     f"{n:.1f}", f"{b:.2f}", lo, hi])

    add("gate", "ten pairs a-j, four-trial mean head volume (paper: CV 0.083, N 26.3, 4.72 bits)", 60, t["median_CV"], t["N"], t["bits"])
    bo = t["bootstrap95"]
    add("R1a", "bootstrap 95% over pairs", 60, "", t["N"], t["bits"], f"{bo['bits'][0]:.2f}", f"{bo['bits'][1]:.2f}")
    o = t["orderstat_2_9"]
    add("R1b", f"order statistics x(2)-x(9), coverage {o['coverage']:.3f}", 60, "", t["N"], t["bits"],
        f"{o['bits'][0]:.2f}", f"{o['bits'][1]:.2f}")
    o = t["orderstat_3_8"]
    add("R1b", f"order statistics x(3)-x(8), coverage {o['coverage']:.3f}", 60, "", t["N"], t["bits"],
        f"{o['bits'][0]:.2f}", f"{o['bits'][1]:.2f}")
    for k, what in (("thirteen_pairs_with_triplet", "13 pairs (with triplet k-m)"),
                    ("nine_pairs_without_sign_error_pair", "9 pairs (without the pair with a negative trial-1 volume)"),
                    ("trial_1_only", "trial 1 head volumes only"), ("trial_2_only", "trial 2 only"),
                    ("trial_3_only", "trial 3 only"), ("trial_4_only", "trial 4 only")):
        x = out["R1"][k]
        add("R1c", what, 60, x["median_CV"], x["N"], x["bits"], f"{x['bootstrap95']['bits'][0]:.2f}",
            f"{x['bootstrap95']['bits'][1]:.2f}")
    for k, what in (("i_paper_60", "range 60 (paper)"), ("ii_max_min_287", "max/min of 287 complete spines"),
                    ("iii_p1_p99_287", "1st-99th percentile of 287"), ("iv_p2.5_p97.5_287", "2.5th-97.5th percentile of 287"),
                    ("v_max_min_20_paired", "max/min of the 20 paired spines"),
                    ("vi_max_min_all_positive_incl_clipped", "max/min of all spines incl. clipped")):
        x = out["R2"][k]
        add("R2", what, x["R"], x["CV"], x["N"], x["bits"])
    for n, x in out["R2"]["vii_subsample_median_max_min"].items():
        add("R2vii", f"median max/min of {n} spines drawn from the 287", x["R"], x["CV"], x["N"], x["bits"])
    r3 = out["R3"]
    add("R3", f"pair CV minus segmentation floor F4={r3['F4']:.4f}", 60, r3["corrected_CV"], r3["corrected_N"], r3["corrected_bits"])
    r4 = out["R4"]
    for k, what in (("R60", "strength given size (Holler spread), range 60"),
                    ("R_max_min_287", "strength given size, range of 287 spines")):
        x = r4[k]
        add("R4", what, 60 if k == "R60" else out["R2"]["ii_max_min_287"]["R"], r4["CV_tot"], x["N"], x["bits"],
            f"{x['bits_95'][0]:.2f}", f"{x['bits_95'][1]:.2f}")
    r5 = out["R5"]
    for k, what in (("a_dual_spine_vol", "cortex, 160 dual connections, spine head volume"),
                    ("b_multi_spine_vol", "cortex, 189 connections with 2+ synapses"),
                    ("c_dual_cleft", "cortex, dual connections, cleft size"),
                    ("c_multi_cleft", "cortex, 2+ synapses, cleft size")):
        x = r5[k]
        add("R5", what, 60, x["median_CV"], x["N"], x["bits"], f"{x['bootstrap95']['bits'][0]:.2f}",
            f"{x['bootstrap95']['bits'][1]:.2f}")
    with (RESULTS / "rows.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "what", "range_R", "CV", "N", "bits", "bits_95_low", "bits_95_high"])
        w.writerows(rows)


if __name__ == "__main__":
    main()

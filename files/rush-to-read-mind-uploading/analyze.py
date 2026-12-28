#!/usr/bin/env python3
"""Spikes in the share of English Wikipedia views going to "Mind uploading" after listed events: the rule in README.md ("The rule").

  python3 analyze.py

Input: series.csv.gz (fetch.py), events.csv, articles.csv. Output: results.json, events_results.csv.
"""
import csv
import datetime as dt
import gzip
import io
import json
import math
import os
import random
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
D = dt.date.fromisoformat
ONE = dt.timedelta(days=1)

PRE, POST = 28, 7          # d-28..d-1 and d..d+6
THRESHOLDS = (1.5, 1.25, 2.0)
MAIN = 1.5
N_RANDOM, SEED, GAP = 1000, 182, 35
PAIR_GAP = 7               # events of different lists closer than 7 days are left out of the main comparison
DIFF_PP = 0.30             # 'distinguished' needs a difference of at least 30 percentage points

# Wikimedia counting changes and outages (README.md, "Counting changes"): single days and periods.
BREAK_POINTS = ["2015-08-03", "2015-09-15", "2015-11-19", "2020-04-29",
                "2024-05-09", "2025-03-20", "2026-06-20", "2026-10-26"]
BREAK_PERIODS = [("2015-08-10", "2015-08-12"), ("2016-04-01", "2016-05-02"), ("2016-07-20", "2016-08-16"),
                 ("2021-06-04", "2022-01-27"), ("2025-11-01", "2025-11-30")]

# Candidates we considered and left out: random dates keep at least GAP days away from them too.
# A month without a day (Fugaku, November 2025) is entered as the 15th: +-35 days cover the month.
# Pantheon on Netflix: exact days 2024-11-22 and 2025-02-21 instead of the 15th (README.md, correction 4).
REJECTED = ["2025-10-17", "2025-11-15", "2026-03-03", "2026-03-24", "2026-10-28", "2026-11-19",
            "2024-10-17", "2026-09-21", "2016-01-20",
            "2023-10-13", "2023-10-15", "2024-11-22", "2025-02-21", "2025-08-12", "2015-07-10",
            "2018-04-22", "2025-03-07", "2020-07-10", "2023-06-15", "2022-02-18", "2023-01-22"]

# Peak months already seen by the probe (README.md, "What we had seen").
KNOWN_MONTHS = {(2015, 10), (2018, 1), (2018, 3), (2020, 5), (2020, 12)}


def load_series(path=os.path.join(HERE, "series.csv.gz")):
    """-> dict date -> dict(total, a1, a1_target, a2, a3)."""
    arts = list(csv.DictReader(open(os.path.join(HERE, "articles.csv"))))
    a1 = [a["title"] for a in arts if a["code"] == "A1"]
    target = {a["code"]: a["title"] for a in arts if a["role"] == "target"}
    out = {}
    with io.TextIOWrapper(gzip.open(path, "rb")) as f:
        for r in csv.DictReader(f):
            out[D(r["date"])] = {
                "total": int(r["total"]),
                "a1": sum(int(r[t]) for t in a1),
                "a1_target": int(r[target["A1"]]),
                "a2": int(r[target["A2"]]),
                "a3": int(r[target["A3"]]),
            }
    return out


def load_events(path=os.path.join(HERE, "events.csv")):
    return [dict(r, date=D(r["date"])) for r in csv.DictReader(open(path))]


def value(day, col, normalized):
    v = day[col]
    if not normalized:
        return v
    return v / day["total"] if day["total"] else None


def ratio(series, d, col="a1", normalized=True):
    """R(d) = mean over d..d+6 / mean over d-28..d-1; None if any day is missing or the base is 0."""
    pre = [d - k * ONE for k in range(1, PRE + 1)]
    post = [d + k * ONE for k in range(POST)]
    if any(x not in series for x in pre + post):
        return None
    pre_v = [value(series[x], col, normalized) for x in pre]
    post_v = [value(series[x], col, normalized) for x in post]
    if None in pre_v or None in post_v:
        return None
    base = statistics.fmean(pre_v)
    if base == 0:
        return None
    return statistics.fmean(post_v) / base


def window(d):
    return d - PRE * ONE, d + (POST - 1) * ONE


def break_flag(d):
    lo, hi = window(d)
    if any(lo <= D(b) <= hi for b in BREAK_POINTS):
        return True
    return any(D(a) <= hi and lo <= D(b) for a, b in BREAK_PERIODS)


def overlap_ids(ev, events):
    lo, hi = window(ev["date"])
    return [e["id"] for e in events if e is not ev and lo <= e["date"] <= hi]


def cross_pairs(events):
    """ids of events that have an event of the other list closer than PAIR_GAP days."""
    out = set()
    for a in events:
        for b in events:
            if a["list"] != b["list"] and abs((a["date"] - b["date"]).days) < PAIR_GAP:
                out.add(a["id"])
    return out


def known_in_advance(d):
    lo, hi = d, d + (POST - 1) * ONE
    x = lo
    while x <= hi:
        if (x.year, x.month) in KNOWN_MONTHS:
            return True
        x += ONE
    return False


def random_dates(series, avoid, n=N_RANDOM, seed=SEED, gap=GAP):
    days = sorted(series)
    eligible = [d for d in days if ratio(series, d) is not None
                and all(abs((d - a).days) >= gap for a in avoid)]   # 'closer than 35 days' is excluded
    rng = random.Random(seed)
    return sorted(rng.sample(eligible, n)), len(eligible)


def fisher_two_sided(a, b, c, d):
    """2x2 table [[a, b], [c, d]]; two-sided p by summing tables no more likely than observed."""
    n1, n2, k = a + b, c + d, a + c
    def p(x):
        return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(n1 + n2, k)
    p0 = p(a)
    lo, hi = max(0, k - n2), min(k, n1)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= p0 * (1 + 1e-9)))


def compare(rows, base_rates, thr):
    s = [r for r in rows if r["list"] == "science" and r["R"] is not None]
    f = [r for r in rows if r["list"] == "fiction" and r["R"] is not None]
    if not s or not f:
        raise ValueError("an empty list after dropping undefined R")
    ks = sum(r["R"] >= thr for r in s)
    kf = sum(r["R"] >= thr for r in f)
    ps, pf = ks / len(s), kf / len(f)
    p0 = base_rates[thr]
    diff = pf - ps
    # exact integer test: |kf/nf - ks/ns| < 0.30  <=>  100*|kf*ns - ks*nf| < 30*nf*ns
    if 100 * abs(kf * len(s) - ks * len(f)) < round(100 * DIFF_PP) * len(s) * len(f):
        reading = "not distinguished"
    else:
        reading = "fiction more often" if diff > 0 else "science more often"
    return {"threshold": thr, "n_science": len(s), "k_science": ks, "p_science": ps,
            "n_undefined": sum(r["R"] is None for r in rows),
            "n_fiction": len(f), "k_fiction": kf, "p_fiction": pf, "diff_pp": diff,
            "reading": reading, "fisher_p": fisher_two_sided(kf, len(f) - kf, ks, len(s) - ks),
            "p0": p0,
            "median_R_science": statistics.median(r["R"] for r in s),
            "median_R_fiction": statistics.median(r["R"] for r in f)}


def run(series, events):
    pairs = cross_pairs(events)
    rows = []
    for e in events:
        d = e["date"]
        rows.append({"id": e["id"], "list": e["list"], "date": d.isoformat(), "event": e["event"],
                     "R": ratio(series, d), "R_raw": ratio(series, d, normalized=False),
                     "R_target_only": ratio(series, d, "a1_target"),
                     "R_digital_immortality": ratio(series, d, "a2"),
                     "R_connectome": ratio(series, d, "a3"),
                     "known_in_advance": known_in_advance(d), "break": break_flag(d),
                     "overlap": overlap_ids(e, events), "cross_pair": e["id"] in pairs})
    avoid = [e["date"] for e in events] + [D(x) for x in REJECTED]
    rnd, n_eligible = random_dates(series, avoid)
    rnd_R = {"a1": [ratio(series, d) for d in rnd],
             "a1_raw": [ratio(series, d, normalized=False) for d in rnd],
             "a1_target": [ratio(series, d, "a1_target") for d in rnd]}

    def base(key):
        vals = [r for r in rnd_R[key] if r is not None]
        return {t: sum(r >= t for r in vals) / len(vals) for t in THRESHOLDS}

    main_rows = [r for r in rows if not r["cross_pair"]]
    res = {"random": {"n": len(rnd), "eligible_days": n_eligible, "first": rnd[0].isoformat(),
                      "last": rnd[-1].isoformat(), "p0": base("a1"), "p0_raw": base("a1_raw"),
                      "p0_target_only": base("a1_target"),
                      "median_R": statistics.median(rnd_R["a1"]),
                      "q90_R": statistics.quantiles(rnd_R["a1"], n=10)[-1]},
           "excluded_cross_pairs": sorted(pairs)}
    res["main"] = [compare(main_rows, res["random"]["p0"], t) for t in THRESHOLDS]
    sens = {}
    sens["without_known_in_advance"] = [r for r in main_rows if not r["known_in_advance"]]
    sens["without_break"] = [r for r in main_rows if not r["break"]]
    sens["without_overlap"] = [r for r in main_rows if not r["overlap"]]
    res["sensitivity"] = {k: compare(v, res["random"]["p0"], MAIN) for k, v in sens.items()}
    raw = [dict(r, R=r["R_raw"]) for r in main_rows]
    res["sensitivity"]["raw_counts"] = compare(raw, res["random"]["p0_raw"], MAIN)
    tgt = [dict(r, R=r["R_target_only"]) for r in main_rows]
    res["sensitivity"]["target_only"] = compare(tgt, res["random"]["p0_target_only"], MAIN)
    diffs = [c["diff_pp"] for c in res["main"]] + [c["diff_pp"] for k, c in res["sensitivity"].items()
                                                   if k in ("without_known_in_advance", "without_break")]
    main_reading = res["main"][0]["reading"]
    stable = all(x > 0 for x in diffs) or all(x < 0 for x in diffs)   # a zero difference is not a sign
    res["verdict"] = main_reading if (main_reading == "not distinguished" or stable) else "unstable"
    res["data"] = {"first_day": min(series).isoformat(), "last_day": max(series).isoformat(),
                   "days": len(series)}
    return rows, res


def main():
    series = load_series()
    events = load_events()
    rows, res = run(series, events)
    with open(os.path.join(HERE, "events_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else (";".join(v) if isinstance(v, list) else v))
                        for k, v in r.items()})
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({"verdict": res["verdict"], "main": res["main"][0]}, indent=1, default=str))


if __name__ == "__main__":
    main()

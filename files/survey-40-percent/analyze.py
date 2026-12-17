"""Q-036: recount of the probability questions in the OSF data of
Zeleznikow-Johnston, Kendziorra & McKenzie (PLOS ONE 2025, doi:10.1371/journal.pone.0326920).

Usage: python3 analyze.py   (needs numpy, scipy, diptest; see requirements.txt)
Writes results/summary.json and results/distribution.csv (see PROTOCOL.md section 2).
"""
import csv
import hashlib
import json
import os

import numpy as np
from scipy.stats import norm
import diptest

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "raw", "memory_survey_data_public.csv")
DATA_SHA256 = "87f4a1597251d09029f7eea9cd92796c0aa60e1cf424e9d54507321b9b6ddd4d"
OUT = os.path.join(HERE, "results")

# Question -> unique start of its column header in the OSF file, and the value the article reports.
QUESTIONS = {
    "Q14_decode": ("Given the scenario outlined above, and assuming that the preserved brain", 41.0),
    "Q15_others_guess": ("What do you think will be the typical (median) probability estimate", None),
    "Q18_emulation_with_recordings": ("Assume we had access to detailed electrophysiological recordings", 62.0),
    "Q19_emulation_without_recordings": ("Imagine we had access to a detailed static structural map", 40.0),
}
MEDIAN_TOLERANCE = 0.5
CLIPS = [0.001, 0.005, 0.01, 0.025]
PRIMARY_CLIP = 0.005
PUBLISHED_DIP_Q14 = {"D": 0.04, "p": 0.011}
PUBLISHED_COHORT_Q14 = {"ENGRAM": 30.0, "GENERAL": 50.0}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load():
    if sha256(DATA) != DATA_SHA256:
        raise SystemExit("OSF data file does not match the pinned SHA-256")
    with open(DATA, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def column(header, prefix):
    hits = [i for i, h in enumerate(header) if h.startswith(prefix)]
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} columns start with {prefix!r}")
    return hits[0]


def values(rows, col):
    return np.array([float(r[col]) for r in rows if r[col].strip() != ""])


def r2(x):
    return round(float(x), 2)


def dip(x, clip):
    """Clip every answer into [clip, 1 - clip] before the probit (moves interior answers below clip too)."""
    z = norm.ppf(np.clip(x / 100.0, clip, 1 - clip))
    d, p = diptest.diptest(z)
    return {"D": round(float(d), 4), "p": round(float(p), 4)}


def dip_endpoints_only(x, clip):
    """Move only answers of exactly 0 and 100 to clip and 1 - clip; leave all others unchanged.
    Added after the independent review (PROTOCOL.md, deviation 5)."""
    p = x / 100.0
    p = np.where(p == 0, clip, np.where(p == 1, 1 - clip, p))
    d, pv = diptest.diptest(norm.ppf(p))
    return {"D": round(float(d), 4), "p": round(float(pv), 4)}


def describe(x):
    q1, q2, q3 = np.percentile(x, [25, 50, 75])
    return {
        "n": int(len(x)),
        "median": r2(q2),
        "q1": r2(q1),
        "q3": r2(q3),
        "mean": r2(x.mean()),
        "share_ge_50": r2(100 * (x >= 50).mean()),
        "share_gt_50": r2(100 * (x > 50).mean()),
        "share_le_10": r2(100 * (x <= 10).mean()),
        "share_ge_60": r2(100 * (x >= 60).mean()),
        "n_zero": int((x == 0).sum()),
        "n_hundred": int((x == 100).sum()),
    }


def analyze():
    header, rows = load()
    out = {"source": {"file": "memory_survey_data_public.csv", "osf": "https://osf.io/bas2u",
                      "sha256": DATA_SHA256, "rows": len(rows)},
           "questions": {}}
    dist = {}
    for key, (prefix, published) in QUESTIONS.items():
        x = values(rows, column(header, prefix))
        d = describe(x)
        if published is not None:
            d["published_median"] = published
            d["median_reproduced"] = abs(d["median"] - published) <= MEDIAN_TOLERANCE
        if key != "Q15_others_guess":
            d["dip_probit"] = {str(c): dip(x, c) for c in CLIPS}
            d["dip_probit_endpoints_only"] = {str(c): dip_endpoints_only(x, c) for c in CLIPS}
            dist[key] = np.histogram(x, bins=list(range(0, 100, 10)) + [100.0001])[0].tolist()
        out["questions"][key] = d

    q14 = out["questions"]["Q14_decode"]["dip_probit"][str(PRIMARY_CLIP)]
    out["dip_q14_reproduced"] = (round(q14["D"], 2) == PUBLISHED_DIP_Q14["D"]
                                 and abs(q14["p"] - PUBLISHED_DIP_Q14["p"]) <= 0.005)

    cohort_col = column(header, "Survey__ENGRAM")
    q14_col = column(header, QUESTIONS["Q14_decode"][0])
    q19_col = column(header, QUESTIONS["Q19_emulation_without_recordings"][0])
    out["cohorts"] = {}
    for c in ("ENGRAM", "GENERAL"):
        sub = [r for r in rows if r[cohort_col] == c]
        out["cohorts"][c] = {"rows": len(sub),
                             "Q14_median": r2(np.median(values(sub, q14_col))),
                             "Q14_published_median": PUBLISHED_COHORT_Q14[c],
                             "Q19_median": r2(np.median(values(sub, q19_col))),
                             "Q19_n": int(len(values(sub, q19_col)))}
    return out, dist


def write(out, dist):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, sort_keys=True)
        f.write("\n")
    with open(os.path.join(OUT, "distribution.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        keys = list(dist)
        w.writerow(["bin"] + keys)
        for i in range(10):
            label = f"{i * 10}-{i * 10 + 9}" if i < 9 else "90-100"
            w.writerow([label] + [dist[k][i] for k in keys])


if __name__ == "__main__":
    o, d = analyze()
    write(o, d)
    for k, v in o["questions"].items():
        print(k, "n", v["n"], "median", v["median"], "published", v.get("published_median"),
              "q1-q3", v["q1"], v["q3"], ">=50", v["share_ge_50"])
    print("dip Q14 reproduced:", o["dip_q14_reproduced"], o["questions"]["Q14_decode"]["dip_probit"][str(PRIMARY_CLIP)])
    print("cohorts:", o["cohorts"])

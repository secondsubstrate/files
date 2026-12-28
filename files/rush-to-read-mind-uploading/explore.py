#!/usr/bin/env python3
"""Exploratory, written after the count; not part of the rule in README.md: python3 explore.py -> explore.json

1) every date of the series with R >= 1.5, grouped into clusters (a gap of more than 7 days starts a new one);
2) R for candidates the lists left out or missed (one whose date we checked late, and the independent review's list);
3) the comparison repeated on the original lists plus those candidates. This breaks our own limit of twelve
   events per list and is reported only as a conditional, post-hoc check.
"""
import datetime as dt
import json
import os

import analyze as A

D = dt.date.fromisoformat
# id, list, date, what, who raised it
EXTRA = [
    ("X01", "fiction", "2024-11-22", "Pantheon season 1 on Netflix", "author, after the count"),
    ("X02", "fiction", "2025-02-21", "Pantheon season 2 on Netflix (worldwide)", "independent review"),
    ("X03", "fiction", "2025-08-12", "Alien: Earth premiere (US)", "independent review"),
    ("X04", "fiction", "2018-04-22", "Westworld season 2 premiere", "independent review"),
    ("X05", "fiction", "2019-06-05", "Black Mirror series 5 ('Rachel, Jack and Ashley Too')", "independent review"),
    ("X06", "fiction", "2023-01-20", "JUNG_E (Netflix film)", "independent review"),
    ("X07", "fiction", "2018-09-18", "Transference (game)", "independent review"),
    ("X08", "science", "2022-11-29", "preprint: 86-billion-neuron 'digital twin brain' simulation", "independent review"),
    ("X09", "science", "2023-06-27", "FlyWire whole-brain preprint", "independent review"),
    ("X10", "science", "2021-06-01", "H01 data release", "independent review"),
]
OTHER = {"S11 on 2026-09-03 (HHMI page as displayed, Cell)": "2026-09-03",
         "The Amazing Digital Circus pilot": "2023-10-13", "vitrification PNAS": "2026-03-03"}


def main():
    s = A.load_series()
    days = sorted(s)
    hits = [(d, A.ratio(s, d)) for d in days if (A.ratio(s, d) or 0) >= A.MAIN]
    clusters = []
    for d, r in hits:
        if clusters and (d - clusters[-1][-1][0]).days <= 7:
            clusters[-1].append((d, r))
        else:
            clusters.append([(d, r)])

    def rs(date):
        return {c: round(A.ratio(s, D(date), c), 4) for c in ("a1", "a1_target", "a2", "a3")}

    events = A.load_events()
    extended = events + [{"id": i, "list": l, "date": D(d), "event": w} for i, l, d, w, _ in EXTRA]
    rows, res = A.run(s, extended)
    out = {"days_with_R": sum(A.ratio(s, d) is not None for d in days),
           "clusters_R_ge_1.5": [{"first": c[0][0].isoformat(), "last": c[-1][0].isoformat(),
                                  "max_day": max(c, key=lambda x: x[1])[0].isoformat(),
                                  "max_R": round(max(r for _, r in c), 4)} for c in clusters],
           "extra_events": [{"id": i, "list": l, "date": d, "event": w, "raised_by": by, **rs(d)}
                            for i, l, d, w, by in EXTRA],
           "other_dates": {k: {"date": v, **rs(v)} for k, v in OTHER.items()},
           "extended_comparison": {"excluded_cross_pairs": res["excluded_cross_pairs"],
                                   "main": res["main"], "verdict": res["verdict"]},
           "a1_daily_2024_11_19_to_12_01": {d.isoformat(): s[d]["a1"] for d in days
                                            if D("2024-11-19") <= d <= D("2024-12-01")},
           "a1_total_views": sum(v["a1"] for v in s.values()),
           "a1_target_total_views": sum(v["a1_target"] for v in s.values())}
    json.dump(out, open(os.path.join(A.HERE, "explore.json"), "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("clusters_R_ge_1.5", "extended_comparison")}, indent=1)[:3000])


if __name__ == "__main__":
    main()

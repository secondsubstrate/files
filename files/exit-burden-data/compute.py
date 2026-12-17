#!/usr/bin/env python3
"""Q-111: ordinary least-squares slope of the published 'burden' share by year.

Usage: python3 -I compute.py TABLE_CSV [OUT_MD]
Reports, per state: number of years, first and last value, the slope over the whole
series and over the last six years of the series (percentage points per year).
No significance tests (RULE.en.md, step 4): the significance of the trend is the
conclusion of Jones, Paton and Rutaquio (2026), quoted as theirs.
"""
import csv, sys


def ols_slope(xs, ys):
    n = len(xs)
    if n < 2:
        raise ValueError("need at least two points")
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        raise ValueError("x values are all equal")
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx


def load(path):
    series = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            series.setdefault(r["state"], []).append((int(r["year"]), float(r["burden_pct"])))
    return {k: sorted(v) for k, v in series.items()}


def summarise(series, last=6):
    out = []
    for state, pts in sorted(series.items()):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        tail = pts[-last:]
        out.append({
            "state": state, "years": f"{xs[0]}-{xs[-1]}", "n_years": len(xs),
            "first": ys[0], "last": ys[-1], "max": max(ys), "max_year": xs[ys.index(max(ys))],
            "slope_all": ols_slope(xs, ys),
            "tail_years": f"{tail[0][0]}-{tail[-1][0]}",
            "slope_tail": ols_slope([p[0] for p in tail], [p[1] for p in tail]),
        })
    return out


def main():
    res = summarise(load(sys.argv[1]))
    lines = ["| State | Years | n | First | Last | Highest (year) | Slope, whole series (pp/yr) | Last six years | Slope, last six (pp/yr) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        lines.append(f"| {r['state']} | {r['years']} | {r['n_years']} | {r['first']:g}% | {r['last']:g}% | {r['max']:g}% ({r['max_year']}) | "
                     f"{r['slope_all']:+.2f} | {r['tail_years']} | {r['slope_tail']:+.2f} |")
    text = "\n".join(lines) + "\n"
    print(text, end="")
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(text)


if __name__ == "__main__":
    main()

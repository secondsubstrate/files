"""Run with Python 3 and SciPy. Input counts and source locators accompany this file."""
import csv
from pathlib import Path

from scipy.stats import beta

base = Path(__file__).resolve().parent


def interval(k, n):
    if not 0 <= k <= n or n == 0:
        raise ValueError((k, n))
    lo = beta.ppf(.025, k, n-k+1) if k else 0
    hi = beta.ppf(.975, k+1, n-k) if k < n else 1
    return [f"{100*v:.6f}" for v in (lo, hi)]


def calculate():
    with (base / "counts.csv").open() as source:
        rows = list(csv.DictReader(source))
    rates, comparisons = [], []
    totals = {}
    for row in rows:
        study, group, occasion, asked, same, doubt, changed = row.values()
        key = (study, group, occasion)
        a, x = int(asked), int(changed)
        checkbox = study == "C2" and group == "checkbox"
        c = s = None
        if study == "C2":
            c = a - x
            s = c if checkbox else 0
            r = x if checkbox else a
            assert 0 <= s <= c <= a
        else:
            r = int(same) + (int(doubt) if study == "A3" else 0) + x
        assert key not in totals and 0 < x <= r <= a
        totals[key] = a, r, x, c, s
        for measure, k, n, identity in [
            ("X/A", x, a, False),
            ("R/A", r, a, study == "C2" and not checkbox),
            ("X/R", x, r, checkbox),
            ("S_blank/C", s, c, True),
        ]:
            if n is None:
                continue
            limits = ["", ""] if identity else interval(k, n)
            rates.append([*key, measure, k, n, f"{100*k/n:.6f}", *limits,
                          "identity" if identity else "binomial"])
        comparisons.append([*key, a, r, x, a-r, f"{100*(x/r-x/a):.6f}",
                            f"{a/r:.6f}", "yes" if a >= 10*r else "no",
                            "one-sided design" if checkbox else
                            "complete coverage" if study == "C2" else "classified"])
    assert len(totals) == 12
    mail = [v for k, v in totals.items() if k[0] == "B1"]
    assert mail == [(840, 580, 27, None, None), (840, 584, 448, None, None)]
    assert sum(v[1] for v in mail) == 1164 == 1207 - 43
    assert sum(v[0]-v[1] for v in mail) == (1680-1207) + 43
    arms = [v for k, v in totals.items() if k[0] == "C2"]
    a, r, x, c, s = map(sum, zip(*arms))
    assert a == 236 + 430 and x == 2 + 4 and c == a-x and c-s == 355-2
    rates.append(["C2", "both arms", "registered at start", "S_blank/C",
                  s, c, f"{100*s/c:.6f}", *interval(s, c), "arm mixture"])
    for name, header, data in [
        ("rates", "measure k n percent low95 high95 basis", rates),
        ("comparisons", "A R X outside_R difference_pp ratio tenfold interpretation", comparisons),
    ]:
        with (base / (name + ".csv")).open("w", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(["study", "group", "occasion", *header.split()])
            writer.writerows(data)


if __name__ == "__main__":
    calculate()

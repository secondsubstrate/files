"""RULE §5 sensitivity row: leave-one-out log error of a size->strength line on open paired values other than Holler's.

Zito et al. 2009, Table S1 (sources/followup2/zito2009_tableS1.txt): nine spines with an EM PSD area and a
two-photon uncaging current (normalized within each cell). e = ln(measured / predicted by the OLS line through the
other eight); sigma = sample SD (n - 1). A prediction <= 0 has no logarithm and is reported, not dropped silently.
Also given: the same with log-log fit (ln current against ln PSD area), which never predicts <= 0.
Writes results/sensitivity.json.
"""
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "sources" / "followup2" / "zito2009_tableS1.txt"


def pairs(path=TABLE, col=5):
    out = []
    for line in path.read_text().splitlines():
        f = line.split()
        if len(f) == 9 and re.fullmatch(r"spine\d\d", f[0]) and "NA" not in f and "no" not in f:
            out.append((float(f[col]), float(f[8])))
    return out


def ols(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return my - b * mx, b


def loo(x, y):
    preds = []
    for i in range(len(x)):
        a, b = ols(x[:i] + x[i + 1:], y[:i] + y[i + 1:])
        preds.append(a + b * x[i])
    return preds


def sd(v):
    m = sum(v) / len(v)
    return math.sqrt(sum((t - m) ** 2 for t in v) / (len(v) - 1))


def spearman(x, y):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return num / math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))


def analyse(col):
    p = pairs(col=col)
    x, y = [a for a, _ in p], [b for _, b in p]
    lin = loo(x, y)
    nonpos = [i for i, v in enumerate(lin) if v <= 0]
    e_lin = [math.log(m / v) for m, v in zip(y, lin) if v > 0]
    lx, ly = [math.log(v) for v in x], [math.log(v) for v in y]
    e_log = [m - v for m, v in zip(ly, loo(lx, ly))]
    res = {"source": "Zito et al. 2009, Table S1", "n_pairs": len(p), "pairs_psd_um2_current_norm": p,
           "spearman_psd_current": round(spearman(x, y), 3),
           "linear_loo": {"n_nonpositive_predictions": len(nonpos), "sigma_log_error": round(sd(e_lin), 4) if len(e_lin) > 2 else None,
                          "n_used": len(e_lin)},
           "loglog_loo": {"sigma_log_error": round(sd(e_log), 4)}}
    return res


def main():
    res = {"primary (column 6 of the table = PSD area, by the header order)": analyse(5),
           "alternative reading (column 5 = PSD area; the reader's header line is ambiguous)": analyse(4),
           "holler_sigma_for_comparison": 0.7132,
           "caveats": ["PSD areas are printed with two decimals (0.01-0.06 µm²): rounding is a large part of their spread",
                       "currents are normalized within each of two cells",
                       "new and persistent spines in organotypic slice culture; uncaging current, not a synaptic response"]}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "sensitivity.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

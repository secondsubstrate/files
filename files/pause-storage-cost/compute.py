"""Q-106: unit conversion and yearly storage cost at our assumed archive price.

Reads table.csv (values as the sources give them), writes results.csv.
Our assumption (not a source's figure): a published cloud archive price,
USD 0.00099 per GB-month (Amazon S3 Glacier Deep Archive, page read 2026-12-12),
decimal units (1 TB = 1000 GB). Retrieval, requests, replicas and media migration
are not included.
"""
import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TB_PER = {"TB": 1.0, "PB": 1e3, "EB": 1e6, "ZB": 1e9}
ARCHIVE_USD_PER_GB_MONTH = 0.00099


def to_tb(value: str, unit: str) -> float | None:
    if not value:
        return None
    return float(value) * TB_PER[unit]


def usd_per_year(tb: float, usd_per_gb_month: float = ARCHIVE_USD_PER_GB_MONTH) -> float:
    return tb * 1000 * usd_per_gb_month * 12


def orders(a: float, b: float) -> float:
    return math.log10(b / a)


def fmt(x: float | None) -> str:
    if x is None:
        return ""
    return f"{x:.3g}"


def main(src: Path = HERE / "table.csv", out: Path = HERE / "results.csv") -> list[dict]:
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    res = []
    for r in rows:
        lo = to_tb(r["volume_low"], r["unit"])
        hi = to_tb(r["volume_high"], r["unit"])
        res.append({
            "id": r["id"],
            "kind": r["kind"],
            "volume_tb_low": fmt(lo),
            "volume_tb_high": fmt(hi),
            "our_assumption_usd_per_year_low": fmt(usd_per_year(lo)) if lo is not None else "",
            "our_assumption_usd_per_year_high": fmt(usd_per_year(hi)) if hi is not None else "",
        })
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    return res


if __name__ == "__main__":
    res = main()
    vals = [float(r["volume_tb_low"]) for r in res if r["volume_tb_low"]] + \
           [float(r["volume_tb_high"]) for r in res if r["volume_tb_high"]]
    print(f"{len(res)} rows; volumes {min(vals):.3g}-{max(vals):.3g} TB; "
          f"span {orders(min(vals), max(vals)):.1f} orders of magnitude across different kinds of stored data", file=sys.stderr)
    for r in res:
        print(r["id"], r["kind"], r["volume_tb_low"], r["volume_tb_high"],
              r["our_assumption_usd_per_year_low"], r["our_assumption_usd_per_year_high"], sep=" | ")

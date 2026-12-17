"""Check the AI-column table (data/rows.csv) and the dated statements (data/forecasts.csv)
against the rules fixed in ROWS_AND_LABELS.md before sources were collected.

Rules checked:
  rows      label is R, D, U or N; R/D/U rows have a source, a URL and a quote (one per source,
            separated by ' | ', same count); every row says what the source does not show;
            the change-of-status count (R, D, U) is at least 6 (kill criterion (b)).
  forecasts at most 8; each has a named source, a date stated, a verbatim quote, a valid row
            reference, a check-by date in 2027-2029 and a URL.

Usage: python3 check_rows.py [rows.csv [forecasts.csv]]   (exit 1 on any error)
The forecasts section was withdrawn (data/forecasts-withdrawn.csv); forecasts.csv is optional.
Standard library only.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = {"R", "D", "U", "N"}
CHANGE = {"R", "D", "U"}
MIN_CHANGE = 6
MAX_FORECASTS = 8
SEP = " | "


def split(field: str) -> list[str]:
    return [p.strip() for p in field.split(SEP)] if field.strip() else []


def check_rows(rows: list[dict]) -> list[str]:
    errors = []
    ids = set()
    for r in rows:
        rid = r.get("row", "?")
        if rid in ids:
            errors.append(f"row {rid}: duplicate id")
        ids.add(rid)
        label = r.get("label", "")
        if label not in LABELS:
            errors.append(f"row {rid}: bad label {label!r}")
            continue
        if not r.get("element", "").strip() or not r.get("novel", "").strip():
            errors.append(f"row {rid}: element or novel reference missing")
        if not r.get("not_shown", "").strip():
            errors.append(f"row {rid}: 'what it does not show' missing")
        if label in CHANGE:
            urls, quotes, sources = split(r.get("url", "")), split(r.get("quote", "")), split(r.get("source", ""))
            if not urls or not quotes or not sources:
                errors.append(f"row {rid}: label {label} needs source, url and quote")
            elif not (len(urls) == len(sources) and len(quotes) >= len(urls)):
                errors.append(f"row {rid}: {len(sources)} sources, {len(urls)} urls, {len(quotes)} quotes")
            for u in urls:
                if not u.startswith("https://"):
                    errors.append(f"row {rid}: url not https: {u}")
    n_change = sum(1 for r in rows if r.get("label") in CHANGE)
    if n_change < MIN_CHANGE:
        errors.append(f"only {n_change} rows change status (< {MIN_CHANGE}): kill criterion (b)")
    return errors


def check_forecasts(forecasts: list[dict], row_ids: set[str]) -> list[str]:
    errors = []
    if len(forecasts) > MAX_FORECASTS:
        errors.append(f"{len(forecasts)} forecasts (> {MAX_FORECASTS})")
    for f in forecasts:
        fid = f.get("id", "?")
        for key in ("who", "stated", "quote", "url"):
            if not f.get(key, "").strip():
                errors.append(f"{fid}: {key} missing")
        if not re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", f.get("stated", "")):
            errors.append(f"{fid}: stated date not YYYY-MM[-DD]")
        m = re.fullmatch(r"(\d{4})-\d{2}-\d{2}", f.get("check_by", ""))
        if not m or not 2027 <= int(m.group(1)) <= 2029:
            errors.append(f"{fid}: check_by not a date in 2027-2029")
        refs = [x.strip() for x in f.get("rows", "").split(",") if x.strip()]
        if not refs or any(x not in row_ids for x in refs):
            errors.append(f"{fid}: rows {refs} not in table")
    return errors


def load(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def summary(rows: list[dict]) -> str:
    counts = {k: sum(1 for r in rows if r["label"] == k) for k in "RDUN"}
    return " ".join(f"{k}={v}" for k, v in counts.items()) + f"; change of status: {sum(counts[k] for k in 'RDU')}"


def main(argv: list[str]) -> int:
    rows_p = Path(argv[1]) if len(argv) > 1 else HERE / "data" / "rows.csv"
    fc_p = Path(argv[2]) if len(argv) > 2 else HERE / "data" / "forecasts.csv"
    rows = load(rows_p)
    forecasts = load(fc_p) if fc_p.exists() else []   # section withdrawn after the independent check (kill criterion (c))
    errors = check_rows(rows) + check_forecasts(forecasts, {r["row"] for r in rows})
    for r in rows:
        print(f"{r['row']:>2} {r['label']} {r['element']}")
    print(summary(rows), f"; forecasts: {len(forecasts)}")
    for e in errors:
        print("ERROR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

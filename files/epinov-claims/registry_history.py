"""Registry history of NCT03643016: one row per saved version (PROTOCOL.md section 4).

Reads registry/history_v*.txt (text of the ClinicalTrials.gov "Record History" pages, one per version) and writes
results/registry_history.csv with the rows the protocol asks for: the first and the last version, and every version in
which one of the compared fields differs from the version before it. `changed` names those fields.

Usage: python3 registry_history.py
"""
import csv
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "registry_history.csv")

# (column, label on the page); the value is the next non-empty line after the label
LABELS = [
    ("record_verification", "Record Verification"),
    ("overall_status", "Overall Status"),
    ("study_start", "Study Start"),
    ("primary_completion", "Primary Completion"),
    ("study_completion", "Study Completion"),
    ("enrollment", "Enrollment"),
]
COMPARED = ["overall_status", "study_start", "primary_completion", "study_completion", "enrollment",
            "primary_outcome_measure", "primary_outcome_description", "primary_outcome_time_frame"]
COLUMNS = ["version", "submitted", "source_file"] + [c for c, _ in LABELS] + \
          ["primary_outcome_measure", "primary_outcome_description", "primary_outcome_time_frame", "changed"]


def parse_version(text):
    """Fields of one version from the text of its history page."""
    m = re.search(r"Viewing V(\d+) \((\d{4}-\d{2}-\d{2})\)", text)
    if not m:
        raise ValueError("no 'Viewing Vn (date)' line")
    body = text[m.end():]
    lines = [l.strip() for l in body.splitlines() if l.strip()]
    row = {"version": int(m.group(1)), "submitted": m.group(2)}
    for col, label in LABELS:
        i = lines.index(label)
        row[col] = lines[i + 1]
    i = lines.index("Primary Outcome Measures")
    row["primary_outcome_measure"] = lines[i + 1]
    row["primary_outcome_description"] = lines[i + 2]
    tf = re.fullmatch(r"\[Time Frame: (.*)\]", lines[i + 3])
    if not tf:
        raise ValueError("time frame line not found after the primary outcome")
    row["primary_outcome_time_frame"] = tf.group(1)
    return row


def history(paths):
    rows = []
    for p in paths:
        r = parse_version(open(p, encoding="utf-8").read())
        r["source_file"] = os.path.relpath(p, HERE)
        rows.append(r)
    rows.sort(key=lambda r: r["version"])
    prev = None
    for r in rows:
        r["changed"] = "" if prev is None else ";".join(c for c in COMPARED if r[c] != prev[c])
        prev = r
    return rows


def selected(rows):
    """First, last, and every version with a change in a compared field."""
    return [r for i, r in enumerate(rows) if i == 0 or i == len(rows) - 1 or r["changed"]]


def main():
    paths = sorted(glob.glob(os.path.join(HERE, "registry", "history_v*.txt")))
    rows = selected(history(paths))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["version"], r["submitted"], r["overall_status"], r["primary_completion"], r["enrollment"], "|", r["changed"])


if __name__ == "__main__":
    main()

"""Check every quotation of this task against the saved copy it names (PROTOCOL.md section 5, "Quotation check").

Checked:
  results/retellings.csv        `quote` and `other_statement` against `saved_copy`
  results/registry_history.csv  the three primary-outcome fields against `source_file`
  page_quotes.csv               `quote` against `saved_copy` (quotations used on the site and in the registry entry)

Before comparing, both sides are normalised: typographic quotes, apostrophes and dashes become ASCII, runs of
whitespace become one space, and spaces next to brackets and before , ; : . are dropped (Europe PMC full texts
leave such spaces where citation markers were removed). A quotation with "[…]" or "[...]" is checked part by part,
each part in order. The case of a part's first letter is forgiven (a quotation that starts mid-sentence on our
page may start with a small letter). Nothing else is forgiven.

Usage: python3 quotes.py      exit code 1 if any quotation is not found
"""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = [
    ("results/retellings.csv", "saved_copy", ["quote", "other_statement"]),
    ("results/registry_history.csv", "source_file",
     ["primary_outcome_measure", "primary_outcome_description", "primary_outcome_time_frame"]),
    ("page_quotes.csv", "saved_copy", ["quote"]),
]
CUT = re.compile(r"\s*\[(?:…|\.\.\.)\]\s*")


def norm(s):
    s = s.replace("“", '"').replace("”", '"').replace("„", '"').replace("«", '"').replace("»", '"')
    s = s.replace("‘", "'").replace("’", "'").replace("′", "'")
    s = re.sub("[‐‑‒–—―−]", "-", s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"([(\[]) ", r"\1", s)
    s = re.sub(r" ([)\],;:.])", r"\1", s)
    return s.strip()


def found(quote, text):
    """True if every part of the quotation (split at [...] cuts) occurs in the text, in order."""
    t = norm(text)
    pos = 0
    for part in CUT.split(quote):
        part = norm(part)
        if not part:
            continue
        i = t.find(part, pos)
        if i < 0:
            i = t.find(part[0].swapcase() + part[1:], pos)
        if i < 0:
            return False
        pos = i + len(part)
    return True


def check(base=HERE, tables=TABLES):
    """List of (table, row number, column, problem) for every quotation not found in its saved copy."""
    problems, n = [], 0
    cache = {}
    for table, file_col, cols in tables:
        path = os.path.join(base, table)
        if not os.path.exists(path):
            problems.append((table, 0, "", "table missing"))
            continue
        for i, row in enumerate(csv.DictReader(open(path, encoding="utf-8")), start=2):
            src = os.path.join(base, row[file_col])
            if src not in cache:
                cache[src] = open(src, encoding="utf-8", errors="replace").read() if os.path.exists(src) else None
            for c in cols:
                q = (row.get(c) or "").strip()
                if not q:
                    continue
                n += 1
                if cache[src] is None:
                    problems.append((table, i, c, f"saved copy {row[file_col]} missing"))
                elif not found(q, cache[src]):
                    problems.append((table, i, c, f"not found in {row[file_col]}: {q[:80]}"))
    return problems, n


def main():
    problems, n = check()
    for p in problems:
        print("FAIL", *p)
    print(f"{n} quotations checked, {len(problems)} not found")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

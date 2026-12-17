"""Q-052: check the ORS 692 / OAR 830 text table and the two independent readings.

Usage:
  python3 check_table.py            # verify quotes, validate both readings, print agreement, write data/table.csv
  python3 check_table.py --quotes   # verify quotes only

Exit code 1 on any error. Standard library only.
"""
import csv
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
SOURCES = HERE / "sources"
QUESTIONS = {
    "q1_covers": {"names", "general", "unclear", "silent"},
    "q2_who": {"licensed", "permission", "silent"},
    "q3_exempt": {"research", "other", "none", "silent"},
    "q4_storage": {"deadline", "conditions", "defines", "silent"},
}
READERS = ("reader_a", "reader_b")
QUOTE_FIELDS = ("covers_text", "who_text", "exempt_text", "storage_text")
COMPILATION = "oar830-compilation-2026.txt"


def norm(s):
    """Normalise quotes, dashes and whitespace so PDF/HTML text and the table compare fairly."""
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("``", '"').replace("''", '"').replace("–", "-").replace("—", "-")
    s = s.replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()


def quotes_of(row):
    out = []
    for f in QUOTE_FIELDS:
        val = row.get(f, "")
        if val.startswith("none:"):
            # A description, not a quotation; only the part inside double quotes is checked.
            out += re.findall(r'"([^"]+)"', val)
            continue
        out += [q.strip() for q in val.split(" | ") if q.strip()]
    return out


def source_text(row):
    return norm(" ".join((SOURCES / name).read_text(encoding="utf-8") for name in row["source_file"].split(";")))


def check_quotes(rows):
    errors = []
    for r in rows:
        try:
            text = source_text(r)
        except FileNotFoundError as e:
            errors.append(f"{r['id']}: missing source {e.filename}")
            continue
        for q in quotes_of(r):
            if norm(q) not in text:
                errors.append(f"{r['id']}: quote not found in {r['source_file']}: {q[:70]}...")
    return errors


def compilation_text():
    """The 2026 official compilation of OAR chapter 830, without page footers, for a second check of OAR quotes."""
    t = (SOURCES / COMPILATION).read_text(encoding="utf-8")
    t = re.sub(r"Page \d+ of \d+", " ", t)
    return norm(t)


def check_compilation(rows):
    """Every quote from an OAR row must also appear in the 2026 compilation PDF text."""
    errors = []
    comp = compilation_text()
    for r in rows:
        if not r["id"].startswith("OAR-"):
            continue
        for q in quotes_of(r):
            if norm(q) not in comp:
                errors.append(f"{r['id']}: quote not in the 2026 compilation: {q[:70]}...")
    return errors


def check_texts(rows):
    errors = []
    seen = set()
    for r in rows:
        for k in ("id", "jurisdiction", "instrument", "citation", "status", "dates", "source_file",
                  "source_url", "checked"):
            if not r.get(k, "").strip():
                errors.append(f"{r.get('id')}: empty {k}")
        if r["id"] in seen:
            errors.append(f"{r['id']}: duplicate id")
        seen.add(r["id"])
        if not r["source_url"].startswith("https://"):
            errors.append(f"{r['id']}: source_url must be https")
        try:
            date.fromisoformat(r["checked"])
        except ValueError:
            errors.append(f"{r['id']}: bad checked date")
    return errors


def check_reading(rows, reading, who):
    errors = []
    ids = {r["id"] for r in rows}
    got = {r["id"] for r in reading}
    for missing in sorted(ids - got):
        errors.append(f"{who}: no answer for {missing}")
    for extra in sorted(got - ids):
        errors.append(f"{who}: unknown id {extra}")
    for r in reading:
        for q, allowed in QUESTIONS.items():
            if r.get(q) not in allowed:
                errors.append(f"{who} {r['id']}: {q}={r.get(q)!r} not in {sorted(allowed)}")
        if not r.get("reason", "").strip():
            errors.append(f"{who} {r['id']}: empty reason")
    return errors


def agreement(rows, readings):
    """Return {(id, question): (reader_a, reader_b)} for every disagreement, and the count of answers compared."""
    by = {who: {r["id"]: r for r in rd} for who, rd in readings.items()}
    diffs = {}
    n = 0
    for r in rows:
        for q in QUESTIONS:
            a, b = by["reader_a"][r["id"]][q], by["reader_b"][r["id"]][q]
            n += 1
            if a != b:
                diffs[(r["id"], q)] = (a, b)
    return diffs, n


def merged(rows, readings, final):
    """One row per text: the agreed answer, or both answers when the readers differ (final.csv may settle it)."""
    by = {who: {r["id"]: r for r in rd} for who, rd in readings.items()}
    fin = {r["id"]: r for r in final}
    out = []
    for r in rows:
        m = {k: r[k] for k in ("id", "jurisdiction", "instrument", "citation", "status", "dates")}
        for q in QUESTIONS:
            a, b = by["reader_a"][r["id"]][q], by["reader_b"][r["id"]][q]
            settled = fin.get(r["id"], {}).get(q, "")
            m[q] = a if a == b else (settled or f"{a} / {b}")
            m[q + "_readers"] = "agree" if a == b else f"reader_a={a}; reader_b={b}"
        m["source_url"] = r["source_url"]
        m["checked"] = r["checked"]
        out.append(m)
    return out


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(argv):
    rows = load(DATA / "texts.csv")
    errors = check_texts(rows) + check_quotes(rows) + check_compilation(rows)
    if "--quotes" in argv:
        for e in errors:
            print(e)
        print(f"{len(rows)} texts, {sum(len(quotes_of(r)) for r in rows)} quotes checked")
        return 1 if errors else 0
    readings = {who: load(DATA / f"reading_{who[-1]}.csv") for who in READERS}
    for who, rd in readings.items():
        errors += check_reading(rows, rd, who)
    final_path = DATA / "final.csv"
    final = load(final_path) if final_path.exists() else []
    for e in errors:
        print(e)
    if errors:
        return 1
    diffs, n = agreement(rows, readings)
    print(f"{len(rows)} texts, {n} answers per reader, {n - len(diffs)} agree, {len(diffs)} differ")
    for (i, q), (a, b) in sorted(diffs.items()):
        print(f"  {i:22} {q:11} reader_a={a:10} reader_b={b}")
    table = merged(rows, readings, final)
    with open(DATA / "table.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

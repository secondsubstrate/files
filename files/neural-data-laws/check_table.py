"""Q-046: check the text table and the two independent readings.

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
    "q1_structure": {"yes", "no", "unclear"},
    "q2_deceased": {"yes", "no", "silent"},
    "q3_derivative": {"yes", "no", "unclear"},
    "q4_consent": {"opt-in", "opt-out", "principle", "none"},
}
READERS = ("reader_a", "reader_b")
QUOTE_FIELDS = ("neural_definition", "subject_text", "other_text")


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


def check_texts(rows):
    errors = []
    seen = set()
    for r in rows:
        for k in ("id", "jurisdiction", "instrument", "citation", "status", "dates", "source_file",
                  "source_url", "status_url", "checked"):
            if not r.get(k, "").strip():
                errors.append(f"{r.get('id')}: empty {k}")
        if r["id"] in seen:
            errors.append(f"{r['id']}: duplicate id")
        seen.add(r["id"])
        for k in ("source_url", "status_url"):
            if not r[k].startswith("https://"):
                errors.append(f"{r['id']}: {k} must be https")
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


US = ("California", "Colorado", "Connecticut", "Delaware", "Montana", "Vermont", "United States (federal)")


def definition_counts(rows):
    """The two counts of the page's summary, from the quoted definitions in texts.csv.

    defining: US texts (state laws and the federal bill) whose `neural_definition` quotes a provision saying which
    neural or neurotechnology data the text covers (not "none: ..."). Most are definitions of "neural data"; Delaware
    lists such data as a category of sensitive data, and Montana defines "neurotechnology data".
    activity_only: of those, the ones that cover such data only as generated by measuring nervous-system activity,
    that is, the provision speaks of measuring activity and adds no second route ("captured by neurotechnologies",
    as in Montana)."""
    defining = [r for r in rows if r["jurisdiction"] in US and not r["neural_definition"].startswith("none:")]
    activity_only = [r for r in defining
                     if "measur" in r["neural_definition"] and "activity" in r["neural_definition"]
                     and "captured by" not in r["neural_definition"]]
    return [r["id"] for r in defining], [r["id"] for r in activity_only]


def main(argv):
    rows = load(DATA / "texts.csv")
    errors = check_texts(rows) + check_quotes(rows)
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
    defining, activity_only = definition_counts(rows)
    print(f"US texts with a provision saying which neural data they cover: {len(defining)} ({', '.join(defining)}); "
          f"of them only data generated by measuring activity: {len(activity_only)} (all but {', '.join(sorted(set(defining) - set(activity_only)))})")
    for (i, q), (a, b) in sorted(diffs.items()):
        print(f"  {i:8} {q:14} reader_a={a:10} reader_b={b}")
    table = merged(rows, readings, final)
    with open(DATA / "table.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

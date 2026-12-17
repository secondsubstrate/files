"""Q-051: check the quotes table and the two independent readings of brain-bank consent forms.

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
# Allowed answers (READING_RULES.md).
QUESTIONS = {
    "q1_object": {"whole", "parts", "unclear"},
    "q2_signer": {"donor", "donor+nok", "nok", "representative"},
    "q3_derivative": {"yes", "no", "unclear"},
    "q4_scope": {"broad", "area", "unclear"},
    "q5_scan_model": {"yes", "no", "unclear"},
    "q6_after_death": {"donor-binds", "others-may", "nok-decides", "silent"},
    "q6_withdraw": {"yes-tissue-data", "yes-tissue", "yes-before", "no"},
    "m_images": {"yes", "no"},
    "m_digital": {"yes", "no"},
    "m_sharing": {"yes", "no"},
    "m_commercial": {"yes", "no"},
    "m_future": {"yes", "no"},
}
TOPICS = {"object", "signer", "derivative", "scope", "after_death", "withdraw",
          "images", "digital", "sharing", "commercial", "future"}
# A "yes" on a mention needs at least one quote on that topic for that form.
MENTION_TOPIC = {"m_images": "images", "m_digital": "digital", "m_sharing": "sharing",
                 "m_commercial": "commercial", "m_future": "future"}
READERS = ("reader_a", "reader_b")


def norm(s):
    """Normalise quotes, dashes and whitespace so PDF text and the table compare fairly."""
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check_forms(forms):
    errors, seen = [], set()
    for r in forms:
        for k in ("id", "bank", "country", "document", "dates", "source_file", "source_url",
                  "context_url", "downloaded", "pdf_sha256"):
            if not r.get(k, "").strip():
                errors.append(f"{r.get('id')}: empty {k}")
        if r["id"] in seen:
            errors.append(f"{r['id']}: duplicate id")
        seen.add(r["id"])
        for k in ("source_url", "context_url"):
            if not r[k].startswith("https://"):
                errors.append(f"{r['id']}: {k} must be https")
        try:
            date.fromisoformat(r["downloaded"])
        except ValueError:
            errors.append(f"{r['id']}: bad downloaded date")
        if not re.fullmatch(r"[0-9a-f]{64}", r["pdf_sha256"]):
            errors.append(f"{r['id']}: bad pdf_sha256")
    return errors


def check_quotes(forms, quotes):
    errors = []
    files = {r["id"]: r["source_file"] for r in forms}
    cache = {}
    for i, q in enumerate(quotes, 2):
        fid = q["form_id"]
        if fid not in files:
            errors.append(f"quotes.csv line {i}: unknown form {fid}")
            continue
        if q["topic"] not in TOPICS:
            errors.append(f"quotes.csv line {i}: unknown topic {q['topic']}")
        if q["part"] not in ("consent", "info"):
            errors.append(f"quotes.csv line {i}: part must be consent or info")
        if fid not in cache:
            try:
                cache[fid] = norm((SOURCES / files[fid]).read_text(encoding="utf-8"))
            except FileNotFoundError:
                errors.append(f"{fid}: missing source {files[fid]}")
                cache[fid] = ""
        if norm(q["quote"]) not in cache[fid]:
            errors.append(f"{fid} [{q['topic']}]: quote not found in {files[fid]}: {q['quote'][:70]}...")
    return errors


def check_reading(forms, quotes, reading, who):
    errors = []
    ids = {r["id"] for r in forms}
    got = {r["id"] for r in reading}
    for missing in sorted(ids - got):
        errors.append(f"{who}: no answer for {missing}")
    for extra in sorted(got - ids):
        errors.append(f"{who}: unknown id {extra}")
    topics = {(q["form_id"], q["topic"]) for q in quotes}
    for r in reading:
        for q, allowed in QUESTIONS.items():
            if r.get(q) not in allowed:
                errors.append(f"{who} {r['id']}: {q}={r.get(q)!r} not in {sorted(allowed)}")
        if not r.get("reason", "").strip():
            errors.append(f"{who} {r['id']}: empty reason")
        for m, t in MENTION_TOPIC.items():
            if r.get(m) == "yes" and (r["id"], t) not in topics:
                errors.append(f"{who} {r['id']}: {m}=yes without a '{t}' quote in quotes.csv")
        if r.get("q2_signer") == "nok" and r.get("q6_after_death") not in ("nok-decides", None):
            errors.append(f"{who} {r['id']}: q2_signer=nok requires q6_after_death=nok-decides")
    return errors


def agreement(forms, readings):
    """Return {(id, question): (reader_a, reader_b)} for every disagreement, and the count of answers compared."""
    by = {who: {r["id"]: r for r in rd} for who, rd in readings.items()}
    diffs, n = {}, 0
    for r in forms:
        for q in QUESTIONS:
            a, b = by["reader_a"][r["id"]][q], by["reader_b"][r["id"]][q]
            n += 1
            if a != b:
                diffs[(r["id"], q)] = (a, b)
    return diffs, n


def merged(forms, readings):
    """One row per form: the agreed answer, or both answers when the readers differ (not smoothed)."""
    by = {who: {r["id"]: r for r in rd} for who, rd in readings.items()}
    out = []
    for r in forms:
        m = {k: r[k] for k in ("id", "bank", "country", "document", "dates")}
        for q in QUESTIONS:
            a, b = by["reader_a"][r["id"]][q], by["reader_b"][r["id"]][q]
            m[q] = a if a == b else f"{a} / {b}"
            m[q + "_readers"] = "agree" if a == b else f"reader_a={a}; reader_b={b}"
        m["source_url"] = r["source_url"]
        m["downloaded"] = r["downloaded"]
        out.append(m)
    return out


def load_quotes():
    """reader A's quotes plus the quotes the second reader added (data/quotes_b_extra.csv), all checked."""
    quotes = load(DATA / "quotes.csv")
    extra = DATA / "quotes_b_extra.csv"
    return quotes + (load(extra) if extra.exists() else [])


def main(argv):
    forms = load(DATA / "forms.csv")
    quotes = load_quotes()
    errors = check_forms(forms) + check_quotes(forms, quotes)
    if "--quotes" in argv:
        for e in errors:
            print(e)
        print(f"{len(forms)} forms, {len(quotes)} quotes checked")
        return 1 if errors else 0
    readings = {who: load(DATA / f"reading_{who[-1]}.csv") for who in READERS}
    for who, rd in readings.items():
        errors += check_reading(forms, quotes, rd, who)
    for e in errors:
        print(e)
    if errors:
        return 1
    diffs, n = agreement(forms, readings)
    print(f"{len(forms)} forms, {len(quotes)} quotes, {n} answers per reader, {n - len(diffs)} agree, {len(diffs)} differ")
    for (i, q), (a, b) in sorted(diffs.items()):
        print(f"  {i:6} {q:15} reader_a={a:16} reader_b={b}")
    table = merged(forms, readings)
    with open(DATA / "table.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

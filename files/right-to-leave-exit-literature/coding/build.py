"""Parse coder B's answer, compute agreement, apply reconciliation, write the final table.

    python3 coding/build.py        # writes codes_b.csv, agreement.json, final_table.csv
"""
import csv, io, json, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import quotes  # noqa: E402

CODES = ["answers", "partly", "does_not_answer", "not_applicable"]
PARTS = ["P1", "P2", "P3", "P4", "P5", "S6", "S7"]
FIELDS = ["id", "bears_on", "code", "essay_quote", "essay_location", "note"]


def rd(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def parse_coder_b():
    raw = open(os.path.join(HERE, "out", "coder_b.txt"), encoding="utf-8").read()
    start = raw.index("id,bears_on")
    rows = list(csv.DictReader(io.StringIO(raw[start:].strip().strip("`"))))
    for r in rows:
        assert r["code"] in CODES, r
        assert set(r["bears_on"].split()) <= set(PARTS), r
    return [{k: r[k] for k in FIELDS} for r in rows]


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[c] * cb[c] for c in CODES) / n ** 2
    return po, (po - pe) / (1 - pe)


def main(write=True):
    coder_a, coder_b = rd("coding", "codes_a.csv"), parse_coder_b()
    ids = [r["id"] for r in coder_a]
    assert ids == [r["id"] for r in coder_b] == [f"O{i:02d}" for i in range(1, 13)]
    po, k = kappa([r["code"] for r in coder_a], [r["code"] for r in coder_b])
    sets = [(set(f["bears_on"].split()), set(c["bears_on"].split())) for f, c in zip(coder_a, coder_b)]
    jac = [len(a & b) / len(a | b) if a | b else 1.0 for a, b in sets]
    agreement = {
        "objections": len(ids),
        "code_agree": sum(f["code"] == c["code"] for f, c in zip(coder_a, coder_b)),
        "code_agreement": round(po, 3), "cohen_kappa": round(k, 3),
        "bears_on_identical": sum(a == b for a, b in sets),
        "bears_on_mean_jaccard": round(sum(jac) / len(jac), 3),
        "coder_a_counts": dict(Counter(r["code"] for r in coder_a)),
        "coder_b_counts": dict(Counter(r["code"] for r in coder_b)),
        "coder_b_quotes_not_verbatim": [r["id"] for r in coder_b if r["essay_quote"] and not quotes.found("essay", r["essay_quote"])],
    }
    rec = {r["id"]: r for r in rd("coding", "reconciliation.csv")}
    main_rows = {r["id"]: r for r in rd("objections.csv") if r["role"] == "main"}
    final = []
    for f, c in zip(coder_a, coder_b):
        if f["code"] == c["code"]:
            code, how = f["code"], "agreed"
        else:
            code, how = rec[f["id"]]["final_code"], "reconciled"
            assert code in (f["code"], c["code"]), f["id"]
        o = main_rows[f["id"]]
        final.append({"id": f["id"], "family": o["family"], "statement": o["statement"],
                      "author_of_objection": o["author_of_objection"], "source_text": o["source_text"],
                      "basis": o["basis"], "quote": o["quote"], "location": o["location"],
                      "code_coder_a": f["code"], "code_coder_b": c["code"], "final_code": code, "settled": how,
                      "bears_on_coder_a": f["bears_on"], "bears_on_coder_b": c["bears_on"],
                      "essay_quote": f["essay_quote"], "essay_location": f["essay_location"],
                      "note_coder_a": f["note"], "note_coder_b": c["note"],
                      "reconciliation": rec[f["id"]]["reason"] if how == "reconciled" else ""})
    agreement["final_counts"] = dict(Counter(r["final_code"] for r in final))
    if write:
        for name, rows in (("codes_b.csv", coder_b), ("final_table.csv", final)):
            with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        with open(os.path.join(HERE, "agreement.json"), "w", encoding="utf-8") as fh:
            json.dump(agreement, fh, indent=1, ensure_ascii=False); fh.write("\n")
    return final, agreement


def counts():
    """Objections (distinct ids) and quotations (rows with a quotation) in objections.csv."""
    rows = rd("objections.csv")
    return len({r["id"] for r in rows}), sum(bool(r["quote"].strip()) for r in rows)


if __name__ == "__main__":
    print(json.dumps(main()[1], indent=1, ensure_ascii=False))
    print("objections: %d; quotations: %d" % counts())

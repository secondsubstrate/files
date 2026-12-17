"""Build final_table.csv and results.json from the statements, coder 1's codes, the reconciliation and the correction lines.

Usage: python3 build_final.py [--check]
Final A and B start from coder 1 (coding/codes_a.csv); every row where the coders differed is settled in
coding/reconciliation.csv, whose `final` column wins; coding/review_changes.csv then applies the codes changed
after the independent review (PROTOCOL, Deviation 9). Final code: PROTOCOL §4 (differs > outdated > source_check).
"""
import csv, json, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "coding"))
from agreement import final_code  # noqa: E402

FIELDS = ["id", "section", "quote", "focus", "refs", "refs_rule", "source_check", "differs_kind", "outdated", "code",
          "detail_not_in_source", "detail", "evidence", "later_source", "notes", "correction_line", "correction_source", "registry",
          "coder1", "coder2", "before_review"]


def rows(*path):
    return list(csv.DictReader(open(os.path.join(HERE, *path), encoding="utf-8")))


def parse_final(cell):
    """'supported' | 'differs:attribution' | 'supported / na' -> (source_check, differs_kind, outdated or None)."""
    a, _, b = cell.partition(" / ")
    sc, _, kind = a.partition(":")
    return sc.strip(), kind.strip(), (b.strip() or None)


def short(r):
    return (r["source_check"] + (":" + r["differs_kind"] if r["differs_kind"] else "")) + " / " + r["outdated"]


def build():
    st = rows("statements.csv")
    f = {r["id"]: r for r in rows("coding", "codes_a.csv")}
    g = {r["id"]: r for r in rows("coding", "codes_b.csv")}
    rec = {r["id"]: r for r in rows("coding", "reconciliation.csv")}
    det = {r["id"]: r for r in rows("coding", "details.csv")}
    cor = {r["id"]: r for r in rows("coding", "corrections.csv")}
    rev = {r["id"]: r for r in rows("coding", "review_changes.csv")}
    evc = {r["id"]: r for r in rows("coding", "evidence_corrections.csv")}
    out = []
    for s in st:
        i = s["id"]
        sc, kind, od = f[i]["source_check"], f[i]["differs_kind"], f[i]["outdated"]
        if i in rec:
            sc, kind, od2 = parse_final(rec[i]["final"])
            od = od2 or od
        if i in rev:  # changes made after the independent review (PROTOCOL, Deviation 9)
            sc, kind, _ = parse_final(rev[i]["after_review"])
        detail = "yes" if det.get(i, {}).get("detail_not_in_source") == "yes" and sc == "supported" else "no"
        code = final_code(sc, od)
        if (f[i]["source_check"], f[i]["outdated"]) != (g[i]["source_check"], g[i]["outdated"]) and i not in rec:
            raise SystemExit(f"{i}: coders differ and no reconciliation row")
        if (code in ("differs", "outdated")) != (i in cor):
            raise SystemExit(f"{i}: correction line and code do not match")
        c = cor.get(i, {})
        out.append({"id": i, "section": s["section"], "quote": s["quote"], "focus": s["focus"], "refs": s["refs"],
                    "refs_rule": s["refs_rule"], "source_check": sc, "differs_kind": kind if sc == "differs" else "",
                    "outdated": od, "code": code, "detail_not_in_source": detail, "evidence": evc[i]["evidence"] if i in evc else f[i]["evidence"],
                    "later_source": f[i]["later_source"] if od == "yes" else "",
                    "detail": det[i]["what"] if i in det and sc == "supported" else "",
                    "notes": (f[i]["notes"] + (" Reconciliation: " + rec[i]["reason"] if i in rec else "")
                              + (" After review: " + rev[i]["reason"] if i in rev else "")).strip(),
                    "correction_line": c.get("correction_line", ""), "correction_source": c.get("correction_source", ""),
                    "registry": c.get("registry", ""), "coder1": short(f[i]), "coder2": short(g[i]),
                    "before_review": rev[i]["before_review"] if i in rev else ""})
    codes = Counter(r["code"] for r in out)
    agreement = json.load(open(os.path.join(HERE, "coding", "agreement.json")))
    res = {"revision": 1389689900, "candidates": len(rows("extraction", "candidates_extractor.csv")), "statements": len(out),
           "codes": dict(sorted(codes.items())),
           "differs_plus_outdated": codes["differs"] + codes["outdated"],
           "supported_with_detail_not_in_source": sum(r["code"] == "supported" and r["detail_not_in_source"] == "yes" for r in out),
           "differs": [r["id"] for r in out if r["code"] == "differs"],
           "outdated": [r["id"] for r in out if r["code"] == "outdated"],
           "unsourced": [r["id"] for r in out if r["code"] == "unsourced"],
           "uncheckable": [r["id"] for r in out if r["code"] == "uncheckable"],
           "agreement_before_reconciliation": {k: {m: agreement[k][m] for m in ("agree", "raw_agreement", "cohen_kappa")}
                                               for k in ("source_check", "outdated", "final_code")},
           "coder2_codes": agreement["final_code"]["coder_b"], "coder1_codes": agreement["final_code"]["coder_a"],
           "codes_before_review": {"differs": 3, "outdated": 3, "supported": 39, "uncheckable": 8, "unsourced": 7},
           "codes_after_review_pass_1": {"differs": 10, "outdated": 3, "supported": 32, "uncheckable": 8, "unsourced": 7},
           "changed_after_review": {p: sorted(i for i, r in rev.items() if r["pass"] == p) for p in ("1", "2")}}
    return out, res


def dump(out, res):
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader(); w.writerows(out)
    return buf.getvalue(), json.dumps(res, indent=1, ensure_ascii=False) + "\n"


def main():
    table, results = dump(*build())
    paths = {os.path.join(HERE, "final_table.csv"): table, os.path.join(HERE, "results.json"): results}
    if "--check" in sys.argv:
        bad = [p for p, t in paths.items() if not os.path.exists(p) or open(p, encoding="utf-8").read() != t]
        if bad:
            raise SystemExit("out of date: " + ", ".join(bad))
        print("up to date")
        return
    for p, t in paths.items():
        open(p, "w", encoding="utf-8").write(t)
    print(results)


if __name__ == "__main__":
    main()

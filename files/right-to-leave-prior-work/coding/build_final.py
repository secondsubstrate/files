"""Build coding/final_table.csv from the two codings, the reconciliation and quote overrides.
Agreed cells take coder A's quote (coder B's if coder A gave none); reconciled cells take the quote named in
reconciliation.csv; overrides.csv changes an agreed code after review; quote_overrides.csv replaces a quote where neither coder's passage showed the coded point."""
import csv, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda n: list(csv.DictReader(open(os.path.join(HERE, n), encoding="utf-8")))


def main():
    f = {(r["work_id"], r["q"]): r for r in rd("codes_a.csv")}
    g = {(r["work_id"], r["q"]): r for r in rd("codes_b.csv")}
    rec = {(r["work_id"], r["q"]): r for r in rd("reconciliation.csv")}
    ovr = {(r["work_id"], r["q"]): r for r in rd("quote_overrides.csv")}
    agreed_ovr = {(r["work_id"], r["q"]): r for r in rd("overrides.csv")}
    works = {r["work_id"]: r for r in rd("works.csv")}
    assert {k for k in f if f[k]["code"] != g[k]["code"]} == set(rec)
    out = []
    for k in sorted(f):
        if k in rec:
            code, basis = rec[k]["final"], "reconciled"
            src = {"coder_a": f, "coder_b": g}.get(rec[k]["quote_from"])
        else:
            code, basis = f[k]["code"], "agreed"
            src = f if f[k]["quote"] else g
        quote, loc = (src[k]["quote"], src[k]["location"]) if src else ("", "")
        if k in agreed_ovr:
            o = agreed_ovr[k]
            assert k not in rec and o["coders"] == code, k
            code, basis = o["final"], "changed after review"
            if o["quote"]:
                quote, loc = o["quote"], o["location"]
        if k in ovr:
            quote, loc = ovr[k]["quote"], ovr[k]["location"]
        if code == "silent":
            quote, loc = "", ""
        out.append(dict(work_id=k[0], title=works[k[0]]["title"], q=k[1], code=code, basis=basis,
                        quote=re.sub(r"\s+", " ", quote).strip(), location=re.sub(r"\s+", " ", loc).strip()))
    with open(os.path.join(HERE, "final_table.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(out[0]), lineterminator="\n"); w.writeheader(); w.writerows(out)
    return out


def conflicts(rows):
    """Works whose final code is `contradicts` on deletion (Q2) or on changing a mind (Q5)."""
    q2 = {r["work_id"] for r in rows if r["q"] == "Q2" and r["code"] == "contradicts"}
    q5 = {r["work_id"] for r in rows if r["q"] == "Q5" and r["code"] == "contradicts"}
    return q2, q5


if __name__ == "__main__":
    rows = main()
    print(len(rows), "cells")
    q2, q5 = conflicts(rows)
    print(f"works: {len({r['work_id'] for r in rows})}; conflict on Q2 (deletion): {len(q2)}; on Q5 (changing a mind): {len(q5)}; "
          f"in both: {len(q2 & q5)}; distinct works: {len(q2 | q5)}")

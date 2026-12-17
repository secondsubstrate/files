"""Agreement between the two coders, reconciliation, and the final table.

Reads premises.csv (extraction), added_b.csv (premises the second coder added), codes_a.csv,
codes_b.csv, reconciliation.csv and ../verification.csv. Writes agreement.json, final_table.csv and
forecasts.csv. Run: python3 coding/build_final.py
"""
import csv, json, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda *p: list(csv.DictReader(open(os.path.join(HERE, *p), encoding="utf-8")))
VERDICTS = ("confirmed", "confirmed_in_part", "source_says_otherwise", "no_source")
ORDER = {"confirmed": 0, "confirmed_in_part": 1, "source_says_otherwise": 2, "no_source": 3}


PART = {"C09-6": "that synapses play an active role in information processing (the paper's reference 17)",
        "C11-3": "that the speaker proposed this (recording of the talk)"}


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    return po, (po - pe) / (1 - pe)


def main():
    prem = rd("premises.csv")
    fab = {r["premise_id"]: r for r in rd("codes_a.csv")}
    coder_b = {r["premise_id"]: r for r in rd("codes_b.csv")}
    rec = {(r["premise_id"], r["field"]): r for r in rd("reconciliation.csv")}
    ver = {}
    for r in rd("..", "verification.csv"):
        ver.setdefault(r["premise_id"], []).append(r)
    ids = [p["premise_id"] for p in prem]

    agree = {"n_blind": len(ids)}
    for field in ("type", "checkable"):
        a, b = [fab[i][field] for i in ids], [coder_b[i][field] for i in ids]
        po, k = kappa(a, b)
        agree[field] = {"same": sum(x == y for x, y in zip(a, b)), "of": len(ids),
                        "agreement": round(po, 3), "kappa": round(k, 3)}

    rows = []
    for p in prem:
        i = p["premise_id"]
        rows.append({**p, "coder_a_type": fab[i]["type"], "coder_b_type": coder_b[i]["type"],
                     "coder_a_checkable": fab[i]["checkable"], "coder_b_checkable": coder_b[i]["checkable"],
                     "part": PART.get(i) or fab[i]["checkable_part"] or coder_b[i]["checkable_part"]})
    for a in rd("added_b.csv"):
        rows.append({"premise_id": a["premise_id"], "work_id": a["work_id"], "argument": a["argument"],
                     "side": a["side"], "quote": a["quote"], "location": a["location"], "added_by": "coder_b",
                     "coder_a_type": a["coder_a_type"], "coder_b_type": a["coder_b_type"],
                     "coder_a_checkable": a["coder_a_checkable"], "coder_b_checkable": a["coder_b_checkable"],
                     "part": a["coder_a_part"] or a["coder_b_part"]})
    agree["n_added_by_second_coder"] = len(rows) - len(prem)

    final = []
    for r in rows:
        i = r["premise_id"]
        out = dict(r)
        for field in ("type", "checkable"):
            f, g = r[f"coder_a_{field}"], r[f"coder_b_{field}"]
            if f == g:
                out[field] = f
            else:
                d = rec[(i, field)]            # every disagreement must have a decision
                assert (d["coder_a"], d["coder_b"]) == (f, g), i
                out[field] = d["final"]
        vs = ver.get(i, [])
        if out["checkable"] == "yes":
            assert vs and len({v["verdict"] for v in vs}) == 1, i
            out["verdict"] = vs[0]["verdict"]
            assert out["verdict"] in VERDICTS
            out["sources"] = " ; ".join(f'{v["source_citation"]} <{v["source_url"]}>' if v["source_url"]
                                        else v["source_citation"] for v in vs)
            out["source_quotes"] = " | ".join(v["source_quote"] for v in vs if v["source_quote"])
            out["note"] = " ".join(v["note"] for v in vs if v["note"])
        else:
            assert not vs, i
            out["verdict"] = out["sources"] = out["source_quotes"] = out["note"] = ""
            out["part"] = ""
        assert not (out["type"] == "forecast" and out["checkable"] == "yes"), i
        final.append(out)

    cols = ["premise_id", "work_id", "side", "argument", "quote", "location", "added_by", "type", "checkable",
            "part", "verdict", "sources", "source_quotes", "note",
            "coder_a_type", "coder_b_type", "coder_a_checkable", "coder_b_checkable"]
    with open(os.path.join(HERE, "final_table.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader(); w.writerows({c: r[c] for c in cols} for r in final)

    works = {w["work_id"]: w for w in rd("works.csv")}
    with open(os.path.join(HERE, "forecasts.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["premise_id", "author", "date", "side", "quote", "url"])
        for r in final:
            if r["type"] == "forecast":
                k = works[r["work_id"]]
                w.writerow([r["premise_id"], k["author"], k["date"], r["side"], r["quote"], k["url"]])

    agree["final"] = {
        "premises": len(final),
        "works": len({r["work_id"] for r in final}),
        "type": dict(Counter(r["type"] for r in final)),
        "side": dict(Counter(r["side"] for r in final)),
        "checkable": sum(r["checkable"] == "yes" for r in final),
        "verdicts": dict(Counter(r["verdict"] for r in final if r["verdict"])),
        "with_source_verdict": sum(r["verdict"] not in ("", "no_source") for r in final),
        "checkable_by_type": dict(Counter(r["type"] for r in final if r["checkable"] == "yes")),
        "verdicts_by_side": {s: dict(Counter(r["verdict"] for r in final if r["verdict"] and r["side"] == s))
                             for s in ("risk", "safety", "moot")},
    }
    json.dump(agree, open(os.path.join(HERE, "agreement.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(agree, indent=1))


if __name__ == "__main__":
    main()

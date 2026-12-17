"""Agreement between the two coders before reconciliation.

Usage: python3 coding/agreement.py  ->  coding/agreement.json, coding/disagreements.csv
Reports raw agreement and Cohen's kappa for A (source_check), B (outdated) and the final code (PROTOCOL §4).
"""
import csv, json, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))


def final_code(source_check, outdated):
    if source_check == "differs":
        return "differs"
    if outdated == "yes":
        return "outdated"
    return source_check


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return po, (1.0 if pe == 1 else (po - pe) / (1 - pe))


def load(name):
    return {r["id"]: r for r in csv.DictReader(open(os.path.join(HERE, name), encoding="utf-8"))}


def main():
    f, g = load("codes_a.csv"), load("codes_b.csv")
    ids = sorted(f)
    assert ids == sorted(g), "the two coders coded different rows"
    out = {"n": len(ids)}
    cols = {"source_check": lambda r: r["source_check"], "outdated": lambda r: r["outdated"],
            "final_code": lambda r: final_code(r["source_check"], r["outdated"])}
    for name, fn in cols.items():
        a, b = [fn(f[i]) for i in ids], [fn(g[i]) for i in ids]
        po, k = kappa(a, b)
        out[name] = {"agree": sum(x == y for x, y in zip(a, b)), "raw_agreement": round(po, 3), "cohen_kappa": round(k, 3),
                     "coder_a": dict(sorted(Counter(a).items())), "coder_b": dict(sorted(Counter(b).items()))}
    json.dump(out, open(os.path.join(HERE, "agreement.json"), "w"), indent=1)
    with open(os.path.join(HERE, "disagreements.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "coder_a_source_check", "coder_b_source_check", "coder_a_outdated", "coder_b_outdated", "coder_a_final", "coder_b_final"])
        for i in ids:
            if (f[i]["source_check"], f[i]["outdated"]) != (g[i]["source_check"], g[i]["outdated"]):
                w.writerow([i, f[i]["source_check"], g[i]["source_check"], f[i]["outdated"], g[i]["outdated"],
                            final_code(f[i]["source_check"], f[i]["outdated"]), final_code(g[i]["source_check"], g[i]["outdated"])])
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

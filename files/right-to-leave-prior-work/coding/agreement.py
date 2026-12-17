"""Agreement between the two independent codings: exact per-cell agreement and Cohen's kappa
(four codes, all work x question cells). Writes coding/agreement.json and coding/disagreements.csv."""
import csv, json, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CODES = ["same", "narrower_or_broader", "contradicts", "silent"]


def load(coder):
    return {(r["work_id"], r["q"]): r for r in csv.DictReader(open(os.path.join(HERE, f"codes_{coder[-1]}.csv")))}


def kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in CODES) / n / n
    return po, (po - pe) / (1 - pe)


def main():
    f, g = load("coder_a"), load("coder_b")
    assert f.keys() == g.keys(), set(f) ^ set(g)
    keys = sorted(f)
    pairs = [(f[k]["code"], g[k]["code"]) for k in keys]
    po, k = kappa(pairs)
    # agreement on the coarse question "does the work speak to this question at all" (silent vs not)
    po2, k2 = kappa([("silent" if a == "silent" else "same", "silent" if b == "silent" else "same") for a, b in pairs])
    out = {"cells": len(keys), "works": len({w for w, _ in keys}), "exact_agreement": round(po, 3), "cohen_kappa": round(k, 3),
           "silent_vs_not_agreement": round(po2, 3), "silent_vs_not_kappa": round(k2, 3),
           "coder_a_counts": Counter(a for a, _ in pairs), "coder_b_counts": Counter(b for _, b in pairs),
           "confusion": {f"{a}|{b}": n for (a, b), n in sorted(Counter(pairs).items())}}
    json.dump(out, open(os.path.join(HERE, "agreement.json"), "w"), indent=1)
    with open(os.path.join(HERE, "disagreements.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["work_id", "q", "coder_a", "coder_b", "coder_a_quote", "coder_b_quote", "coder_a_note", "coder_b_note"])
        for kk in keys:
            if f[kk]["code"] != g[kk]["code"]:
                w.writerow([*kk, f[kk]["code"], g[kk]["code"], f[kk]["quote"], g[kk]["quote"], f[kk]["note"], g[kk]["note"]])
    print(json.dumps(out, indent=1))


ADDED_LATER = {"C51"}      # the 22nd work, coded on 7 December 2026 after the first 21 (PROTOCOL.md)


def first_works():
    """Agreement on the works coded first, without the one added later: cells, agreeing cells, kappa on the four
    codes, and kappa on silent against any other code."""
    f, g = load("coder_a"), load("coder_b")
    keys = sorted(k for k in f if k[0] not in ADDED_LATER)
    pairs = [(f[k]["code"], g[k]["code"]) for k in keys]
    binary = [("silent" if a == "silent" else "same", "silent" if b == "silent" else "same") for a, b in pairs]
    return len(keys), sum(a == b for a, b in pairs), kappa(pairs)[1], sum(a == b for a, b in binary), kappa(binary)[1]


if __name__ == "__main__":
    main()
    n, same, k, same2, k2 = first_works()
    print(f"first {n // 5} works alone: {same} of {n} cells agree, kappa {k:.2f}; "
          f"silent against any other code: {same2} of {n}, kappa {k2:.2f}")

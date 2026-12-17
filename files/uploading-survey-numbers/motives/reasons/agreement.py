"""Q-107: agreement between coder A and coder B, reconciliation input, and counts by group.

Usage:
  python agreement.py kappa codes_A.csv codes_B.csv            -> agreement.json + disagreements.csv
  python agreement.py counts final_codes.csv KEY.csv codes_A.csv codes_B.csv -> counts.json + counts.csv
Code files: row,codes,note with codes separated by ';'. KEY.csv (row,group) stays outside the repository.
"""
import csv, json, sys

CODES = ["SELF", "CLOSE", "LEGACY", "FINITE", "RELIGION", "NOT_ME", "NO_BODY", "RISK", "UNSURE", "OTHER", "NONE"]
GROUPS = ["Yes", "No", "Not sure"]


def load(path):
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            codes = {c.strip() for c in (r["codes"] or "").split(";") if c.strip()}
            bad = codes - set(CODES)
            if bad:
                sys.exit(f"{path}: row {r['row']}: unknown codes {bad}")
            out[int(r["row"])] = codes
    return out


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else (po - pe) / (1 - pe), po


def cmd_kappa(pa, pb):
    A, B = load(pa), load(pb)
    if set(A) != set(B):
        sys.exit("row sets differ")
    rows = sorted(A)
    res, dis = {}, []
    for c in CODES:
        a = [c in A[r] for r in rows]
        b = [c in B[r] for r in rows]
        k, po = kappa(a, b)
        either = sum(x or y for x, y in zip(a, b))
        res[c] = {"n_A": sum(a), "n_B": sum(b), "agree": round(po, 3),
                  "kappa": None if either < 3 or k is None else round(k, 3),
                  "note": "too rare" if either < 3 else ""}
        dis += [(r, c, int(x), int(y)) for r, x, y in zip(rows, a, b) if x != y]
    json.dump({"rows": len(rows), "codes": res}, open("agreement.json", "w"), indent=1)
    with open("disagreements.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "code", "A", "B"])
        w.writerows(dis)
    for c, v in res.items():
        print(c, v)
    print("disagreements:", len(dis))


def tally(codes, key):
    t = {c: {g: 0 for g in GROUPS + ["All"]} for c in CODES}
    for r, cs in codes.items():
        for c in cs:
            t[c][key[r]] += 1
            t[c]["All"] += 1
    return t


def cmd_counts(pf, pk, pa, pb):
    key = {int(r["row"]): r["group"] for r in csv.DictReader(open(pk, newline=""))}
    F = load(pf)
    n = {g: sum(1 for r in F if key[r] == g) for g in GROUPS}
    n["All"] = len(F)
    out = {"n": n, "final": tally(F, key), "coder_A": tally(load(pa), key), "coder_B": tally(load(pb), key)}
    json.dump(out, open("counts.json", "w"), indent=1)
    with open("counts.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["code"] + [f"{g} (n={n[g]})" for g in GROUPS + ["All"]] + ["All, coder A", "All, coder B"])
        for c in CODES:
            w.writerow([c] + [out["final"][c][g] for g in GROUPS + ["All"]]
                       + [out["coder_A"][c]["All"], out["coder_B"][c]["All"]])
    print(open("counts.csv").read())


if __name__ == "__main__":
    {"kappa": cmd_kappa, "counts": cmd_counts}[sys.argv[1]](*sys.argv[2:])

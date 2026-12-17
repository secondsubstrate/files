"""Apply the ceiling of PROTOCOL §2: keep 60 of the extractor's candidates, section by section, in proportion.

Usage: python3 select_statements.py  ->  statements.csv
Quota per section = 60 * (candidates in section) / (all candidates), largest remainder (ties: article order);
within a section the first candidates in article order are kept. Nothing is picked by hand.
Table rows take the reference of the line that introduces the table (Deviation 1 in PROTOCOL.md).
"""
import csv, json, os, re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CEILING = 60
TABLE_SECTION = "Relevant technologies and techniques > Computational complexity"
TABLE_INTRO = "Required computational capacity strongly depends on the chosen level of simulation model scale:"


def quotas(counts, ceiling):
    total = sum(counts.values())
    if total <= ceiling:
        return dict(counts)
    exact = {s: ceiling * n / total for s, n in counts.items()}
    q = {s: int(x) for s, x in exact.items()}
    order = list(counts)  # article order
    for s in sorted(order, key=lambda s: (-(exact[s] - q[s]), order.index(s)))[:ceiling - sum(q.values())]:
        q[s] += 1
    return q


def select(rows, ceiling=CEILING):
    counts = Counter()
    for r in rows:
        counts[r["section"]] += 1
    counts = {s: counts[s] for s in dict.fromkeys(r["section"] for r in rows)}
    q, seen, out = quotas(counts, ceiling), Counter(), []
    for r in rows:
        seen[r["section"]] += 1
        if seen[r["section"]] <= q[r["section"]]:
            out.append(r)
    return out


# Deviation 2: a marker inside a parenthesis belongs to the parenthesis. Candidate 10 (the 200 Hz clause of the
# sentence whose parenthesis "(around 100 trillion [r22])" carries r22) takes the next marker of the paragraph.
OVERRIDE = {"10": (["r23"], "next")}

MARK = re.compile(r" ?\[r\d+\]")


def attached(section_text, quote):
    """Reference markers attached to a quote by PROTOCOL §3: (markers, rule). Rule: own | next | none.

    own  - markers inside the quoted span or directly after it (only punctuation in between);
    next - otherwise the first run of markers later in the same paragraph (line).
    """
    for line in section_text.split("\n"):
        plain, idx, pos = [], [], 0  # plain text without markers, with a map back to positions in `line`
        for m in MARK.finditer(line):
            plain.append(line[pos:m.start()]); idx.extend(range(pos, m.start())); pos = m.end()
        plain.append(line[pos:]); idx.extend(range(pos, len(line)))
        plain = "".join(plain)
        at = plain.find(quote)
        if at < 0:
            continue
        start, end = idx[at], idx[at + len(quote) - 1] + 1
        inside = re.findall(r"r\d+", "".join(m.group() for m in MARK.finditer(line, start, end)))
        after = re.match(r"[\s.,;:)\"”]*((?: ?\[r\d+\])+)", line[end:])
        own = inside + (re.findall(r"r\d+", after.group(1)) if after else [])
        if own:
            return list(dict.fromkeys(own)), "own"
        nxt = re.search(r"((?: ?\[r\d+\])+)", line[end:])
        if nxt:
            return re.findall(r"r\d+", nxt.group(1)), "next"
        return [], "none"
    raise ValueError("quote not found: " + quote[:60])


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "extraction", "candidates_extractor.csv"), encoding="utf-8")))
    secs = {x["section"]: x["text"] for x in json.load(open(os.path.join(HERE, "plain", "sections.json"), encoding="utf-8"))["sections"]}
    changed = 0
    for r in rows:  # references are computed from the text; the extractor's own reading is kept only for comparison
        refs, rule = attached(secs[r["section"]], r["quote"])
        given = r["refs"].split()
        if rule == "own" and given and set(given) < set(refs):
            refs = given  # one sentence listed once per fact: the extractor's narrower marker (the one beside that fact) is kept
        if r["n"] in OVERRIDE:
            refs, rule = OVERRIDE[r["n"]]
        if " ".join(refs) != r["refs"]:
            changed += 1
            print("refs differ from extractor:", r["n"], r["refs"], "->", " ".join(refs), rule)
        r["refs"], r["refs_rule"] = " ".join(refs), rule
    print(changed, "reference assignments corrected by rule")
    intro = next(r for r in rows if r["quote"] == TABLE_INTRO)
    for r in rows:  # Deviation 1: table rows and caption inherit the reference of the introducing line
        if r["section"] == TABLE_SECTION and not r["refs"] and int(r["n"]) > int(intro["n"]):
            r["refs"], r["refs_rule"] = intro["refs"], "table"
    kept = select(rows)
    fields = ["id", "candidate_n", "section", "quote", "refs", "refs_rule", "focus", "citation_needed"]
    with open(os.path.join(HERE, "statements.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for i, r in enumerate(kept, 1):
            w.writerow({"id": f"W{i:02d}", "candidate_n": r["n"], **{k: r[k] for k in fields[2:]}})
    print(len(rows), "candidates ->", len(kept), "statements")


if __name__ == "__main__":
    main()

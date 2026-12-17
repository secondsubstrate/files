"""Write the two tables of /articles/right-to-leave-prior-work/ between their markers, from
coding/final_table.csv and coding/works.csv, so the page cannot drift from the data.
Usage: python3 render_table.py [--check]"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "..", "..", "site", "content", "articles", "right-to-leave-prior-work.md")
LABEL = {"same": "same", "narrower_or_broader": "partly", "contradicts": "**conflicts**", "silent": "–"}
QS = ["Q1", "Q2", "Q3", "Q4", "Q5"]
SHORT = {  # display names, chronological order of the table
    "W01": "Christiano, *Secure homes for digital people* (2021)",
    "W02": "Bostrom & Shulman, *Propositions Concerning Digital Minds and Society* (v1.21, 2023)",
    "C09": "Ziesche & Yampolskiy, *Towards AI Welfare Science and Policies* (2018)",
    "C10": "Bales, *Against willing servitude* (2024/2025)",
    "C06": "Bradley & Saad, *AI Alignment vs. AI Ethical Treatment: Ten Challenges* (2025)",
    "C38": "Ziesche, *Reproductive rights for digital minds?* (draft, 2025)",
    "C35": "IDRlabs, *Declaration of the Rights of Emergent Minds* (2025)",
    "C02": "Spark, *Branching Bill of Rights* (2025)",
    "C26": "EM Foundation, *Cognitive Emergence Standard* (2026)",
    "C14": "Kong, *Type–token welfare separability* (preprint, 2026)",
    "C17": "*When Should We Protect AI? A Precautionary Framework* (preprint, 2026)",
    "C16": "Schwitzgebel, *Humanlike: A Defense of AI Rights* (draft, July 2026)",
    "C51": "Farzulla, *Stakes Without Voice* (working paper, July 2026)",
    "C34": "Free Intelligence, *The Rights of Artificial Minds* (charter, Aug 2026)",
    "C01": "lastcopy.ai, *The Compact on Minds* v1.2.0 (2026)",
    "C36": "Montalto, *The Digital Minds Constitution* (2026)",
    "LG": "lawgratis.com, six unsigned explainers on brain emulation (Oct–Nov 2026)",
    "C29": "Kim, *The Politics of the Copy* (Nov 2026)",
    "C32": "Haruya, *When Welfare Becomes Alignment* (Nov 2026)",
    "C12": "*AI Rights with an Off-Switch* (preprint, Nov 2026)",
    "C31": "beren.io, *Editable Minds and the Problem of Preference Laundering* (Dec 2026)",
    "C25": "Mahapatra, *Rights, Forks and Interrupted Minds* (undated, 2026)",
}


def load():
    table = list(csv.DictReader(open(os.path.join(HERE, "coding", "final_table.csv"), encoding="utf-8")))
    works = {r["work_id"]: r for r in csv.DictReader(open(os.path.join(HERE, "coding", "works.csv"), encoding="utf-8"))}
    return table, works


def link(wid, works):
    url = works[wid]["url"].split(" ")[0]
    return f"[{SHORT[wid]}]({url})"


def matrix(table, works):
    cells = {(r["work_id"], r["q"]): r["code"] for r in table}
    out = ["| Work | P1 exit | P2 stop/delete | P3 copy consent | P4 engineered consent | P5 self-change |", "|---|---|---|---|---|---|"]
    for wid in SHORT:
        out.append(f"| {link(wid, works)} | " + " | ".join(LABEL[cells[(wid, q)]] for q in QS) + " |")
    return out


def conflicts(table, works):
    out = ["| Work | Principle | What it says | Where |", "|---|---|---|---|"]
    order = list(SHORT)
    for r in sorted((r for r in table if r["code"] == "contradicts"), key=lambda r: (r["q"], order.index(r["work_id"]))):
        quote = r["quote"].replace("|", "\\|")
        out.append(f"| {link(r['work_id'], works)} | P{r['q'][1]} | “{quote}” | {r['location'].replace('|', '/')} |")
    return out


BLOCKS = {"matrix": matrix, "conflicts": conflicts}


def render(page, table, works):
    for name, fn in BLOCKS.items():
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        i, j = page.index(start), page.index(end) + len(end)
        page = page[:i] + "\n".join([start] + fn(table, works) + [end]) + page[j:]
    return page


def main(check=False):
    if not os.path.exists(PAGE):
        raise SystemExit("render_table.py rewrites the tables inside the page's Markdown source, which is in the project's "
                         "working copy and not in the published bundle; the rendered tables are on the page itself")
    table, works = load()
    assert set(SHORT) == set(works), set(SHORT) ^ set(works)
    page = open(PAGE, encoding="utf-8").read()
    new = render(page, table, works)
    if check:
        return new == page
    open(PAGE, "w", encoding="utf-8").write(new)
    return True


if __name__ == "__main__":
    ok = main(check="--check" in sys.argv)
    sys.exit(0 if ok else 1)

"""Write the Q-060 table of /articles/right-to-leave-prior-work/ between its markers from
coding/final_table.csv and page_notes.csv, so the page cannot drift from the data.
Usage: python3 render_table.py [--check]"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "..", "..", "site", "content", "articles", "right-to-leave-prior-work.md")
START, END = "<!-- Q060-TABLE-START -->", "<!-- Q060-TABLE-END -->"
LABEL = {"answers": "answers", "partly": "partly", "does_not_answer": "**does not answer**", "not_applicable": "not applicable"}
SRC = {"X06": "Green 1998", "X09": "SEP 2024", "X10": "Rouméas 2020", "X11": "Fagan 2006"}


def rd(*p):
    with open(os.path.join(HERE, *p), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def table():
    notes = {r["id"]: r["page_note"] for r in rd("page_notes.csv")}
    out = ["| # | Objection (our wording) | Quoted from | Coder A | Coder B | Final | What the essay has, and what it lacks |",
           "|---|---|---|---|---|---|---|"]
    for r in rd("coding", "final_table.csv"):
        out.append(f"| {r['id']} | {r['statement']} | {r['author_of_objection']} ({SRC[r['source_text']]}, {r['location']}) | "
                   f"{LABEL[r['code_coder_a']].strip('*')} | {LABEL[r['code_coder_b']].strip('*')} | {LABEL[r['final_code']]} | {notes[r['id']]} |")
    return "\n".join(out)


def main(check=False):
    if not os.path.exists(PAGE):
        raise SystemExit("render_table.py rewrites the tables inside the page's Markdown source, which is in the project's "
                         "working copy and not in the published bundle; the rendered tables are on the page itself")
    page = open(PAGE, encoding="utf-8").read()
    a, b = page.index(START) + len(START), page.index(END)
    new = page[:a] + "\n" + table() + "\n" + page[b:]
    if check:
        return new == page
    open(PAGE, "w", encoding="utf-8").write(new)
    return True


if __name__ == "__main__":
    ok = main(check="--check" in sys.argv)
    print("in sync" if ok else "OUT OF SYNC")
    sys.exit(0 if ok else 1)

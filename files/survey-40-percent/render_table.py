"""Write the retellings table into the page between the table markers, from retellings.csv and
final_codes.csv, so the page cannot drift from the data. Usage: python3 render_table.py [--check]"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "..", "..", "site", "content", "articles", "survey-40-percent-neuroscientists.md")
START, END = "<!-- table:start -->", "<!-- table:end -->"
LABELS = [("share_not_median", "share of scientists"), ("human_not_animal", "human"),
          ("revival_not_emulation", "revival / upload"), ("principle_or_conditions_lost", "\"in principle\" or conditions dropped"),
          ("mean_not_median", "\"average\""), ("wrong_question", "other question")]


def rows():
    codes = {r["id"]: r for r in csv.DictReader(open(os.path.join(HERE, "coding", "final_codes.csv")))}
    out = []
    table = list(csv.DictReader(open(os.path.join(HERE, "retellings", "retellings.csv"), encoding="utf-8")))
    for r in sorted(table, key=lambda r: (r["date"], r["id"])):
        c = codes[r["id"]]
        tag = "exact" if c["exact"] == "1" else "; ".join(l for k, l in LABELS if c[k] == "1")
        who = r["outlet"] + (" (quoting the first author)" if r["author_text"] == "quote" else "")
        passage = r["passage"].replace("|", "\\|")
        # Wisevoter returned HTTP 410 on 18 December 2026. Keep the address in the CSV.
        source = who if r["id"] == "C31" else f"[{who}]({r['url']})"
        out.append(f"| {r['date']} | {source} | “{passage}” | {tag} |")
    return out


def block():
    head = ["| Date | Where | What it says | Our codes |", "|---|---|---|---|"]
    return "\n".join([START] + head + rows() + [END])


def main(check=False):
    if not os.path.exists(PAGE):
        raise SystemExit("render_table.py rewrites the tables inside the page's Markdown source, which is in the project's "
                         "working copy and not in the published bundle; the rendered tables are on the page itself")
    page = open(PAGE, encoding="utf-8").read()
    i, j = page.index(START), page.index(END) + len(END)
    new = page[:i] + block() + page[j:]
    if check:
        return new == page
    with open(PAGE, "w", encoding="utf-8") as f:
        f.write(new)
    return True


if __name__ == "__main__":
    ok = main("--check" in sys.argv)
    if not ok:
        sys.exit("page table is out of date: run python3 render_table.py")

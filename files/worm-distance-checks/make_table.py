"""Q-081: write table.csv from the table of the synthesis page, so the file cannot drift from the page.

    python3 make_table.py            # writes table.csv next to this script
    python3 make_table.py --check    # exit 1 if table.csv is not what the page gives
"""
import csv, io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "..", "..", "site", "content", "articles", "worm-distance-checks.md")
COLUMNS = ["row", "question", "page", "registry", "data", "predictor", "baseline", "number",
           "what_it_shows", "what_it_does_not_show"]
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def plain(cell):
    return LINK.sub(r"\1", cell).replace("**", "").replace("*", "").strip()


def rows_of(page_text):
    lines = page_text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("| Question |"))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) != 7:
            raise ValueError(f"expected 7 cells, got {len(cells)}: {line[:80]}")
        first = cells[0]
        number = re.match(r"\*\*(\d+)\. ", first).group(1)
        question = re.match(r"\*\*\d+\. (.+?)\*\*", first).group(1)
        links = LINK.findall(first)
        page = next((u for _, u in links if u.startswith("/articles/")), "")
        registry = next((t for t, u in links if u.startswith("/registry/")), "")
        if not page:  # a second calculation on the page of the row above
            page, registry = out[-1][2], out[-1][3]
        out.append([number, question, page, registry] + [plain(c) for c in cells[1:]])
    return out


def render(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNS)
    w.writerows(rows)
    return buf.getvalue()


def main():
    with open(PAGE, encoding="utf-8") as f:
        text = render(rows_of(f.read()))
    path = os.path.join(HERE, "table.csv")
    if "--check" in sys.argv:
        with open(path, encoding="utf-8") as f:
            same = f.read() == text
        print("table.csv matches the page" if same else "table.csv differs from the page: run make_table.py")
        return 0 if same else 1
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

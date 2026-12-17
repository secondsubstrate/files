"""Q-081: mechanical check of the synthesis page against the pages it summarises and their result files.

For every row of numbers.csv:
  1. `text_on_this_page` must occur in the synthesis page;
  2. `text_on_source_page` must occur in the source page (site/content/articles/<source_page>.md);
  3. every number in `numbers_in_file` must be matched in `result_file` (site/public/files/...): some number
     there, or its absolute value, rounds to it at the number of decimals given (a share is written 0.57).
Step 3 says that a value with these digits is in the file, not that it is the right row of it: which row is
which is the job of the independent check (its records are kept in our working repository).

    python3 check_numbers.py            # exit 1 on any failure
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "..", "site")
PAGE = os.path.join(SITE, "content", "articles", "worm-distance-checks.md")
NUM = re.compile(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?")


def file_numbers(path):
    with open(path, encoding="utf-8") as f:
        return [float(m) for m in NUM.findall(f.read())]


def matches(token, values):
    decimals = len(token.split(".")[1]) if "." in token else 0
    target, tol = float(token), 0.5 * 10 ** -decimals + 1e-9
    return any(abs(abs(v) - target) <= tol for v in values)


def check(rows, page_text, read_source, numbers_of):
    problems = []
    for r in rows:
        where = f"row {r['row']} ({r['quantity']})"
        if r["text_on_this_page"] not in page_text:
            problems.append(f"{where}: not on this page: {r['text_on_this_page']!r}")
        if r["text_on_source_page"] not in read_source(r["source_page"]):
            problems.append(f"{where}: not on {r['source_page']}: {r['text_on_source_page']!r}")
        for token in r["numbers_in_file"].split():
            if not matches(token, numbers_of(r["result_file"])):
                problems.append(f"{where}: {token} not found in {r['result_file']}")
    return problems


def main():
    with open(os.path.join(HERE, "numbers.csv"), encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    cache = {}

    def read_source(slug):
        with open(os.path.join(SITE, "content", "articles", slug + ".md"), encoding="utf-8") as f:
            return f.read()

    def numbers_of(rel):
        if rel not in cache:
            cache[rel] = file_numbers(os.path.join(SITE, "public", "files", rel))
        return cache[rel]

    with open(PAGE, encoding="utf-8") as f:
        page = f.read()
    problems = check(rows, page, read_source, numbers_of)
    for p in problems:
        print("FAIL", p)
    print(f"{len(rows)} rows checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

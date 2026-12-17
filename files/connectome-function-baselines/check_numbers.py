"""Mechanical check of the summary page against the pages and registry entries it restates.

For every row of numbers.csv:
  1. `text_on_this_page` must occur in the summary page;
  2. `text_on_source` must occur in its source: an article (site/content/articles/<slug>.md) or a registry
     entry (`SS-nnnn`: its claim, notes and sources in docs/registry/claims.json).
It shows that the wording is there, not that it is the right number for the row: that is the job of the
independent check. It runs in our working copy, where the pages are Markdown files.

    python3 check_numbers.py            # exit 1 on any failure
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
PAGE = os.path.join(ROOT, "site", "content", "articles", "connectome-function-baselines.md")


def norm(s):
    return " ".join(s.replace(" ", " ").replace(" ", " ").split())


def registry_text(entry):
    parts = [entry.get("claim", ""), entry.get("notes", "")]
    parts += [s.get("supports", "") for s in entry.get("sources", [])]
    return "\n".join(parts)


def check(rows, page_text, read_source):
    problems = []
    page = norm(page_text)
    for r in rows:
        where = f"row {r['row']} ({r['quantity']})"
        if norm(r["text_on_this_page"]) not in page:
            problems.append(f"{where}: not on this page: {r['text_on_this_page']!r}")
        if norm(r["text_on_source"]) not in norm(read_source(r["source"])):
            problems.append(f"{where}: not in {r['source']}: {r['text_on_source']!r}")
    return problems


def main():
    with open(os.path.join(HERE, "numbers.csv"), encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(os.path.join(ROOT, "docs", "registry", "claims.json"), encoding="utf-8") as f:
        registry = {c["id"]: c for c in json.load(f)["claims"]}

    def read_source(src):
        if src.startswith("SS-"):
            return registry_text(registry[src])
        with open(os.path.join(ROOT, "site", "content", "articles", src + ".md"), encoding="utf-8") as f:
            return f.read()

    with open(PAGE, encoding="utf-8") as f:
        page = f.read()
    problems = check(rows, page, read_source)
    for p in problems:
        print("FAIL", p)
    print(f"{len(rows)} rows checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

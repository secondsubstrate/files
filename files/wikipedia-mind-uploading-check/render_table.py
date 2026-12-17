"""Write the tables of /articles/wikipedia-mind-uploading-check/ between their markers from final_table.csv,
so the page cannot drift from the data.  Usage: python3 render_table.py [--check]"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "..", "..", "site", "content", "articles", "wikipedia-mind-uploading-check.md")
SHORT = {  # reference marker -> short name shown on the page
    "r4": "Fan & Markram 2019", "r5": "Kay et al. 2008", "r7": "Sandberg & Bostrom 2008 (roadmap)", "r8": "Thornton et al. 2024",
    "r9": "Goertzel 2007", "r22": "Harvard Medical School news 2023", "r23": "Bostrom, *Superintelligence* (book)",
    "r24": "Carboncopies page (archived 2014)", "r25": "The Verge (Replika interview)", "r26": "Reuters 2023",
    "r28": "roadmap, p. 11", "r29": "Stanford Medicine news 2010", "r30": "Sandberg 2013", "r31": "Merkle 1989",
    "r32": "Chalmers 2014", "r33": "ATLUM project page (archived 2008)", "r34": "Nature news 2024", "r35": "Peddie et al. 2022",
    "r37": "Glover & Bowtell 2009", "r38": "Musk & Neuralink 2019", "r39": "Nature news 2024", "r40": "Reuters 2024",
    "r41": "Niebur & Erdös 1993", "r42": "Arena et al. 2010", "r43": "BBC 2007", "r44": "Blue Brain FAQ (archived 2006)",
    "r45": "BBC 2009", "r48": "MIT Technology Review 2018", "r49": "Turchin (PhilPapers)", "r77": "Eckersley & Sandberg 2013",
    "r83": "Hanson, *The Age of Em* (book)", "r84": "Miller, NYT 2015", "r85": "Shulman & Sandberg 2010", "r86": "Hanson 2009 (blog)",
    "r87": "Muehlhauser & Salamon 2012", "r88": "Salamon & Muehlhauser 2012 (workshop report)",
    "r89": "Bostrom, *Superintelligence* ch. 14 (book)",
}
LABEL = {"supported": "supported", "differs": "**source says otherwise**", "outdated": "**overtaken**", "unsourced": "no supporting reference",
         "uncheckable": "could not check"}
SECTION = {"Lead": "Lead", "Theoretical benefits and applications > Speed": "Speed"}


def cell(s):
    return s.replace("|", "/").replace("\n", " ")


def excerpt(q, n=150):
    q = cell(q)
    return q if len(q) <= n else q[:n].rsplit(" ", 1)[0] + " …"


def section(s):
    return SECTION.get(s, s.split(" > ")[-1])


def refs(r):
    if not r["refs"]:
        return "none"
    names = ", ".join(SHORT[m] for m in r["refs"].split())
    return names + {"next": " (inherited)", "table": " (the table's reference)"}.get(r["refs_rule"], "")


def full(rows):
    from collections import Counter
    dup = Counter(r["quote"] for r in rows)
    out = ["| # | Section | Statement (excerpt) | Reference attached | Result |", "|---|---|---|---|---|"]
    for r in rows:
        label = LABEL[r["code"]]
        if r["detail"]:
            label += ("; not in the source: " if r["detail_not_in_source"] == "yes" else "; ") + cell(r["detail"])
        if "|" in r["quote"]:      # a row of the article's table, cells separated by " / " here
            text = "table row: " + cell(r["quote"]).replace("/", " / ").replace("  ", " ")
        else:
            text = "“" + excerpt(r["quote"]) + "”"
        if dup[r["quote"]] > 1:    # one sentence listed once per fact: say which fact this row checks
            text += f" *(checked here: {cell(r['focus'])})*"
        out.append(f"| {r['id']} | {section(r['section'])} | {text} | {refs(r)} | {label} |")
    return out


def registry(cell_):
    return ", ".join(f"[{i}](/registry/#{i})" for i in cell_.split())


def corrections(rows, cor, kind):
    table = {r["id"]: r for r in rows}
    if kind == "difference":
        out = ["| # | The article says | The cited source says | A corrected sentence |", "|---|---|---|---|"]
    else:
        out = ["| # | The article says | Its source | What later primary sources say | A sentence that could be added |", "|---|---|---|---|---|"]
    for c in cor:
        if c["kind"] != kind:
            continue
        r = table[c["id"]]
        says = f"“{cell(r['quote'])}” ({section(r['section'])})"
        src = f"*Source: {c['correction_source']}" + (f" (registry {registry(c['registry'])})" if c["registry"] else "") + ".*"
        if kind == "difference":
            out.append(f"| {c['id']} | {says} | {c['cited_source']}. {cell(c['source_says'])} | {cell(c['correction_line'])} {src} |")
        else:
            out.append(f"| {c['id']} | {says} | {cell(c['cited_source'])} | {cell(c['source_says'])} | {cell(c['correction_line'])} {src} |")
    return out


def render(rows, cor):
    return {"FULL": full(rows), "DIFFERENCES": corrections(rows, cor, "difference"), "UPDATES": corrections(rows, cor, "update")}


def references(rows):
    """references.csv: the markers attached to the 60 statements. The article's archived links are named, not linked
    (the Internet Archive refuses our network), and links the article itself marks dead are left out."""
    refs = {r["marker"]: r for r in csv.DictReader(open(os.path.join(HERE, "plain", "refs.csv"), encoding="utf-8"))}
    read = {r["id"] for r in csv.DictReader(open(os.path.join(HERE, "sources.csv"), encoding="utf-8"))
            if os.path.exists(os.path.join(HERE, "sources", r["id"] + ".txt"))}
    used = sorted({m for r in rows for m in r["refs"].split()}, key=lambda m: int(m[1:]))
    with open(os.path.join(HERE, "references.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["marker", "short_name", "title", "doi", "link", "archived_copy_cited_by_the_article", "text_saved_by_us"])
        for m in used:
            r = refs[m]
            urls = r["urls"].split()
            live = [u for u in urls if "web.archive.org" not in u and not any(d in u for d in DEAD)]
            arch = [re.search(r"web\.archive\.org/web/(\d+)", u).group(1) for u in urls if "web.archive.org" in u]
            w.writerow([m, SHORT[m].replace("*", ""), r["title"], r["doi"], live[0] if live else "",
                        ("Internet Archive snapshot " + arch[0]) if arch else "", "yes" if m in read else "no"])


DEAD = ("fhi.ox.ac.uk", "mcb.harvard.edu/lichtman", "bluebrainproject.epfl.ch", "carboncopies.org/substrate", "scholar.google.com")


def main():
    if not os.path.exists(PAGE):
        raise SystemExit("render_table.py rewrites the tables inside the page's Markdown source, which is in the project's "
                         "working copy and not in the published bundle; the rendered tables are on the page itself")
    rows = list(csv.DictReader(open(os.path.join(HERE, "final_table.csv"), encoding="utf-8")))
    if "--check" not in sys.argv:      # a check reads; only a render rewrites references.csv
        references(rows)
    page = open(PAGE, encoding="utf-8").read()
    new = page
    cor = list(csv.DictReader(open(os.path.join(HERE, "coding", "corrections.csv"), encoding="utf-8")))
    for name, lines in render(rows, cor).items():
        pat = re.compile(r"(<!-- BEGIN %s -->\n).*?(<!-- END %s -->)" % (name, name), re.S)
        if not pat.search(new):
            raise SystemExit(f"marker {name} missing in the page")
        new = pat.sub(lambda m: m.group(1) + "\n" + "\n".join(lines) + "\n\n" + m.group(2), new)
    if "--check" in sys.argv:
        if new != page:
            raise SystemExit("page tables are out of date: run render_table.py")
        print("page tables up to date")
        return
    open(PAGE, "w", encoding="utf-8").write(new)
    print("page tables written")


if __name__ == "__main__":
    main()

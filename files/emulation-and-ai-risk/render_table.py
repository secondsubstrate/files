"""Write the tables of /articles/emulation-and-ai-risk-premises/ between their markers from
coding/final_table.csv, coding/works.csv and coding/forecasts.csv, so the page cannot drift from the data.
Usage: python3 render_table.py [--check]"""
import csv, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "..", "..", "site", "content", "articles", "emulation-and-ai-risk-premises.md")
SHORT = {  # display names, in order of publication
    "C19": ("inklesspen, *Hedging our Bets: The Case for Pursuing Whole Brain Emulation* (LessWrong)", "2010"),
    "C10": ("Salamon & Muehlhauser, *Singularity Summit 2011 Workshop Report* (MIRI)", "2012"),
    "C14": ("Mennen, *Superintelligence via whole brain emulation* (LessWrong)", "2016"),
    "C09": ("Eth, *The Technological Landscape Affecting AGI and the Importance of Nanoscale Neural Probes* (Informatica)", "2017"),
    "C05": ("Carboncopies Foundation, *Whole Brain Emulation & AI Safety*, workshop summary", "2019"),
    "H01": ("Byrnes, *Randal Koene on brain understanding before whole brain emulation* (LessWrong)", "2021"),
    "C25": ("*Digital people could make AI safer* (EA Forum)", "2022"),
    "C03": ("80,000 Hours, *Whole brain emulation* (problem profile)", "2022"),
    "C08": ("Byrnes, *Connectomics seems great from an AI x-risk perspective* (Alignment Forum)", "2023"),
    "C22": ("jacobjacob, davidad, Thiergart, Sandberg, *Does davidad's uploading moonshot work?* (LessWrong)", "2023"),
    "C32": ("Byrnes, *8 examples informing my pessimism on uploading without reverse engineering* (LessWrong)", "2023"),
    "C11": ("Foresight Institute, *2023 Whole Brain Emulation Workshop Report*", "2023"),
    "C20": ("McCluskey, *Exploring Whole Brain Emulation* (LessWrong)", "2024"),
    "C06": ("Mineault et al., *NeuroAI for AI Safety* (arXiv:2411.18526)", "2024"),
    "C23": ("Carlsmith, *Paths and waystations in AI safety* (Alignment Forum)", "2025"),
    "C13": ("Amaranth Foundation, *Towards Magnanimous AGI*", "2026"),
    "C02": ("djbinder, *Will whole brain emulation matter for the AI transition?* (LessWrong)", "2026"),
    "C01": ("TsviBT, *A case that whole brain emulation research is net-harmful by default* (LessWrong)", "2026"),
    "C04": ("aisafety.info, *What safety problems are associated with whole brain emulation?*", "undated"),
    "C17": ("aisafety.info, *Will whole brain emulation arrive before other forms of AGI?*", "undated"),
}
VERDICT = {"confirmed": "confirmed", "confirmed_in_part": "confirmed in part",
           "source_says_otherwise": "**source says otherwise**", "no_source": "not checked (no source seen)"}
VORDER = ["confirmed", "confirmed_in_part", "source_says_otherwise", "no_source"]
SIDES = ["risk", "safety", "moot"]
rd = lambda *p: list(csv.DictReader(open(os.path.join(HERE, *p), encoding="utf-8")))
esc = lambda s: s.replace("|", "\\|").replace("\n", " ")
BRIEF = {"C19": "inklesspen 2010", "C10": "2011 workshop report", "C14": "Mennen 2016", "C09": "Eth 2017",
         "C05": "Carboncopies 2019", "H01": "Byrnes 2021", "C25": "EA Forum post 2022", "C03": "80,000 Hours 2022",
         "C08": "Byrnes 2023 (connectomics)", "C22": "uploading dialogue 2023", "C32": "Byrnes 2023 (uploading)",
         "C11": "Foresight 2023", "C20": "McCluskey 2024", "C06": "Mineault et al. 2024", "C23": "Carlsmith 2025",
         "C13": "Amaranth 2026", "C02": "djbinder 2026", "C01": "TsviBT 2026", "C04": "aisafety.info (safety problems)",
         "C17": "aisafety.info (arrival)"}


def link(wid, works):
    return f"[{SHORT[wid][0]}]({works[wid]['url']})"


def tables():
    table, works = rd("coding", "final_table.csv"), {r["work_id"]: r for r in rd("coding", "works.csv")}
    assert set(SHORT) == set(works) == {r["work_id"] for r in table}
    out = {}

    w = ["| Text | Year | Premises: risk / safety / moot | Checkable |", "|---|---|---|---|"]
    for wid in SHORT:
        rows = [r for r in table if r["work_id"] == wid]
        c = Counter(r["side"] for r in rows)
        w.append(f"| {link(wid, works)} | {SHORT[wid][1]} | {c['risk']} / {c['safety']} / {c['moot']} | "
                 f"{sum(r['checkable'] == 'yes' for r in rows)} |")
    out["works"] = w

    chk = [r for r in table if r["checkable"] == "yes"]
    t = ["| Verdict | Risk | Safety | Moot | All |", "|---|---|---|---|---|"]
    for v in VORDER:
        n = [sum(r["verdict"] == v and r["side"] == s for r in chk) for s in SIDES]
        t.append(f"| {VERDICT[v].strip('*')} | " + " | ".join(map(str, n)) + f" | {sum(n)} |")
    n = [sum(r["side"] == s for r in chk) for s in SIDES]
    t.append("| **Checkable in principle** | " + " | ".join(f"**{x}**" for x in n) + f" | **{len(chk)}** |")
    seen = [r for r in chk if r["verdict"] != "no_source"]
    n = [sum(r["side"] == s for r in seen) for s in SIDES]
    t.append("| of these, checked against a source we read | " + " | ".join(map(str, n)) + f" | {len(seen)} |")
    n = [sum(r["side"] == s for r in table) for s in SIDES]
    t.append("| All premises | " + " | ".join(map(str, n)) + f" | {len(table)} |")
    out["tally"] = t

    order = list(SHORT)
    c = ["| Premise, as written | Text | Side | Verdict | Source, and what it says |", "|---|---|---|---|---|"]
    for r in sorted(chk, key=lambda r: (VORDER.index(r["verdict"]), order.index(r["work_id"]), r["premise_id"])):
        src = r["sources"].split(" ; ")
        cites = "; ".join((f"[{s[:s.rindex(' <')]}]({s[s.rindex(' <') + 2:-1]})" if s.endswith(">") else s) for s in src)
        said = f" Source: “{esc(r['source_quotes'])}”." if r["source_quotes"] else ""
        note = (" " + esc(r["note"])) if r["note"] else ""
        part = f" *(Checked: {esc(r['part'])}.)*" if r["part"] else ""
        c.append(f"| “{esc(r['quote'])}”{part} | [{BRIEF[r['work_id']]}]({works[r['work_id']]['url']}) | {r['side']} | "
                 f"{VERDICT[r['verdict']]} | {cites}.{said}{note} |")
    out["checked"] = c

    f = ["| Who, when | Side it serves | As written |", "|---|---|---|"]
    for r in sorted((r for r in table if r["type"] == "forecast"), key=lambda r: order.index(r["work_id"])):
        f.append(f"| {link(r['work_id'], works)} ({SHORT[r['work_id']][1]}) | {r['side']} | “{esc(r['quote'])}” |")
    out["forecasts"] = f
    return out


def render(text):
    for name, lines in tables().items():
        a, b = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        i, j = text.index(a) + len(a), text.index(b)
        text = text[:i] + "\n" + "\n".join(lines) + "\n" + text[j:]
    return text


if __name__ == "__main__":
    if not os.path.exists(PAGE):
        raise SystemExit("render_table.py rewrites the tables inside the page's Markdown source, which is in the project's "
                         "working copy and not in the published bundle; the rendered tables are on the page itself")
    old = open(PAGE, encoding="utf-8").read()
    new = render(old)
    if "--check" in sys.argv:
        sys.exit(0 if old == new else 1)
    open(PAGE, "w", encoding="utf-8").write(new)
    print("page updated" if old != new else "page unchanged")

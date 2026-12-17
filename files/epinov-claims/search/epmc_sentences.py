"""Print the passages that name EPINOV or NCT03643016 in the open full texts of the Europe PMC hits
(first published from 2023-06-12). Full texts are fetched to raw/ (not kept in git). Output: search/epmc_sentences.txt"""
import json, re, subprocess, os, html, sys
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "raw")
os.makedirs(RAW, exist_ok=True)
seen = {}


def ok(p):
    """A saved full text: present, not tiny, and not an HTML error page (Europe PMC answers rate limits with one)."""
    return os.path.exists(p) and os.path.getsize(p) >= 500 and not open(p, "rb").read(30).lower().lstrip().startswith(b"<!doctype html")


for f in ["epmc_nct", "epmc_epinov", "epmc_vep_trial", "epmc_vep_2024"]:
    for x in json.load(open(os.path.join(HERE, f + ".json")))["resultList"]["result"]:
        if x.get("firstPublicationDate", "") >= "2023-06-12":
            seen.setdefault(x["id"], x)
out = [f"{len(seen)} Europe PMC hits first published from 2023-06-12"]
for i, x in sorted(seen.items(), key=lambda kv: kv[1].get("firstPublicationDate", "")):
    pmc = x.get("pmcid")
    head = f"{x.get('firstPublicationDate')} {i} {pmc or '-'} | {x.get('title', '')[:110]} | {x.get('doi')}"
    if not pmc:
        out.append("NO OPEN FULL TEXT  " + head)
        continue
    p = os.path.join(RAW, pmc + ".xml")
    if not ok(p):
        subprocess.run(["curl", "-sS", "--max-time", "45", "-o", p,
                        f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML"], capture_output=True)
    if not ok(p):
        out.append("FULL TEXT NOT FETCHED  " + head)
        continue
    t = open(p, encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?s)<ref-list.*?</ref-list>", " ", t)
    t = re.sub(r"(?s)<xref[^>]*>.*?</xref>", "", t)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    ms = [m.start() for m in re.finditer(r"EPINOV|NCT03643016|Epinov", t)]
    if not ms:
        out.append("NOT NAMED IN BODY  " + head)
        continue
    out.append("\n## " + head)
    last = -999
    for m in ms:
        if m - last < 400:
            continue
        last = m
        out.append("   > " + t[max(0, m - 330):m + 300])
open(os.path.join(HERE, "epmc_sentences.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))

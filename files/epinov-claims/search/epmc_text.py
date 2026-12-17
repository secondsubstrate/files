"""Write the plain text of a Europe PMC full text (raw/<PMCID>.xml) to texts/<PMCID>.txt: python3 search/epmc_text.py PMCID ...
Reference lists and in-text citation markers are removed, as in epmc_sentences.py; the first line is the source address."""
import html, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for pmc in sys.argv[1:]:
    t = open(os.path.join(HERE, "..", "raw", pmc + ".xml"), encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?s)<ref-list.*?</ref-list>", " ", t)
    t = re.sub(r"(?s)<xref[^>]*>.*?</xref>", "", t)
    t = re.sub(r"(?i)</(p|title|td|tr|li)>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"[ \t\r\f\v\xa0]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n\n", t).strip()
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML"
    open(os.path.join(HERE, "..", "texts", pmc + ".txt"), "w").write(url + "\n\n" + t + "\n")
    print(pmc, len(t.split()))

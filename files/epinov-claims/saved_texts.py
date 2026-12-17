"""List the saved copies this task rests on, with SHA-256: python3 saved_texts.py  ->  search/saved_texts.csv

Columns: file, sha256, url, saved (date), method, download_sha256 (SHA-256 of the downloaded file for PDFs, which are
not kept in git; the text extracted from them is). Methods come from search/fetch_log.csv (newest successful fetch of
the id); copies made otherwise are described in EXTRA."""
import csv, glob, hashlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "search", "saved_texts.csv")
EXTRA = {
    "texts/EEC2024_BOOK.txt": ("2026-12-08", "curl + pdftotext, first session of this task (not in the fetch log); text of the congress's abstract book", "raw/EEC2024-AbstractBook-Condensed.pdf"),
    "registry/history_v1.html": ("2026-12-08", "browser rendering of the ClinicalTrials.gov history page, first session of this task (method not logged)", None),
    "registry/current.json": ("2026-12-08", "ClinicalTrials.gov API v2 /api/v2/studies/NCT03643016", None),
}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def fetch_methods():
    m = {}
    for r in csv.DictReader(open(os.path.join(HERE, "search", "fetch_log.csv"))):
        if r["code"] == "200" and int(r["words"] or 0) > 0:
            m[r["id"]] = (r["date"], r["method"])
    return m


def rows():
    meth = fetch_methods()
    files = sorted(glob.glob(os.path.join(HERE, "texts", "*.txt"))) + sorted(glob.glob(os.path.join(HERE, "registry", "*")))
    for p in files:
        rel = os.path.relpath(p, HERE)
        cid = os.path.splitext(os.path.basename(p))[0]
        first = open(p, encoding="utf-8", errors="replace").readline().strip()
        url = first if first.startswith("http") else ""
        dl = ""
        if rel in EXTRA or (rel.startswith("registry/history_v") and rel in [k.replace("v1", v) for k in EXTRA for v in ("v1", "v2", "v3", "v4")]):
            key = rel if rel in EXTRA else "registry/history_v1.html"
            saved, method, raw = EXTRA[key]
            if raw and os.path.exists(os.path.join(HERE, raw)):
                dl = sha(os.path.join(HERE, raw))
        elif rel.startswith("registry/history_v") and rel.endswith(".txt"):
            saved, method = "2026-12-08", "text of the .html beside it"
        elif cid.startswith("PMC"):
            saved, method = "2026-12-08", "Europe PMC REST fullTextXML, converted by search/epmc_text.py"
        elif cid in meth:
            saved, method = meth[cid]
            raw = os.path.join(HERE, "raw", cid)
            if "pdftotext" in method and os.path.exists(raw):
                dl = sha(raw)
        else:
            saved, method = "", "unknown"
        if rel == "registry/current.json":
            url = "https://clinicaltrials.gov/api/v2/studies/NCT03643016"
        if rel.startswith("registry/history_v"):
            v = rel.split("_v")[1].split(".")[0]
            url = f"https://clinicaltrials.gov/study/NCT03643016?a={v}&tab=history"
        yield {"file": rel, "sha256": sha(p), "url": url, "saved": saved, "method": method, "download_sha256": dl}


def main():
    rs = list(rows())
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "sha256", "url", "saved", "method", "download_sha256"], lineterminator="\n")
        w.writeheader()
        w.writerows(rs)
    print(len(rs), "saved copies listed in", os.path.relpath(OUT, HERE))


if __name__ == "__main__":
    main()

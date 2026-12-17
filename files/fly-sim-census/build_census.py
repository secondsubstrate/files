"""Build the Q-026 census tables from raw/sources.json and coding.py.

Outputs:
  results/census.csv      one row per included work
  results/screening.csv   every screened record with its decision
  results/summary.txt     counts
  results/census_table.md the table as shown on the page
GitHub licence/commit lookups are cached in raw/github_cache.json; run with
--refresh-github to query the API again (needs the `gh` CLI).
"""
import csv
import json
import os
import re
import subprocess
import sys
from collections import Counter

import coding

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
RES = os.path.join(HERE, "results")
WINDOW = ("2026-09-01", "2026-12-15")
CENSUS_DATE = "2026-12-06"

FIELDS = ["row_id", "title", "first_public", "first_public_record", "servers", "urls", "n_authors", "first_author",
          "claim_type", "claim_quote", "claim_source", "connectome", "model", "code", "code_status",
          "code_license", "code_commit", "data_deposit", "shuffled_control", "null_wiring", "live_fly_comparison", "real_fly_data",
          "preregistration", "prereg_stated", "peer_review", "coded_from", "note"]

# Extra records found outside the API sweeps (web search), kept here so the
# screening table is complete.
EXTRA = {
    "preprints.org:202610.1232": dict(server="preprints.org", url="https://www.preprints.org/manuscript/202610.1232",
                                      title="Flight-Testing a Fruit-Fly Connectome as an Aircraft Yaw Damper",
                                      date_first="2026-10-13", authors=["Aryawijaya, Mutaqin"], text=""),
    "ResearchSquare:10.21203/rs.3.rs-11933368/v1": dict(server="Research Square", url="https://doi.org/10.21203/rs.3.rs-11933368/v1",
        title="What a Drosophila mushroom-body connectome model can and cannot learn in a simulator: a benchmark against Q-learning and small neural networks",
        date_first="2026-12-02", authors=["Zudov, Nestor"], text="", found_by="independent check, 2026-12-07"),
    "ResearchSquare:10.21203/rs.3.rs-10982367/v1": dict(server="Research Square", url="https://doi.org/10.21203/rs.3.rs-10982367/v1",
        title="Drosophila Connectome Topology Provides No Measurable Language-Model Advantage: A Preregistered Negative Experimental P…",
        date_first="2026-09-10", authors=["(1 author)"], text="", found_by="independent check, 2026-12-07"),
    "ResearchSquare:10.21203/rs.3.rs-11441921/v1": dict(server="Research Square", url="https://doi.org/10.21203/rs.3.rs-11441921/v1",
        title="Connectome-constrained Drosophila neural control and reward-modulated plasticity in a simulated Maxwell-demon particle s…",
        date_first="2026-10-21", authors=["(1 author)"], text="", found_by="independent check, 2026-12-07"),
    "ResearchSquare:10.21203/rs.3.rs-10856254/v1": dict(server="Research Square", url="https://doi.org/10.21203/rs.3.rs-10856254/v1",
        title="How much of a nervous-system model does behaviour identify?",
        date_first="2026-09-07", authors=["(1 author)"], text="", found_by="independent check, 2026-12-07"),
    "journal:10.1038/s41586-026-11195-y": dict(server="Nature", url="https://doi.org/10.1038/s41586-026-11195-y",
                                               title="Connectome simulations identify a central pattern generator for fly walking",
                                               date_first="2026-10-28", authors=["Pugliese SM", "et al."], text=""),
}
EXTRA_DECISIONS = {
    "ResearchSquare:10.21203/rs.3.rs-10982367/v1": ("app", "connectome topology in language models (Research Square, outside the servers searched; found by the independent check)"),
    "ResearchSquare:10.21203/rs.3.rs-11441921/v1": ("app", "particle-sorting controller (Research Square, outside the servers searched; found by the independent check)"),
    "ResearchSquare:10.21203/rs.3.rs-10856254/v1": ("excluded", "same work as Zenodo 10.5281/zenodo.22120856, first public 2026-08-27, before window"),
    "preprints.org:202610.1232": ("app", "aircraft yaw damper (same work as Zenodo 10.5281/zenodo.23156035)"),
    "journal:10.1038/s41586-026-11195-y": ("excluded", "journal version of a 2025 bioRxiv preprint; first public version predates window (registry SS-0013)"),
}


def load_sources():
    with open(os.path.join(RAW, "sources.json")) as f:
        src = json.load(f)
    src.update(EXTRA)
    # First public date = earliest version in the record's Zenodo version family.
    with open(os.path.join(RAW, "zenodo_versions.json")) as f:
        fam = json.load(f)
    for k, v in src.items():
        v["date_record"] = v["date_first"]
        if k in fam:
            earliest = min(x["pub"] for x in fam[k]["versions"])
            if earliest < v["date_first"]:
                v["date_first"] = earliest
                v["earlier_version"] = next(x["doi"] for x in fam[k]["versions"] if x["pub"] == earliest)
    return src


def extra_texts():
    with open(os.path.join(RAW, "extra_texts.json")) as f:
        return json.load(f)


def norm_author(a):
    """'Asis, Daniel F' and 'Daniel F. Asis' -> 'asis d'."""
    a = a.replace(".", " ").strip()
    if "," in a:
        last, first = [x.strip() for x in a.split(",", 1)]
    else:
        parts = a.split()
        last, first = parts[-1], " ".join(parts[:-1])
    return (last + " " + (first[:1] if first else "")).lower()


def zen_index_map():
    with open(os.path.join(RAW, "zenodo_dedup.json")) as f:
        z = json.load(f)
    return {k: "Zenodo:" + h["doi"] for k, h in enumerate(z)}


GH_RE = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+)")


def github_repo(code):
    m = GH_RE.search(code or "")
    if not m:
        return None
    return m.group(1) + "/" + m.group(2).removesuffix(".git")


def github_info(repos, refresh):
    path = os.path.join(RAW, "github_cache.json")
    cache = json.load(open(path)) if os.path.exists(path) else {}
    for r in repos:
        if r in cache and not refresh:
            continue
        info = {"checked": CENSUS_DATE}
        try:
            meta = json.loads(subprocess.run(["gh", "api", f"repos/{r}"], capture_output=True, text=True, check=True).stdout)
            info["license"] = (meta.get("license") or {}).get("spdx_id") or "none"
            info["default_branch"] = meta.get("default_branch")
            c = json.loads(subprocess.run(["gh", "api", f"repos/{r}/commits/{meta['default_branch']}"],
                                          capture_output=True, text=True, check=True).stdout)
            info["commit"] = c["sha"][:12]
            info["commit_date"] = c["commit"]["committer"]["date"][:10]
        except subprocess.CalledProcessError as e:
            info["error"] = (e.stderr or "").strip().splitlines()[-1][:120] if e.stderr else "error"
        cache[r] = info
    with open(path, "w") as f:
        json.dump(cache, f, indent=1, sort_keys=True)
    return cache


def code_status(code):
    c = code.lower()
    if c.startswith(("not found", "not stated", "not checked", "not linked")):
        return "not found"
    if "public on journal publication" in c or "promised" in c or "will be made available" in c:
        return "promised"
    if c.startswith("on request"):
        return "on request"
    if c.startswith("http") or "zenodo" in c or "ancillary" in c or "accompanying package" in c:
        return "public"
    return "not found"


def flag(text, kind):
    t = text.lower()
    if t.startswith(("not stated", "none stated")):
        return "not stated"
    if kind == "prereg":
        if t.startswith("partly"):
            return "partly"
        if t.startswith("no"):
            return "no"
        return "yes"
    return "no" if t.startswith("none") else "yes"


def peer_review(row, src):
    if row.get("peer"):
        return row["peer"]
    jr = src.get("journal_ref") or ""
    if jr and jr != "NA":
        return jr
    return "preprint" if src["server"] in ("arXiv", "bioRxiv", "preprints.org") else "not peer reviewed (Zenodo record)"


def data_deposit(row, srcs):
    dois = [s["url"] for k, s in srcs if k.startswith("Zenodo:")]
    text = " ".join((s.get("comment", "") + " " + s.get("text", "")) for _, s in srcs)
    dois += sorted(set("https://doi.org/" + d for d in re.findall(r"10\.5281/zenodo\.\d+", text)))
    seen = []
    for d in dois:
        if d not in seen:
            seen.append(d)
    return "; ".join(seen) if seen else coding.NS


def build(refresh=False):
    src = load_sources()
    zmap = zen_index_map()
    decisions = {}
    for i, why in coding.ZEN_EXCLUDED.items():
        decisions[zmap[i]] = ("excluded", why)
    for i, why in coding.ZEN_APP.items():
        decisions[zmap[i]] = ("app", why)
    for k, v in coding.NONROWS.items():
        decisions[k] = v
    decisions.update(EXTRA_DECISIONS)

    rows = []
    for r in coding.ROWS:
        for k in r["keys"]:
            if k not in src:
                raise SystemExit(f"unknown source key {k}")
            if k in decisions:
                raise SystemExit(f"{k} is both a row and a non-row")
        srcs = [(k, src[k]) for k in r["keys"]]
        first = min(s["date_first"] for _, s in srcs)
        if r["keys"][0] in coding.DATE_OVERRIDES:
            first = coding.DATE_OVERRIDES[r["keys"][0]][0]
        if not WINDOW[0] <= first <= WINDOW[1]:
            raise SystemExit(f"row {r['keys'][0]} first public {first} is outside the window")
        rows.append((first, r, srcs))
    rows.sort(key=lambda t: (t[0], t[1]["keys"][0]))

    repos = sorted({g for _, r, _ in rows if (g := github_repo(r["code"]))})
    gh = github_info(repos, refresh)

    out = []
    primary_server = []
    row_of = {}
    for first, r, srcs in rows:
        rid = coding.ROW_IDS[r["keys"][0]]
        s0 = srcs[0][1]
        k_early, s_early = min(srcs, key=lambda t: t[1]["date_first"])
        early_url = ("https://doi.org/" + s_early["earlier_version"]) if s_early.get("earlier_version") else s_early["url"]
        if r["keys"][0] in coding.DATE_OVERRIDES:
            k_early, s_early = srcs[0]
            early_url = s_early["url"]
        primary_server.append(s_early["server"])
        for k, _ in srcs:
            row_of[k] = rid
        repo = github_repo(r["code"])
        info = gh.get(repo, {}) if repo else {}
        out.append(dict(
            row_id=rid, title=s0["title"], first_public=first, first_public_record=early_url,
            servers="; ".join(sorted({s["server"] for _, s in srcs})),
            urls="; ".join(s["url"] for _, s in srcs),
            n_authors=len(s0["authors"]), first_author=s0["authors"][0],
            claim_type=r["claim_type"], claim_quote=r["claim"], claim_source=r.get("claim_source", "abstract/description"),
            connectome=r["connectome"], model=r["model"], code=r["code"], code_status=code_status(r["code"]),
            code_license=coding.LICENSE_OVERRIDES.get(r["keys"][0], info.get("license", "") if repo else ""),
            code_commit=(info.get("commit", "") + (" (" + info.get("commit_date", "") + ")" if info.get("commit") else "")) if repo else "",
            data_deposit=data_deposit(r, srcs), shuffled_control=r["shuffled"],
            null_wiring=coding.FLAG_OVERRIDES.get(r["keys"][0], {}).get("null", flag(r["shuffled"], "null")),
            live_fly_comparison=r["live_fly"],
            real_fly_data=coding.FLAG_OVERRIDES.get(r["keys"][0], {}).get("live", flag(r["live_fly"], "live")),
            preregistration=r["prereg"],
            prereg_stated=coding.FLAG_OVERRIDES.get(r["keys"][0], {}).get("prereg", flag(r["prereg"], "prereg")), peer_review=peer_review(r, s0), coded_from=r["coded_from"],
            note="; ".join(x for x in [r.get("note", ""), coding.DATE_OVERRIDES.get(r["keys"][0], ("", ""))[1]] if x),
        ))

    missing = [k for k in src if k not in row_of and k not in decisions]
    if missing:
        raise SystemExit("unscreened records: " + ", ".join(missing))

    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, "census.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(out)

    scr = []
    for k, s in sorted(src.items(), key=lambda kv: (kv[1]["date_first"] or "", kv[0])):
        if k in row_of:
            dec, why = "row", row_of[k]
        else:
            dec, why = decisions[k]
        in_window = WINDOW[0] <= (s["date_first"] or "") <= WINDOW[1]
        scr.append(dict(record=k, server=s["server"], first_public=s["date_first"], date_on_record=s.get("date_record", s["date_first"]),
                        in_window=in_window, title=s["title"], decision=dec, reason_or_row=why,
                        found_by=s.get("found_by", "our search, 2026-12-06")))
    with open(os.path.join(RES, "screening.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(scr[0]))
        w.writeheader()
        w.writerows(scr)

    # same work, two records: yaw damper (preprints.org + Zenodo), Holotype (data + paper), TIMO-v2.5 (software + CDSS)
    # Denoual's two records (23627589 calls itself a supplement to 23624717) are one work too.
    n_app = sum(1 for k, (d, _) in decisions.items() if d == "app") - 4
    ct = Counter(o["claim_type"] for o in out)
    lines = [
        f"Census run {CENSUS_DATE}; window {WINDOW[0]}..{WINDOW[1]} (first public version).",
        f"Records screened: {len(src)}",
        f"Rows (works included): {len(out)}  by claim_type: " + ", ".join(f"{k} {v}" for k, v in sorted(ct.items())),
        f"Applications and demos (counted, not listed as rows): {n_app}",
        f"Excluded records: {sum(1 for d, _ in decisions.values() if d == 'excluded')}",
        "Null-wiring comparison (yes/no/not stated): " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(o['null_wiring'] for o in out).items())),
        "Comparison with real-fly data (yes/no/not stated): " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(o['real_fly_data'] for o in out).items())),
        "Both a null-wiring comparison and real-fly data: " + str(sum(1 for o in out if o['null_wiring'] == 'yes' and o['real_fly_data'] == 'yes')),
        "Neither: " + str(sum(1 for o in out if o['null_wiring'] != 'yes' and o['real_fly_data'] != 'yes')),
        "Preregistration or fixed protocol stated (yes/partly/no/not stated): " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(o['prereg_stated'] for o in out).items())),
        "Rows by code status: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(o['code_status'] for o in out).items())),
        "Rows with GitHub code we could query: " + str(sum(1 for o in out if o['code_commit'])),
        "Single-author rows: " + str(sum(1 for o in out if o['n_authors'] == 1)),
        "Distinct first authors (names normalised): " + str(len({norm_author(o['first_author']) for o in out})),
        "Most rows per first author: " + ", ".join(f"{k} {v}" for k, v in Counter(norm_author(o['first_author']) for o in out).most_common(3)),
        "Rows by server of earliest record: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(primary_server).items())),
    ]
    tbl = ["| Row | Work (first public) | Authors | Type | Null wiring | Real-fly data | Prereg. | Code |",
           "|---|---|---|---|---|---|---|---|"]
    for o in out:
        t = o["title"].replace("|", "/")
        if len(t) > 95:
            t = t[:92].rstrip() + "…"
        tbl.append(f"| {o['row_id']} | [{t}]({o['urls'].split('; ')[0]}) ([{o['first_public']}]({o['first_public_record']})) | {o['n_authors']} | "
                   f"{o['claim_type']} | {o['null_wiring']} | {o['real_fly_data']} | {o['prereg_stated']} | {o['code_status']} |")
    with open(os.path.join(RES, "census_table.md"), "w") as f:
        f.write("\n".join(tbl) + "\n")
    with open(os.path.join(RES, "summary.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return out, scr


if __name__ == "__main__":
    build(refresh="--refresh-github" in sys.argv)

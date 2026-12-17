"""Q-047 recount of the PNAS 2026 'mental uploading' item and the side-by-side with the
Zeleznikow-Johnston survey (Q-036 recount). Method: PROTOCOL.md.

Run: python3 fetch_data.py && .venv/bin/python analyze.py
Writes results/pnas_summary.json, results/pnas_distribution.csv, results/pnas_cuts.csv,
results/common_measure.csv. Needs xlrd (requirements.txt).
"""
import csv
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "raw" / "database.xls"
# Q-036 recount: research tree path, or the published copy (/files/survey-40-percent/) beside this one.
Q036 = next((p for p in (HERE.parent / "q-036-survey-40-percent" / "results" / "summary.json",
                         HERE.parent / "survey-40-percent" / "results" / "summary.json") if p.exists()),
            HERE.parent / "q-036-survey-40-percent" / "results" / "summary.json")
OUT = HERE / "results"

# The file labels items by their number in the article's Table 2 (p15, p16), not by text.
# Item texts from Table 2 (PNAS 123(29), 2026):
ITEMS = {
    "p16": "Advances in neuroscience will achieve “mental uploading,” meaning that a human’s mental activity can be transferred to a synthetic device",
    "p15": "Advances in neuroscience will allow us to read human minds by recording their brain activity",
}
PUBLISHED = {"p16": 21.85, "p15": 38.34}
TOLERANCE = 0.05  # percentage points
N_ANALYSED = 2657
CUTS = {"research_area": "D5 primary research area", "age_range": "D2 age band", "lived": "D8 world region lived longest"}
SMALL = 30


def load(path=DATA):
    import xlrd

    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    header = [sheet.cell_value(0, c) for c in range(sheet.ncols)]
    rows = [dict(zip(header, (sheet.cell_value(r, c) for c in range(sheet.ncols)))) for r in range(1, sheet.nrows)]
    return header, rows


def column(header, name):
    matches = [h for h in header if h == name]
    if len(matches) != 1:
        raise ValueError(f"column {name!r}: {len(matches)} matches")
    return name


def scale_value(v):
    """Return 0-4 as int, or None for blank (the file codes 'Prefer not to answer' as blank)."""
    if v == "" or v is None:
        return None
    x = float(v)
    if x not in (0, 1, 2, 3, 4):
        raise ValueError(f"value outside 0-4: {v!r}")
    return int(x)


def pct(a, b):
    return round(100 * a / b, 2) if b else None


def item_summary(values, n_rows):
    valid = [v for v in values if v is not None]
    counts = {k: valid.count(k) for k in range(5)}
    agree = counts[3] + counts[4]
    return {
        "n_valid": len(valid),
        "n_blank": len(values) - len(valid),
        "counts": counts,
        "share_by_point": {k: pct(counts[k], len(valid)) for k in range(5)},
        "agree_3_4": agree,
        "share_agree_valid": pct(agree, len(valid)),
        "share_agree_all_rows": pct(agree, n_rows),
        "share_disagree_0_1": pct(counts[0] + counts[1], len(valid)),
        "share_neutral_2": pct(counts[2], len(valid)),
        "mean": round(sum(valid) / len(valid), 3),
    }


def reproduced(summary, published):
    """Which denominators give the published share within tolerance."""
    out = {}
    for key in ("share_agree_valid", "share_agree_all_rows"):
        out[key] = abs(summary[key] - published) <= TOLERANCE + 1e-9
    return out


def cuts(rows, item):
    table = []
    for var, label in CUTS.items():
        groups = {}
        for r in rows:
            g = r[var] if r[var] != "" else "(blank)"
            v = scale_value(r[item])
            if v is None:
                continue
            groups.setdefault(g, []).append(v)
        for g, vals in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            agree = sum(1 for v in vals if v >= 3)
            table.append({
                "variable": var, "label": label, "level": g, "n": len(vals),
                "agree_3_4": agree, "share_agree": pct(agree, len(vals)),
                "small": "yes" if len(vals) < SMALL else "",
            })
    return table


def common_measure(pnas_share, pnas_n, q036_path=Q036):
    q = json.loads(pathlib.Path(q036_path).read_text())["questions"]
    rows = [{
        "survey": "PNAS 2026 (Navarro-Peña et al.)", "question": "Q16 mental uploading will be achieved (human)",
        "published_number": "21.85% agree (3-4 on 0-4 scale)", "n": pnas_n,
        "common_measure": "share answering 3 or 4", "value": pnas_share, "value_alt": "",
    }]
    labels = {
        "Q14_decode": ("Q14 decode some long-term memories from a preserved brain (in theory)", "median 41%"),
        "Q18_emulation_with_recordings": ("Q18 emulation of an animal's memory behaviour, with recordings from that animal (in theory)", "median 62%"),
        "Q19_emulation_without_recordings": ("Q19 emulation of an animal's memory behaviour, recordings from other members of the species (in theory)", "median 40%"),
    }
    for key, (question, published) in labels.items():
        rows.append({
            "survey": "PLOS ONE 2025 (Zeleznikow-Johnston et al.)", "question": question,
            "published_number": published, "n": q[key]["n"],
            "common_measure": "share giving probability >= 50% (alt: > 50%)",
            "value": q[key]["share_ge_50"], "value_alt": q[key]["share_gt_50"],
        })
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    header, rows = load()
    for item in ITEMS:
        column(header, item)
    if len(rows) != N_ANALYSED:
        raise SystemExit(f"expected {N_ANALYSED} rows (article's analysed sample), got {len(rows)}")
    summary = {"rows": len(rows), "items": {}, "item_texts": ITEMS, "tolerance_pp": TOLERANCE}
    dist = []
    for item, text in ITEMS.items():
        vals = [scale_value(r[item]) for r in rows]
        s = item_summary(vals, len(rows))
        s["published_share_agree"] = PUBLISHED[item]
        s["reproduced"] = reproduced(s, PUBLISHED[item])
        summary["items"][item] = s
        for k in range(5):
            dist.append({"item": item, "point": k, "count": s["counts"][k], "share_valid": s["share_by_point"][k]})
    OUT.mkdir(exist_ok=True)
    (OUT / "pnas_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    write_csv(OUT / "pnas_distribution.csv", dist)
    write_csv(OUT / "pnas_cuts.csv", cuts(rows, "p16"))
    p16 = summary["items"]["p16"]
    write_csv(OUT / "common_measure.csv", common_measure(p16["share_agree_valid"], p16["n_valid"]))
    print(json.dumps({k: {x: v[x] for x in ("n_valid", "share_agree_valid", "share_agree_all_rows", "reproduced")} for k, v in summary["items"].items()}, indent=1))


if __name__ == "__main__":
    main()

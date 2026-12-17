"""Q-087: count works and synapses with both an EM size and a physiological strength (RULE.md §4).

Usage: python3 count.py            writes results/counts.json and results/counts.md, prints the markdown
Input: census.csv (one row per data set; status include | disputed), excluded.csv (for the tally only).
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CENSUS = HERE / "census.csv"
EXCLUDED = HERE / "excluded.csv"
RESULTS = HERE / "results"

REQUIRED = ["id", "status", "first_author", "year", "doi", "organism", "mammal", "region_class", "preparation",
            "connection_type", "n_connections", "n_synapses", "n_bound", "size_measure", "strength_measure",
            "level", "relation", "open_data", "note", "size_kind", "strength_kind"]
STATUSES = {"include", "disputed"}
REGION_CLASSES = {"neocortex", "hippocampus", "other"}
PREPARATIONS = {"culture", "organotypic", "slice", "in_vivo", "invertebrate"}
LEVELS = {"synapse", "connection", "both"}
BOUNDS = {"exact", "lower", "approx", "unknown"}
SIZE_KINDS = {"dimension", "count"}


def load(path=CENSUS):
    rows = list(csv.DictReader(Path(path).open()))
    for r in rows:
        if None in r:
            raise ValueError(f"{r.get('id')}: more fields than columns (unquoted comma?)")
        missing = [k for k in REQUIRED if k not in r]
        if missing:
            raise ValueError(f"{r.get('id')}: missing columns {missing}")
        for key, allowed in (("status", STATUSES), ("region_class", REGION_CLASSES),
                             ("preparation", PREPARATIONS), ("level", LEVELS), ("n_bound", BOUNDS),
                             ("mammal", {"yes", "no"}), ("size_kind", SIZE_KINDS), ("strength_kind", {"transmission", "vesicle_pool"}), ("open_data", {"yes", "no", "partial"})):
            if r[key] not in allowed:
                raise ValueError(f"{r['id']}: {key}={r[key]!r} not in {sorted(allowed)}")
        if r["n_bound"] == "unknown" and r["n_synapses"] not in ("", "NA"):
            raise ValueError(f"{r['id']}: n_bound unknown but n_synapses given")
        if r["n_bound"] != "unknown" and not r["n_synapses"].isdigit():
            raise ValueError(f"{r['id']}: n_synapses must be an integer when n_bound is {r['n_bound']}")
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate ids in census")
    return rows


def tally(rows):
    """Works, synapses (known counts only), works without a synapse count, and whether any count is a lower bound."""
    syn = [int(r["n_synapses"]) for r in rows if r["n_bound"] != "unknown"]
    conn = [int(r["n_connections"]) for r in rows if r["n_connections"].isdigit()]
    return {"works": len(rows), "synapses": sum(syn), "connections": sum(conn),
            "works_without_synapse_count": sum(1 for r in rows if r["n_bound"] == "unknown"),
            "any_lower_bound": any(r["n_bound"] == "lower" for r in rows),
            "any_approx": any(r["n_bound"] == "approx" for r in rows),
            "ids": [r["id"] for r in rows]}


def is_cortex(r):
    return r["mammal"] == "yes" and r["region_class"] in ("neocortex", "hippocampus")


def summarise(rows):
    out = {}
    for label, keep in (("main", lambda r: r["status"] == "include"), ("with_disputed", lambda _r: True)):
        sel = [r for r in rows if keep(r)]
        cortex = [r for r in sel if is_cortex(r)]
        out[label] = {
            "all": tally(sel),
            "mammalian_cortex": tally(cortex),
            "mammalian_cortex_not_culture": tally([r for r in cortex if r["preparation"] not in ("culture", "organotypic")]),
            "mammalian_cortex_culture": tally([r for r in cortex if r["preparation"] in ("culture", "organotypic")]),
            "neocortex": tally([r for r in cortex if r["region_class"] == "neocortex"]),
            "hippocampus": tally([r for r in cortex if r["region_class"] == "hippocampus"]),
            "cortex_not_culture_size_dimension": tally([r for r in cortex if r["preparation"] not in ("culture", "organotypic")
                                                        and r["size_kind"] == "dimension"]),
            "acute_tissue_size_transmission": tally([r for r in cortex if r["preparation"] in ("slice", "in_vivo")
                                                     and r["size_kind"] == "dimension" and r["strength_kind"] == "transmission"]),
            "in_vivo": tally([r for r in sel if r["preparation"] == "in_vivo"]),
            "size_dimension": tally([r for r in sel if r["size_kind"] == "dimension"]),
            "size_count": tally([r for r in sel if r["size_kind"] == "count"]),
            "synapse_level": tally([r for r in sel if r["level"] in ("synapse", "both")]),
            "connection_level_only": tally([r for r in sel if r["level"] == "connection"]),
            "open_paired_values": tally([r for r in sel if r["open_data"] == "yes"]),
        }
    return out


def to_markdown(s, n_excluded):
    lines = ["| Subset | Works (main) | Synapses (main) | Works (with disputed) | Synapses (with disputed) |",
             "|---|---|---|---|---|"]
    for key in s["main"]:
        a, b = s["main"][key], s["with_disputed"][key]

        def syn(t):
            mark = "≥" if t["any_lower_bound"] or t["works_without_synapse_count"] else ""
            approx = "≈" if t["any_approx"] else ""
            return f"{mark}{approx}{t['synapses']}"
        lines.append(f"| {key} | {a['works']} | {syn(a)} | {b['works']} | {syn(b)} |")
    lines.append("")
    lines.append(f"Excluded works listed with a reason: {n_excluded}. "
                 "≥ marks a total that includes a lower bound or leaves out works without a synapse count; "
                 "≈ marks a total that includes a number computed as mean × number of pairs.")
    return "\n".join(lines)


def main():
    rows = load()
    excluded = list(csv.DictReader(EXCLUDED.open())) if EXCLUDED.exists() else []
    s = summarise(rows)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "counts.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")
    md = to_markdown(s, len(excluded))
    (RESULTS / "counts.md").write_text(md + "\n")
    print(md)


if __name__ == "__main__":
    main()

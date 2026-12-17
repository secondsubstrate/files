"""Q-052: build the legal map from the published tables of Q-034, Q-046, Q-048, Q-050, Q-051 and Q-052.

Every coded answer shown on the map is listed in data/map_answers.csv with the value we expect; this script
reads the task's own CSV and fails if the value there differs. The cell wording is in data/map_cells.csv.

Usage:
  python3 build_map.py            # verify every answer, write data/map.csv and data/map_table.md
  python3 build_map.py --check    # verify only

The six tables are looked for in the project's working copy (research/<task>/data/) and, failing that, in
the published bundles downloaded side by side: ../state-personhood-laws/, ../neural-data-laws/,
../anatomical-gift-hipaa/, ../brain-bank-consent-forms/, ../oregon-assisted-dying-preservation/ (see README.md).
A table that is found in neither place is an error.

Exit code 1 on any error. Standard library only.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
DATA = HERE / "data"

STAGES = [
    ("living", "1. Living person"),
    ("death", "2. Death"),
    ("preserved", "3. Preserved brain or body"),
    ("scan", "4. Scan and its data"),
    ("model", "5. Model or emulation"),
]

# layer -> (task, title, table, key column, note URL, registry id or "")
LAYERS = {
    "personhood": ("Q-034", "State laws on AI personhood",
                   "q-034-state-ai-personhood-laws/data/texts.csv", "state",
                   "/articles/state-personhood-laws-and-emulation/", "SS-0037"),
    "neural": ("Q-046", "Neural-data and data-protection laws",
               "q-046-neural-data-laws-preserved-brain/data/table.csv", "id",
               "/articles/neural-data-laws-and-preserved-brains/", "SS-0054, SS-0055"),
    "gift": ("Q-048", "Anatomical-gift acts, HIPAA, Common Rule",
             "q-048-anatomical-gift-hipaa-preserved-brain/data/table.csv", "id",
             "/articles/anatomical-gift-and-hipaa-preserved-brains/", "SS-0056"),
    "forms": ("Q-051", "Brain-bank donation documents (not law)",
              "q-051-brain-bank-consent-forms/data/table.csv", "id",
              "/articles/brain-bank-consent-forms/", ""),
    "oregon-death": ("Q-050", "Oregon: assisted dying, death registration, medical examiner, disposition",
                     "q-050-oregon-dwda-death-certificate-medical-examiner/data/table.csv", "id",
                     "/articles/oregon-assisted-dying-and-preservation/", "SS-0057"),
    "funeral": ("Q-052", "Oregon: funeral-service licensing and storage (ORS 692, OAR 830)",
                "q-052-legal-map/data/table.csv", "id",
                "/articles/legal-map/#ors-692", "SS-0058"),
}
# layer -> the same table in the published bundle of that note, relative to the folder that holds this bundle
PUBLISHED = {
    "personhood": "state-personhood-laws/data/texts.csv",
    "neural": "neural-data-laws/data/table.csv",
    "gift": "anatomical-gift-hipaa/data/table.csv",
    "forms": "brain-bank-consent-forms/data/table.csv",
    "oregon-death": "oregon-assisted-dying-preservation/data/table.csv",
    "funeral": "legal-map/data/table.csv",
}
NOT_READ = "Not read for this stage."


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def table_path(layer):
    """The task's table: working copy first, then the published bundle next to this one, then this bundle itself."""
    candidates = [RESEARCH / LAYERS[layer][2], RESEARCH / PUBLISHED[layer]]
    if layer == "funeral":
        candidates.append(DATA / "table.csv")
    return next((p for p in candidates if p.exists()), None)


def missing_tables():
    return [f"{LAYERS[layer][0]} ({PUBLISHED[layer]})" for layer in LAYERS if table_path(layer) is None]


def task_tables():
    out = {}
    for layer, (_, _, _, key, _, _) in LAYERS.items():
        path = table_path(layer)
        out[layer] = {r[key]: r for r in load(path)} if path else {}
    return out


def verify(answers, cells, tables):
    errors = []
    stage_ids = {s for s, _ in STAGES}
    for c in cells:
        if c["layer"] not in LAYERS:
            errors.append(f"cell: unknown layer {c['layer']}")
        if c["stage"] not in stage_ids:
            errors.append(f"cell: unknown stage {c['stage']}")
        if not c["says"].strip() or "PLACEHOLDER" in c["says"]:
            errors.append(f"cell {c['layer']}/{c['stage']}: empty wording")
    have = {(c["layer"], c["stage"]) for c in cells}
    if len(have) != len(cells):
        errors.append("cells: duplicate layer/stage")
    for a in answers:
        where = f"{a['layer']}/{a['stage']} {a['text_id']}.{a['column']}"
        if (a["layer"], a["stage"]) not in have:
            errors.append(f"{where}: answer for a cell with no wording")
        row = tables.get(a["layer"], {}).get(a["text_id"])
        if row is None:
            errors.append(f"{where}: text not in {LAYERS[a['layer']][2]}")
            continue
        if a["column"] not in row:
            errors.append(f"{where}: no such column")
            continue
        if row[a["column"]] != a["expected"]:
            errors.append(f"{where}: map says {a['expected']!r}, task table says {row[a['column']]!r}")
    return errors


def fmt_answers(rows):
    """'CA, CO: unclear; EU: no' grouped by column, then by value, in the order given."""
    parts = []
    by_col = {}
    for a in rows:
        by_col.setdefault(a["column"], {}).setdefault(a["expected"], []).append(a["label"])
    for col, vals in by_col.items():
        inner = "; ".join(f"{', '.join(labels)}: {v}" for v, labels in vals.items())
        parts.append(f"`{col}` {inner}")
    return "<br>".join(parts)


def build(answers, cells):
    cell = {(c["layer"], c["stage"]): c["says"] for c in cells}
    out = []
    for stage, stage_title in STAGES:
        for layer, (task, title, _, _, note, reg) in LAYERS.items():
            says = cell.get((layer, stage), NOT_READ)
            coded = [a for a in answers if a["layer"] == layer and a["stage"] == stage]
            out.append({"stage": stage_title, "layer": title, "task": task, "note": note, "registry": reg,
                        "says": says, "answers": fmt_answers(coded) if coded else ""})
    return out


def markdown(rows):
    lines = ["| Stage | Layer of texts | What the words say | Coded answers (text: answer) |", "|---|---|---|---|"]
    for r in rows:
        link = f"[{r['layer']}]({r['note']})"
        for reg in filter(None, r["registry"].split(", ")):
            link += f" · [{reg}](/registry/#{reg})"
        says = r["says"].replace("|", "\\|")
        lines.append(f"| {r['stage']} | {link} | {says} | {r['answers']} |")
    return "\n".join(lines) + "\n"


def main(argv):
    answers = load(DATA / "map_answers.csv")
    cells = load(DATA / "map_cells.csv")
    missing = missing_tables()
    if missing:
        print("cannot verify the coded answers: these tables were not found: " + "; ".join(missing))
        print("download the notes' bundles next to this one (README.md, 'Checking the map against the notes')")
        return 1
    errors = verify(answers, cells, task_tables())
    for e in errors:
        print(e)
    if errors:
        return 1
    rows = build(answers, cells)
    print(f"{len(answers)} coded answers checked against the task tables; {len(cells)} cells with wording, "
          f"{sum(r['says'] == NOT_READ for r in rows)} not read")
    if "--check" in argv:
        return 0
    with open(DATA / "map.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (DATA / "map_table.md").write_text(markdown(rows), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

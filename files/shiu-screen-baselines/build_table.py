"""Build data/screen_types.csv: one row per screened cell type.

Sources (see inputs.py):
- Shiu et al. 2024, Supplementary Table 3 (sheet "Sup Table 3 Predicted MN9 vs. o"):
  column B = observed fraction of flies extending the proboscis; per the Fig. 2 legend, where
  several split-GAL4 lines were tested, the line with the highest extension rate is used.
  Published MN9 rates (Hz) under 50 Hz and 200 Hz activation, left and right MN9.
  Column "Shortest Path" (published; descriptive only, see the preregistration).
- sez_neurons.pickle of the model repository: FlyWire v630 root IDs stimulated for each type.
  Names are matched case-insensitively ("asteroid" = "Asteroid").
Every root ID must be a neuron of the model (completeness file); a type with a missing or
unmatched ID is listed as ambiguous and left out (preregistration, "Data").
"""

import csv
import pickle
from pathlib import Path

import openpyxl

import inputs

HERE = Path(__file__).resolve().parent
OUT = HERE / "data" / "screen_types.csv"
SHEET = "Sup Table 3 Predicted MN9 vs. o"
MN9 = (720575940645521262, 720575940660219265)  # the two MN9 neurons used in the model's Fig. 2 code


class _BuiltinsOnly(pickle.Unpickler):
    def find_class(self, module, name):
        raise pickle.UnpicklingError(f"refusing to load {module}.{name}")


def load_types():
    with open(inputs.path("sez_neurons.pickle"), "rb") as f:
        d = _BuiltinsOnly(f).load()
    return {k.lower(): (k, [int(x) for x in v]) for k, v in d.items()}


def load_model_ids():
    ids = set()
    with open(inputs.path("2023_03_23_completeness_630_final.csv"), newline="") as f:
        for row in csv.reader(f):
            if row and row[0].isdigit():
                ids.add(int(row[0]))
    return ids


def read_sheet():
    wb = openpyxl.load_workbook(inputs.path("shiu2024_supplementary_tables.xlsx"), read_only=True)
    rows = [r for r in wb[SHEET].iter_rows(values_only=True) if any(c is not None for c in r)]
    head = rows[0]
    col = {name: head.index(name) for name in
           ("MN9 Optogenetic Activation Rate", "Split-GAL4 behavioral information", "Shortest Path",
            "50 Hz MN9_Left", "50 Hz MN9_Right", "200 Hz MN9_Left", "200 Hz MN9_Right")}
    out = []
    for r in rows[1:]:
        out.append({
            "type": r[0],
            "observed_fraction": float(r[col["MN9 Optogenetic Activation Rate"]]),
            "lines": r[col["Split-GAL4 behavioral information"]],
            "published_shortest_path": r[col["Shortest Path"]],
            "mn9_50hz_left": float(r[col["50 Hz MN9_Left"]]),
            "mn9_50hz_right": float(r[col["50 Hz MN9_Right"]]),
            "mn9_200hz_left": float(r[col["200 Hz MN9_Left"]]),
            "mn9_200hz_right": float(r[col["200 Hz MN9_Right"]]),
        })
    return out


def build():
    types = load_types()
    model_ids = load_model_ids()
    missing_mn9 = [m for m in MN9 if m not in model_ids]
    if missing_mn9:
        raise SystemExit(f"MN9 not in the model: {missing_mn9}")
    rows, ambiguous = [], []
    for order, r in enumerate(read_sheet(), start=1):
        key = r["type"].lower()
        if key not in types:
            ambiguous.append((r["type"], "no root IDs in sez_neurons.pickle"))
            continue
        name, ids = types[key]
        absent = [i for i in ids if i not in model_ids]
        if not ids or absent:
            ambiguous.append((r["type"], f"root IDs not in the model: {absent}"))
            continue
        r.update({
            "table_order": order,
            "pickle_name": name,
            "n_neurons": len(ids),
            "root_ids": " ".join(str(i) for i in ids),
            "label": int(r["observed_fraction"] > 0),
            "model_score": round((r["mn9_50hz_left"] + r["mn9_50hz_right"]) / 2, 12),
        })
        rows.append(r)
    return rows, ambiguous


FIELDS = ["table_order", "type", "pickle_name", "label", "observed_fraction", "model_score",
          "mn9_50hz_left", "mn9_50hz_right", "mn9_200hz_left", "mn9_200hz_right",
          "published_shortest_path", "n_neurons", "root_ids", "lines"]


def crosscheck_ryan(rows):
    """Types whose root-ID set differs from Ryan's conditions/flywire_ids.csv (v0.2.1)."""
    import io
    theirs = {}
    for r in csv.DictReader(io.StringIO(inputs.ryan_member("conditions/flywire_ids.csv").decode())):
        theirs.setdefault(r["id_key"].lower(), set()).add(int(r["flywire_id"]))
    return [r["type"] for r in rows if set(map(int, r["root_ids"].split())) != theirs.get(r["type"].lower())]


def main():
    rows, ambiguous = build()
    differ = crosscheck_ryan(rows)
    print(f"cross-check with Ryan's type map: {len(rows) - len(differ)} of {len(rows)} types identical"
          + (f"; differ: {differ}" if differ else ""))
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} types written to {OUT.name}; ambiguous: {len(ambiguous)}")
    for t, why in ambiguous:
        print("  ambiguous:", t, "-", why)
    if len(rows) < 100:
        raise SystemExit("fewer than 100 unambiguous types: stop (kill criterion)")


if __name__ == "__main__":
    main()

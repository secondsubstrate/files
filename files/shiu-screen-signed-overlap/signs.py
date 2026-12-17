"""Per-neuron sign of the screened neurons (Q-083c, PROTOCOL.md section 1). Writes data/neuron_sign.csv.

Primary source: the model's own sign, column `Excitatory` (+1 / -1) of the Shiu et al. connectivity file
`2023_03_23_connectivity_630_final.parquet` (Q-032 input, SHA-256 checked here), one value per presynaptic neuron.
Secondary source: `top_nt` of the FlyWire 630 annotation table (Q-083 input): gaba and glutamate -> -1, any other
transmitter -> +1, empty -> none. Needs pyarrow (this script only); analysis.py reads the CSV.
"""

import csv
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "q-083b-shiu-screen-overlap"))
import ids  # noqa: E402  (Q-083b)

CONN = HERE / "external" / "2023_03_23_connectivity_630_final.parquet"
CONN_SHA = "94db8c650533bc36ffa3223f2e62325d5648b8d6bd31c3a4e1c804628c7557b3"  # Q-032 data/input_hashes.txt
OUT = HERE / "data" / "neuron_sign.csv"
INHIBITORY_NT = {"gaba", "glutamate"}


def nt_sign(nt):
    nt = (nt or "").strip().lower()
    if nt in ("", "nan"):
        return None
    return -1 if nt in INHIBITORY_NT else 1


def main():
    h = hashlib.sha256(CONN.read_bytes()).hexdigest()
    if h != CONN_SHA:
        raise SystemExit(f"SHA-256 mismatch for {CONN.name}: {h}")
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    rows = ids.load_rows()
    neurons = sorted({i for r in rows for i in r["root_ids"]})
    t = pq.read_table(CONN, columns=["Presynaptic_ID", "Excitatory"])
    t = t.filter(pc.is_in(t["Presynaptic_ID"], value_set=__import__("pyarrow").array(neurons)))
    model = {}
    for pre, e in zip(t["Presynaptic_ID"].to_pylist(), t["Excitatory"].to_pylist()):
        model.setdefault(pre, set()).add(int(e))
    inp = ids.q083_inputs()
    inp.fetch()
    nt = {}
    with open(inp.path(inp.ANN630), newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            nt[int(r["root_id"])] = r.get("top_nt", "")
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["root_id_630", "model_sign", "top_nt", "top_nt_sign"])
        for i in neurons:
            ms = model.get(i)
            if ms is not None and len(ms) != 1:
                raise SystemExit(f"neuron {i} has mixed signs in the model file: {ms}")
            s2 = nt_sign(nt.get(i))
            w.writerow([i, next(iter(ms)) if ms else "", nt.get(i, ""), "" if s2 is None else s2])
    print("written", OUT, len(neurons), "neurons; without model sign:", sum(1 for i in neurons if i not in model))


if __name__ == "__main__":
    main()

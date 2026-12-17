"""Q-082, section 5 of PROTOCOL.md: FlyWire v783 synapse counts for the PN -> LHN type pairs of Liu et al. Table S3.

python3 flywire_counts.py   # needs pandas + pyarrow; writes results/flywire_counts.csv

Inputs in external/ (not in git, not redistributed; CC BY-NC 4.0 FlyWire terms), hash-checked:
Connectivity_783.parquet (Shiu et al. model repository) and Supplemental_file1_neuron_annotations.tsv (Schlegel
et al.). Missing files are downloaded (slow: about 120 MB in all).
"""
from __future__ import annotations

import csv
import re
import sys
import urllib.request
from pathlib import Path

import pandas as pd

import analysis

HERE = Path(__file__).resolve().parent
EXTERNAL = HERE / "external"
SHIU = "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/" + analysis.SHIU_COMMIT + "/"
ANN = ("https://raw.githubusercontent.com/flyconnectome/flywire_annotations/"
       "a83b2776d60d5764cef36b927f5f9679c16c47a2/supplemental_files/")
FW_FILES = {
    "Connectivity_783.parquet": (SHIU + "Connectivity_783.parquet",
                                 "efeb23fb99098e9c390f6869969b2a121a2ee92c833cfc45ecb2c1d8e1af0347"),
    "Supplemental_file1_neuron_annotations.tsv": (ANN + "Supplemental_file1_neuron_annotations.tsv",
                                                  "b214970b55d2fbe0853bba536fdcb9e28730f4eb7ab06f600491df795da683cd"),
}


def fetch_fw(name: str) -> Path:
    url, digest = FW_FILES[name]
    path = EXTERNAL / name
    if not path.exists():
        EXTERNAL.mkdir(exist_ok=True)
        with urllib.request.urlopen(url, timeout=600) as r:
            path.write_bytes(r.read())
    got = analysis.sha256(path)
    if got != digest:
        sys.exit(f"SHA-256 of {name} is {got}, expected {digest}; stopping")
    return path


def _labels(row) -> set[str]:
    out = set()
    for col in ("cell_type", "hemibrain_type"):
        v = row[col]
        if isinstance(v, str):
            out |= {t.strip() for t in v.split(",") if t.strip()}
    return out


def parent(t: str) -> str:
    """Hemibrain type without a trailing '_' + letters: LHAV6a3_a -> LHAV6a3 (unchanged if there is none)."""
    return re.sub(r"_[a-z]+$", "", t)


def lhn_members(ann: pd.DataFrame, hb_types: list[str]) -> tuple[pd.DataFrame, list[str]]:
    """FlyWire neurons of a Jeanne LHN type (PROTOCOL.md, change of 2026-12-08) and, per hemibrain type, the rule used."""
    labels = ann["_labels"] if "_labels" in ann else ann.apply(_labels, axis=1)
    keep = pd.Series(False, index=ann.index)
    how = []
    for t in hb_types:
        exact = labels.map(lambda s: t in s or t.replace("_", "") in s)
        if exact.any():
            keep |= exact
            how.append(f"{t}:exact")
            continue
        par = parent(t)
        pm = labels.map(lambda s: par in s) if par != t else exact
        keep |= pm
        how.append(f"{t}:parent {par}" if pm.any() else f"{t}:none")
    return ann[keep], how


def pn_members(ann: pd.DataFrame, glom: str) -> pd.DataFrame:
    return ann[(ann["cell_class"] == "ALPN") & ann["cell_type"].fillna("").str.startswith(glom + "_")
               & (ann["top_nt"] == "acetylcholine")]


def pair_counts(con: pd.DataFrame, pns: pd.DataFrame, lhns: pd.DataFrame) -> list[float]:
    """For each LHN neuron: synapses from all PNs on the same side. con has columns pre, post, syn."""
    out = []
    for _, lhn in lhns.iterrows():
        same_side = set(pns.loc[pns["side"] == lhn["side"], "root_id"])
        sub = con[(con["post"] == lhn["root_id"]) & con["pre"].isin(same_side)]
        out.append(float(sub["syn"].sum()))
    return out


def main():
    pdf = analysis.fetch("liu2022_mmc1.pdf")
    types = analysis.lhn_hemibrain_types(analysis.fetch("liu2022_mmc2.xlsx"))
    rows = [r for r in analysis.read_table_s3(pdf) if r["amp"] is not None]
    ann = pd.read_csv(fetch_fw("Supplemental_file1_neuron_annotations.tsv"), sep="\t", low_memory=False,
                      usecols=["root_id", "cell_class", "cell_type", "hemibrain_type", "side", "top_nt"])
    ann["_labels"] = ann.apply(_labels, axis=1)   # computed once; lhn_members reuses it
    con = pd.read_parquet(fetch_fw("Connectivity_783.parquet"))
    con = con.rename(columns={"Presynaptic_ID": "pre", "Postsynaptic_ID": "post", "Connectivity": "syn"})
    ids = set(ann["root_id"])
    all_pns = ann[(ann["cell_class"] == "ALPN")]["root_id"]
    n_con = len(con)
    con = con[con["pre"].isin(set(all_pns))]   # only PN outputs are ever summed; speeds up the loop
    out = []
    for r in rows:
        lhns, how = lhn_members(ann, types.get(r["lhn"], []))
        pns = pn_members(ann, r["pn"])
        if len(lhns) == 0 or len(pns) == 0:
            out.append({**r, "n_flywire": "", "lhn_neurons": len(lhns), "pn_neurons": len(pns), "note": "lost", "how": how})
            continue
        counts = pair_counts(con, pns, lhns)
        out.append({**r, "n_flywire": sum(counts) / len(counts), "lhn_neurons": len(lhns), "pn_neurons": len(pns),
                    "note": "", "how": how})
    analysis.RESULTS.mkdir(exist_ok=True)
    with (analysis.RESULTS / "flywire_counts.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["pn", "lhn", "lhn_match", "lhn_neurons", "pn_neurons", "n_hemibrain", "n_flywire",
                    "note"])
        for o in out:
            w.writerow([o["pn"], o["lhn"], ";".join(o["how"]), o["lhn_neurons"], o["pn_neurons"],
                        o["n"], "" if o["n_flywire"] == "" else f"{o['n_flywire']:.6g}", o["note"]])
    lost = sum(1 for o in out if o["n_flywire"] == "")
    print(f"flywire counts: {len(out) - lost} of {len(out)} pairs mapped; {lost} lost; "
          f"annotation ids {len(ids)}; connectivity rows {n_con}")


if __name__ == "__main__":
    main()

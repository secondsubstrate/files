"""Neuron lists of Q-089 from the authors' figures.ipynb (philshiu/Drosophila_brain_model at commit 91bdd1e).

python neurons.py <figures.ipynb> [<Shilo's cache/neurons.json>]

Reads the notebook as text (only integer lists and single integers assigned to names), keeps the groups of Fig. 3a/3b
(neu_sugar, neu_bitter, neu_ir94e) and id_mn9, checks that every repeated definition is identical, writes
data/neurons.json and, if Shilo's file is given, prints whether his lists are the same (IDs and order).
"""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIGURES_SHA256 = "33cd73c0b4b4a291c51b7bab639c4fa28978e49e111ff0d6adbca5687addb84c"
GROUPS = ("neu_sugar", "neu_bitter", "neu_ir94e")


def extract(nb_path):
    raw = Path(nb_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != FIGURES_SHA256:
        raise SystemExit("figures.ipynb is not the pinned version")
    groups, single = {}, {}
    for cell in json.loads(raw)["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        for name, body in re.findall(r"^(\w+)\s*=\s*\[([\d\s,]+)\]", src, flags=re.M):
            ids = [int(x) for x in re.findall(r"\d{15,}", body)]
            if name in GROUPS and ids:
                if name in groups and groups[name] != ids:
                    raise SystemExit(f"{name} is defined twice with different IDs")
                groups[name] = ids
        for name, val in re.findall(r"^(\w+)\s*=\s*(\d{15,})\b", src, flags=re.M):
            if name == "id_mn9":
                single[name] = int(val)
    return {"source": "philshiu/Drosophila_brain_model@91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/figures.ipynb",
            "figures_sha256": FIGURES_SHA256, "groups": groups, "id_mn9": single["id_mn9"]}


def main():
    out = extract(sys.argv[1])
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data" / "neurons.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in out["groups"].items():
        print(f"{k}: {len(v)} neurons")
    print("id_mn9:", out["id_mn9"])
    if len(sys.argv) > 2:
        raw = Path(sys.argv[2]).read_bytes()
        sh = json.loads(raw)
        print("Shilo cache/neurons.json sha256", hashlib.sha256(raw).hexdigest())
        for k in GROUPS:
            print(f"{k}: identical to Shilo (IDs and order): {sh['groups'][k] == out['groups'][k]}")
        print("id_mn9 identical to Shilo:", sh["single"]["id_mn9"] == out["id_mn9"])


if __name__ == "__main__":
    main()

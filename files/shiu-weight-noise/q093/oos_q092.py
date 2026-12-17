"""Q-092: preregistered out-of-sample test of the Q-093 association on the new draws A9-A16
(PREREG-Q092-out-of-sample.md). One measure, one outcome, one-sided exact permutation test; A1-A8 not pooled.

python oos_q092.py   # reads Q-091's results/path_multipliers.json (after its rerun with A9-A16), this folder's
                     # results/path_targets.json and Q-089's results/by_run.csv; writes results/oos_q092.json
"""

import csv
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

import analysis as A  # Q-093, unchanged: build_sets, Q-091's paths module as A.P

HERE = Path(__file__).resolve().parent
NEW = [f"A{k}" for k in range(9, 17)]
MEASURE, OUTCOME = "bitter_inh_mn9b", "both_mn9_P2_ratio"


def spearman_one_sided(x, y):
    """Spearman rho and the exact one-sided permutation p for rho > 0: #{rho* >= rho} / n! over all orderings of y."""
    rx, ry = rankdata(x), rankdata(y)
    rx, ry = rx - rx.mean(), ry - ry.mean()
    den = np.sqrt((rx @ rx) * (ry @ ry))
    rho = float(rx @ ry / den)
    null = np.array(list(itertools.permutations(ry))) @ rx / den
    return rho, float(np.mean(null >= rho - 1e-12)), len(null)


def main():
    c = json.loads(A.CACHE.read_text())
    paths = {g: [tuple(p) for p in ps] for g, ps in c["paths"].items()}
    fac = {run: {int(i): v for i, v in d.items()} for run, d in c["factors"].items()}
    target = {int(k): v for k, v in json.loads((HERE / "results" / "path_targets.json").read_text())["target"].items()}
    sets = A.build_sets(paths, target)
    items = sets[MEASURE][1]
    with open(A.Q089 / "results" / "by_run.csv", newline="") as f:
        oc = {r["run"]: r for r in csv.DictReader(f)}
    runs = [r for r in NEW if r in fac and r in oc]
    per_run = [{"run": r, MEASURE: A.P.measure(fac[r], items)[0], OUTCOME: float(oc[r][OUTCOME]),
                "both_mn9_P2_verdict": oc[r]["both_mn9_P2_verdict"]} for r in runs]
    out = {"prereg": "PREREG-Q092-out-of-sample.md", "measure": MEASURE, "outcome": OUTCOME, "n_paths": len(items),
           "runs": runs, "per_run": per_run,
           "inputs_sha256": {"q091_path_multipliers.json": A.P.sha256(A.CACHE),
                             "q089_by_run.csv": A.P.sha256(A.Q089 / "results" / "by_run.csv")}}
    if len(runs) < 5:
        out["decision"] = "fewer than 5 draws: no test, description only"
    else:
        rho, p, n_perm = spearman_one_sided([r[MEASURE] for r in per_run], [r[OUTCOME] for r in per_run])
        out.update({"rho": rho, "p_one_sided_exact": p, "n_orderings": n_perm,
                    "decision": "replicated" if rho > 0 and p < 0.05 else "not replicated"})
    (HERE / "results" / "oos_q092.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "per_run"}, indent=1))
    for r in per_run:
        print(r)


if __name__ == "__main__":
    main()

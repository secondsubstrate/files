"""Q-093: Q-091's short-path weight changes against Q-089's both-MN9 suppression ratios, within arm A (PROTOCOL.md).

python analysis.py                  # read the target MN9 of each path's last row from the authors' connectivity file,
                                    # write results/path_targets.json, then the analysis
python analysis.py --from-cache     # use results/path_targets.json (no connectivity file needed)

No simulation and no factor regenerated: the factors are Q-091's results/path_multipliers.json.
"""

import argparse
import csv
import datetime as dt
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
# Repository: sibling folders; published bundle: q093/ sits in Q-080's bundle next to q089/ and q091/.
Q091 = HERE.parent / "q091" if (HERE.parent / "q091").exists() else HERE.parent / "q-091-shiu-noise-paths"
sys.path.insert(0, str(Q091))
import paths as P  # noqa: E402  (Q-091, unchanged)

MN9A, MN9B = P.MN9
RUNS = [f"A{k}" for k in range(1, 9)]
OUTCOME = {"bitter": "P2", "ir94e": "P3"}
VIA = [720575940620062288, 720575940622537477, 720575940620353300]
TESTED = ["bitter_inh", "bitter_exc", "ir94e_inh", "ir94e_exc"] + [f"bitter_via_{x}" for x in VIA] + \
         ["bitter_inh_mn9b", "bitter_exc_mn9b", "ir94e_exc_mn9b"]
CONTROLS = ["sugar_inh", "sugar_exc", "sugar_inh_mn9b", "sugar_exc_mn9b"]
ALPHA = 0.05
OUT = HERE / "results"
LOG = HERE / "runs" / "log.jsonl"
CACHE = Q091 / "results" / "path_multipliers.json"
Q089 = P.Q089


def log(step, **kw):
    LOG.parent.mkdir(exist_ok=True)
    rec = {"utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "step": step, **kw}
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(rec, flush=True)


def build_sets(paths, target):
    """Q-091's sets plus the group/sign sets restricted to the second MN9. target: {row: MN9 id} of last rows."""
    sets, _ = P.path_sets(paths)
    for g, ps in paths.items():
        for sign, lab in ((-1, "inh"), (1, "exc")):
            sets[f"{g}_{lab}_mn9b"] = (g, [(a, b, w) for a, b, _, w, s in ps if s == sign and target[b] == MN9B])
    return sets


def dedupe(names, sets):
    """Keep the first of any sets with identical path membership. Returns kept names and {dropped: kept}."""
    seen, kept, dropped = {}, [], {}
    for n in names:
        key = frozenset((a, b) for a, b, _ in sets[n][1])
        if key in seen:
            dropped[n] = seen[key]
        else:
            seen[key] = n
            kept.append(n)
    return kept, dropped


def spearman_exact(x, y):
    """Spearman rho and the exact two-sided permutation p over all n! orderings of y."""
    rx, ry = rankdata(x), rankdata(y)
    rx, ry = rx - rx.mean(), ry - ry.mean()
    den = np.sqrt((rx @ rx) * (ry @ ry))
    rho = float(rx @ ry / den)
    perms = np.array(list(itertools.permutations(ry)))
    null = perms @ rx / den
    return rho, float(np.mean(np.abs(null) >= abs(rho) - 1e-12))


def rank_biserial_exact(x, kept):
    """r_rb = 2 (mean rank kept - mean rank lost) / n; exact p over all label assignments with the same count."""
    kept = np.asarray(kept, dtype=bool)
    n, k = len(x), int(kept.sum())
    if k in (0, n):
        return None, None
    r = rankdata(x)

    def stat(idx):
        lab = np.zeros(n, bool)
        lab[list(idx)] = True
        return 2 * (r[lab].mean() - r[~lab].mean()) / n

    obs = stat(np.flatnonzero(kept))
    null = np.array([stat(c) for c in itertools.combinations(range(n), k)])
    return float(obs), float(np.mean(np.abs(null) >= abs(obs) - 1e-12))


def mn9b_ratio(rows):
    """Second MN9 alone: mean count in P2 (P3) over mean count in P1. rows: dicts of one run's per-trial csv."""
    col = f"mn9_{MN9B}"
    mean = {}
    for e in ("P1", "P2", "P3"):
        v = [float(r[col]) for r in rows if r["experiment"] == e]
        mean[e] = sum(v) / len(v)
    return {e: (mean[e] / mean["P1"] if mean["P1"] else float("nan")) for e in ("P2", "P3")}, mean["P1"]


def read_targets_from_parquet(paths):
    import pandas as pd
    path = P.EXTERNAL / P.CON
    if P.sha256(path) != P.CON_SHA256:
        raise SystemExit("connectivity file is not the authors' v630 file")
    post = pd.read_parquet(path, columns=["Postsynaptic_ID"])["Postsynaptic_ID"].to_numpy()
    rows = sorted({p[1] for ps in paths.values() for p in ps})
    t = {i: int(post[i]) for i in rows}
    assert set(t.values()) <= {MN9A, MN9B}, "a last row does not end on MN9"
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-cache", action="store_true")
    a = ap.parse_args()
    c = json.loads(CACHE.read_text())
    paths = {g: [tuple(p) for p in ps] for g, ps in c["paths"].items()}
    fac = {run: {int(i): v for i, v in d.items()} for run, d in c["factors"].items()}
    tfile = OUT / "path_targets.json"
    by_run_csv = Q089 / "results" / "by_run.csv"
    hashes = {"q091_path_multipliers.json": P.sha256(CACHE), "q089_by_run.csv": P.sha256(by_run_csv),
              **{f"q089_runs_{r}.csv": P.sha256(Q089 / "results" / "runs" / f"{r}.csv") for r in RUNS + ["R0"]}}
    if a.from_cache:
        target = {int(k): v for k, v in json.loads(tfile.read_text())["target"].items()}
    else:
        log("start", scripts_sha256={"analysis.py": P.sha256(Path(__file__)), "q091 paths.py": P.sha256(Q091 / "paths.py")},
            inputs_sha256=hashes)
        target = read_targets_from_parquet(paths)
        OUT.mkdir(exist_ok=True)
        tfile.write_text(json.dumps({"note": "Postsynaptic_ID of each last row (X -> MN9) of the Q-091 paths, from the "
                                             "authors' v630 connectivity file", "target": {str(k): v for k, v in
                                                                                             sorted(target.items())}}) + "\n")
    sets = build_sets(paths, target)
    tested, dropped = dedupe(TESTED, sets)
    for n in TESTED:
        if not sets[n][1]:
            raise SystemExit(f"empty set {n}")
    m = len(tested)
    thr = ALPHA / m

    with open(by_run_csv, newline="") as f:
        oc = {r["run"]: r for r in csv.DictReader(f)}
    mn9b, mn9b_sugar = {}, {}
    for r in RUNS + ["R0"]:
        with open(Q089 / "results" / "runs" / f"{r}.csv", newline="") as f:
            mn9b[r], mn9b_sugar[r] = mn9b_ratio(list(csv.DictReader(f)))
    s0_both = float(oc["R0"]["both_mn9_sugar_hz"])

    per_run = []
    for run in RUNS:
        o = oc[run]
        rec = {"run": run}
        for n in TESTED + CONTROLS:
            rec[n], rec[f"{n}_meanlog"] = P.measure(fac[run], sets[n][1])
        rec["both_mn9_sugar_rel_R0"] = float(o["both_mn9_sugar_hz"]) / s0_both
        for e in ("P2", "P3"):
            rec[f"both_mn9_{e}_ratio"] = float(o[f"both_mn9_{e}_ratio"])
            rec[f"both_mn9_{e}_verdict"] = o[f"both_mn9_{e}_verdict"]
            rec[f"mn9b_{e}_ratio"] = mn9b[run][e]
            rec[f"{e}_ratio"] = float(o[f"{e}_ratio"])
        per_run.append(rec)

    def col(name):
        return np.array([float(r[name]) for r in per_run])

    tests = []
    for n in tested:
        e = OUTCOME[sets[n][0]]
        rho, p = spearman_exact(col(n), col(f"both_mn9_{e}_ratio"))
        kept = [r[f"both_mn9_{e}_verdict"].startswith("kept") for r in per_run]
        rrb, prb = rank_biserial_exact(col(n), kept)
        rho_b, p_b = spearman_exact(col(n), col(f"mn9b_{e}_ratio"))
        rho_a, p_a = spearman_exact(col(n), col(f"{e}_ratio"))
        tests.append({"measure": n, "outcome": f"both_mn9_{e}_ratio", "n_runs": len(per_run),
                      "n_paths": len(sets[n][1]), "noise_free_weight": sum(w for _, _, w in sets[n][1]),
                      "rho": rho, "p_exact": p, "m": m, "threshold": thr, "distinguishable": bool(p < thr),
                      "n_kept": int(sum(kept)), "r_rb_verdict": rrb, "p_r_rb_exact": prb,
                      "rho_mn9b_alone": rho_b, "p_mn9b_alone": p_b, "rho_authors_mn9": rho_a, "p_authors_mn9": p_a})
    controls = []
    for n in CONTROLS:
        for target_col in ("both_mn9_P2_ratio", "both_mn9_P3_ratio", "both_mn9_sugar_rel_R0"):
            rho, p = spearman_exact(col(n), col(target_col))
            controls.append({"measure": n, "outcome": target_col, "n_paths": len(sets[n][1]), "rho": rho, "p_exact": p})

    OUT.mkdir(exist_ok=True)
    for fname, rows, fmt in (("by_run.csv", per_run, "{:.6f}"), ("tests.csv", tests, "{:.6g}"),
                             ("controls.csv", controls, "{:.6g}")):
        with open(OUT / fname, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            for r in rows:
                w.writerow({k: (fmt.format(v) if isinstance(v, float) else v) for k, v in r.items()})
    summary = {"runs": RUNS, "tested": tested, "duplicates_dropped": dropped, "m": m, "threshold": thr,
               "inputs_sha256": hashes, "mn9b_R0": {"P2_ratio": mn9b["R0"]["P2"], "P3_ratio": mn9b["R0"]["P3"],
                                                    "sugar_mean_count": mn9b_sugar["R0"]},
               "n_paths": {n: len(sets[n][1]) for n in TESTED + CONTROLS},
               "tests": tests, "controls": controls,
               "any_distinguishable": any(t["distinguishable"] for t in tests)}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    if not a.from_cache:
        log("analysis done", any_distinguishable=summary["any_distinguishable"], m=m,
            results_sha256={p.name: P.sha256(p) for p in sorted(OUT.glob("*")) if p.is_file()})
    for t in tests:
        print(f"{t['measure']:>32} vs {t['outcome']}: rho {t['rho']:+.3f} (p {t['p_exact']:.4f}) thr {thr:.4f} -> "
              f"{'DISTINGUISHABLE' if t['distinguishable'] else 'no'}; mn9b {t['rho_mn9b_alone']:+.3f}, "
              f"authors {t['rho_authors_mn9']:+.3f}, r_rb {t['r_rb_verdict']} (p {t['p_r_rb_exact']})")
    for c_ in controls:
        print(f"control {c_['measure']} vs {c_['outcome']}: rho {c_['rho']:+.3f} (p {c_['p_exact']:.4f})")
    if dropped:
        print("duplicates dropped:", dropped)


if __name__ == "__main__":
    main()

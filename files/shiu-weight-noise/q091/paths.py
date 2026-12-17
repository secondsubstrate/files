"""Q-091: weight factors of the Q-080 draws on the short paths from the taste neurons to MN9, against Q-089's ratios.

python paths.py                # regenerate the factors of the 27 draws (Q-080's noise.py and seeds), check them
                               # against Q-080's log, write results/ (PROTOCOL.md, sections 3-6)
python paths.py --from-cache   # skip the regeneration and use results/path_multipliers.json

No simulation. Needs the authors' connectivity file in $Q080_RUN/external (as Q-080 and Q-089) unless --from-cache.
"""

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
# Repository: sibling folders; published bundle: this folder (q091/) sits inside Q-080's bundle next to q089/.
Q080 = HERE.parent if (HERE.parent / "noise.py").exists() else HERE.parent / "q-080-shiu-weight-noise"
Q089 = HERE.parent / "q089" if (HERE.parent / "q089").exists() else HERE.parent / "q-089-shiu-noise-suppression"
sys.path.insert(0, str(Q080))
import noise  # noqa: E402  (Q-080, unchanged)

EXTERNAL = Path(os.environ.get("Q080_RUN", Path.home() / "second-substrate-runs" / "q080")) / "external"
CON = "2023_03_23_connectivity_630_final.parquet"
CON_SHA256 = "94db8c650533bc36ffa3223f2e62325d5648b8d6bd31c3a4e1c804628c7557b3"
MN9 = (720575940660219265, 720575940645521262)
RUNS = [f"A{k}" for k in range(1, 9)] + [f"B{k}" for k in range(1, 4)] + [f"F{k}" for k in range(1, 5)] + \
       [f"H{k}" for k in range(1, 5)]
# Q-092 (PROTOCOL.md, change 2): the eight new arm-A draws; their factor statistics are checked against Q-089's log.
Q092 = [f"A{k}" for k in range(9, 17)]
RUNS = RUNS + Q092
GROUPS = {"sugar": "neu_sugar", "bitter": "neu_bitter", "ir94e": "neu_ir94e"}
OUTCOME = {"bitter": "P2", "ir94e": "P3"}
N_PERM = 100_000
PERM_SEED = 20261210
COVER, MAX_X = 0.80, 5
OUT = HERE / "results"
LOG = HERE / "runs" / "log.jsonl"
NEURONS = {}  # the taste-neuron lists used, written to summary.json


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def log(step, **kw):
    LOG.parent.mkdir(exist_ok=True)
    rec = {"utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "step": step, **kw}
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(rec, flush=True)


# ---------- paths (noise-free) ----------

def two_step_paths(pre, post, n, exc, groups, targets=MN9):
    """Two-step paths g -> X -> t. Arrays of the connectivity file: pre, post IDs, n synapses, exc sign of pre.
    Returns {group: list of (row g->X, row X->t, X, w, sign)}; also the direct rows g -> t (must be empty)."""
    tset = set(targets)
    into_t = {}
    for i in np.flatnonzero(np.isin(post, list(tset))):
        into_t.setdefault(int(pre[i]), []).append(int(i))
    paths, direct = {}, {}
    for name, ids in groups.items():
        rows = np.flatnonzero(np.isin(pre, ids))
        direct[name] = [int(i) for i in rows if int(post[i]) in tset]
        ps = []
        for i1 in rows:
            x = int(post[i1])
            for i2 in into_t.get(x, ()):
                ps.append((int(i1), i2, x, int(n[i1]) * int(n[i2]), int(np.sign(exc[i2]))))
        paths[name] = ps
    return paths, direct


def select_intermediates(ps, cover=COVER, max_x=MAX_X):
    """Inhibitory intermediates ranked by summed |weight|; smallest prefix covering >= cover, at most max_x."""
    tot = {}
    for _, _, x, w, s in ps:
        if s < 0:
            tot[x] = tot.get(x, 0) + w
    ranked = sorted(tot.items(), key=lambda kv: (-kv[1], kv[0]))
    total = sum(tot.values())
    out, acc = [], 0
    for x, w in ranked:
        if len(out) >= max_x or (total and acc / total >= cover):
            break
        out.append(x)
        acc += w
    return out, ranked, total


def path_sets(paths):
    """{set name: (group, list of (i1, i2, w))} per PROTOCOL.md section 3; and the selected intermediates."""
    sets, selected = {}, {}
    for g, ps in paths.items():
        for sign, lab in ((-1, "inh"), (1, "exc")):
            sets[f"{g}_{lab}"] = (g, [(a, b, w) for a, b, _, w, s in ps if s == sign])
        if g in OUTCOME:
            xs, ranked, total = select_intermediates(ps)
            selected[g] = {"selected": xs, "ranked": ranked, "total_inh": total}
            for x in xs:
                sets[f"{g}_via_{x}"] = (g, [(a, b, w) for a, b, xx, w, s in ps if xx == x])
    return sets, selected


def measure(f, items):
    """L = ln(sum w m / sum w), and the card's mean log multiplier sum w ln m / sum w."""
    w = np.array([it[2] for it in items], dtype=float)
    m = np.array([f[it[0]] * f[it[1]] for it in items])
    return float(np.log((w * m).sum() / w.sum())), float((w * np.log(m)).sum() / w.sum())


# ---------- statistics ----------

def spearman_perm(x, y, n_perm=N_PERM, seed=PERM_SEED):
    rx, ry = rankdata(x), rankdata(y)
    rx, ry = rx - rx.mean(), ry - ry.mean()
    rho = float(rx @ ry / np.sqrt((rx @ rx) * (ry @ ry)))
    perm = np.random.default_rng(seed).permuted(np.tile(ry, (n_perm, 1)), axis=1)
    null = perm @ rx / np.sqrt((rx @ rx) * (ry @ ry))
    return rho, float((1 + np.sum(np.abs(null) >= abs(rho) - 1e-12)) / (1 + n_perm))


def rank_biserial_perm(x, kept, n_perm=N_PERM, seed=PERM_SEED):
    """r_rb = 2 (mean rank of kept - mean rank of lost) / n; permutation p over the labels. None if a class is empty."""
    kept = np.asarray(kept, dtype=bool)
    if kept.all() or not kept.any():
        return None, None
    r, n = rankdata(x), len(x)

    def stat(lab):
        return 2 * (r[lab].mean() - r[~lab].mean()) / n

    obs = float(stat(kept))
    perm = np.random.default_rng(seed).permuted(np.tile(kept, (n_perm, 1)), axis=1)
    k = kept.sum()
    null = 2 * ((perm * r).sum(1) / k - ((~perm) * r).sum(1) / (n - k)) / n
    return obs, float((1 + np.sum(np.abs(null) >= abs(obs) - 1e-12)) / (1 + n_perm))


# ---------- main ----------

def q080_records():
    recs = {}
    for line in (Q080 / "runs" / "log.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("step") == "draw start" and r.get("draw") in RUNS:
            recs[r["draw"]] = r
    for line in (Q089 / "runs" / "log.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("step") == "run start" and r.get("run") in Q092:
            recs[r["run"]] = r
    return recs


def regenerate(sets):
    import pandas as pd
    path = EXTERNAL / CON
    if sha256(path) != CON_SHA256:
        raise SystemExit("connectivity file is not the authors' v630 file")
    df = pd.read_parquet(path)
    w = df[noise.WEIGHT].to_numpy()
    rows = sorted({i for _, items in sets.values() for a, b, _ in items for i in (a, b)})
    refs = q080_records()
    keys = ("factor_mean", "factor_sd_log", "factor_min", "factor_max")
    fac = {}
    for run in RUNS:
        arm, k = run[0], int(run[1:])
        f = noise.factors(arm, np.abs(w), noise.arm_sigma(arm), np.random.default_rng(noise.seed(arm, k)))
        lf = np.log(f)
        stats = dict(zip(keys, (float(f.mean()), float(lf.std()), float(f.min()), float(f.max()))))
        ok = all(abs(stats[q] - refs[run][q]) <= 1e-12 * abs(refs[run][q]) for q in keys)
        log("factors regenerated", run=run, seed=noise.seed(arm, k), matches_q080=ok, **stats)
        if not ok:
            raise SystemExit(f"{run}: factors differ from Q-080's log")
        fac[run] = {i: float(f[i]) for i in rows}
    return fac


def load_graph():
    import pandas as pd
    df = pd.read_parquet(EXTERNAL / CON, columns=["Presynaptic_ID", "Postsynaptic_ID", "Connectivity", "Excitatory"])
    return (df["Presynaptic_ID"].to_numpy(), df["Postsynaptic_ID"].to_numpy(), df["Connectivity"].to_numpy(),
            df["Excitatory"].to_numpy())


def read_outcomes():
    p = Q089 / "results" / "by_run.csv"
    with open(p, newline="") as f:
        rows = {r["run"]: r for r in csv.DictReader(f)}
    return rows, sha256(p)


def analyze(sets, selected, fac, outcomes):
    per_run = []
    for run in RUNS:
        o = outcomes[run]
        rec = {"run": run, "arm": run[0]}
        for name, (_, items) in sets.items():
            rec[name], rec[f"{name}_meanlog"] = measure(fac[run], items)
        for c in ("sugar_rel_R0", "sugar_kept", "P2_ratio", "P2_verdict", "P3_ratio", "P3_verdict",
                  "both_mn9_P2_ratio", "both_mn9_P2_verdict", "both_mn9_P3_ratio", "both_mn9_P3_verdict"):
            rec[c] = o[c]
        per_run.append(rec)

    def col(name, rows=per_run):
        return np.array([float(r[name]) for r in rows])

    def kept(name, rows=per_run):
        return np.array([r[name].startswith("kept") for r in rows])

    fam1 = [s for s in ("bitter_inh", "bitter_exc", "ir94e_inh", "ir94e_exc") if sets[s][1]]
    fam2 = [s for s in sets if "_via_" in s]
    tests = []
    for fam, names in (("family 1", fam1), ("family 2", fam2)):
        m = 2 * len(names)
        for s in names:
            g = sets[s][0]
            e = OUTCOME[g]
            rho, p_rho = spearman_perm(col(s), col(f"{e}_ratio"))
            rrb, p_rrb = rank_biserial_perm(col(s), kept(f"{e}_verdict"))
            sk = [r for r in per_run if r["sugar_kept"] == "True"]
            rho_sk, _ = spearman_perm(col(s, sk), col(f"{e}_ratio", sk))
            rho2, p2 = spearman_perm(col(s), col(f"both_mn9_{e}_ratio"))
            rrb2, prrb2 = rank_biserial_perm(col(s), kept(f"both_mn9_{e}_verdict"))
            thr = 0.05 / m
            tests.append({"family": fam, "measure": s, "outcome": f"{e}_ratio", "n_runs": len(per_run),
                          "n_paths": len(sets[s][1]), "rho": rho, "p_rho": p_rho, "r_rb": rrb, "p_r_rb": p_rrb,
                          "n_kept": int(kept(f"{e}_verdict").sum()), "m": m, "threshold": thr,
                          "distinguishable": bool(p_rho < thr or (p_rrb is not None and p_rrb < thr)),
                          "rho_sugar_kept_runs": rho_sk, "n_sugar_kept_runs": len(sk),
                          "rho_both_mn9": rho2, "p_rho_both_mn9": p2, "r_rb_both_mn9": rrb2,
                          "p_r_rb_both_mn9": prrb2})
    controls = []
    for s in ("sugar_inh", "sugar_exc"):
        for target in ("P2_ratio", "P3_ratio", "sugar_rel_R0"):
            rho, p = spearman_perm(col(s), col(target))
            controls.append({"measure": s, "outcome": target, "rho": rho, "p_rho": p})
    return per_run, tests, controls


def write(per_run, tests, controls, selected, sets, direct, outcomes_sha):
    OUT.mkdir(exist_ok=True)
    with open(OUT / "by_run.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per_run[0]))
        w.writeheader()
        for r in per_run:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()})
    with open(OUT / "tests.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tests[0]))
        w.writeheader()
        for r in tests:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    with open(OUT / "controls.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(controls[0]))
        w.writeheader()
        for r in controls:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    topo = {}
    for g, d in selected.items():
        tot = d["total_inh"]
        topo[g] = {"selected": d["selected"], "total_inh_weight": tot,
                   "ranked_inh": [[x, w, w / tot] for x, w in d["ranked"]],
                   "share_top1": d["ranked"][0][1] / tot if d["ranked"] else None,
                   "share_top3": sum(w for _, w in d["ranked"][:3]) / tot if d["ranked"] else None}
    summary = {"by_run_q089_sha256": outcomes_sha, "runs": list(RUNS), "neurons": {"targets_mn9": list(MN9), **NEURONS},
               "direct_rows": {g: len(v) for g, v in direct.items()},
               "n_paths": {s: len(items) for s, (_, items) in sets.items()},
               "noise_free_weight": {s: sum(it[2] for it in items) for s, (_, items) in sets.items()},
               "intermediates": topo, "tests": tests, "controls": controls,
               "any_distinguishable": any(t["distinguishable"] for t in tests)}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-cache", action="store_true")
    a = ap.parse_args()
    groups = json.loads((Q089 / "data" / "neurons.json").read_text())["groups"]
    groups = {g: groups[k] for g, k in GROUPS.items()}
    NEURONS.update(groups)
    cache = OUT / "path_multipliers.json"
    outcomes, osha = read_outcomes()
    # PROTOCOL.md change 2: of A9-A16, only the draws Q-089 finished are used (stated in summary.json)
    RUNS[:] = [r for r in RUNS if r not in Q092 or r in outcomes]
    if a.from_cache:
        c = json.loads(cache.read_text())
        paths = {g: [tuple(p) for p in ps] for g, ps in c["paths"].items()}
        direct = c["direct"]
        fac = {run: {int(i): v for i, v in d.items()} for run, d in c["factors"].items()}
    else:
        log("start", scripts_sha256={"paths.py": sha256(Path(__file__))}, q089_by_run_sha256=osha)
        paths, direct = two_step_paths(*load_graph(), groups)
        sets, _ = path_sets(paths)
        fac = regenerate(sets)
        OUT.mkdir(exist_ok=True)
        cache.write_text(json.dumps({"note": "two-step paths (row g->X, row X->t, X, synapse product, sign of X) "
                                             "and the factors of their rows in each draw",
                                     "paths": paths, "direct": direct,
                                     "factors": {r: {str(i): v for i, v in d.items()} for r, d in fac.items()}}))
    if any(direct.values()):
        raise SystemExit(f"direct rows found: {direct}; the protocol assumed none")
    sets, selected = path_sets(paths)
    per_run, tests, controls = analyze(sets, selected, fac, outcomes)
    s = write(per_run, tests, controls, selected, sets, direct, osha)
    if not a.from_cache:
        log("analysis done", any_distinguishable=s["any_distinguishable"],
            results_sha256={p.name: sha256(p) for p in sorted(OUT.glob("*")) if p.is_file()})
    for t in tests:
        print(f"{t['measure']:>28} vs {t['outcome']}: rho {t['rho']:+.3f} (p {t['p_rho']:.4f}), "
              f"r_rb {t['r_rb'] if t['r_rb'] is None else round(t['r_rb'], 3)} (p {t['p_r_rb']}), "
              f"thr {t['threshold']:.4f} -> {'DISTINGUISHABLE' if t['distinguishable'] else 'no'}")
    for c in controls:
        print(f"control {c['measure']} vs {c['outcome']}: rho {c['rho']:+.3f} (p {c['p_rho']:.4f})")


if __name__ == "__main__":
    main()

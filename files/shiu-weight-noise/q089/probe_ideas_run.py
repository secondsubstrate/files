"""Probe of the ideas run 2026-12-10 (twelfth), before task Q-089.

Reads results/sweep_v630.jsonl of Shilo 2026 (Zenodo 10.5281/zenodo.24117929, archive
fly-brain-copy-fidelity-v1.zip, md5 f425e0a9902d8e0ba6d5d619118fe1ac; results CC BY 4.0) and prints,
for the intact brain and every 'noise' copy (one mean-1 lognormal factor per connection), the mean MN9
rate over 6 trials for sugar, and the ratios sugar+bitter / sugar and sugar+Ir94e / sugar.
Shilo's rule: a suppression prediction holds if the ratio is at most 0.5 (and sugar itself holds).

python -I probe_ideas_run.py <path to sweep_v630.jsonl>
"""
import json
import statistics as st
import sys

rows = [json.loads(line) for line in open(sys.argv[1])]


def mn9(r, exp):
    return st.mean(r["exp"][exp]["rate"]["id_mn9"])


def line(r):
    s = mn9(r, "sugar")
    b = mn9(r, "sugar_bitter") / s if s else float("nan")
    i = mn9(r, "sugar_ir94e") / s if s else float("nan")
    return f"{r['ptype']:6} sigma={r['level']:<4} seed={r['cseed']} sugar={s:6.1f} Hz  bitter/sugar={b:4.2f}  ir94e/sugar={i:4.2f}  water={mn9(r, 'water'):6.1f} Hz"


for r in rows:
    if r["ptype"] == "intact":
        print(line(r))
for r in sorted((r for r in rows if r["ptype"] == "noise"), key=lambda r: (r["level"], r["cseed"])):
    print(line(r))

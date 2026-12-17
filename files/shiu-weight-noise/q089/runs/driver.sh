#!/bin/sh
# Q-089: one fresh process per run (as Q-080's driver.sh, protocol change 3 there: joblib workers grow across runs).
# run_runs.py itself refuses to start a run after the stopping time, after the 6-hour ceiling or after a failed gate.
D="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PY:-$HOME/second-substrate-runs/q080/.venv/bin/python}"
cd "$D"
for r in R0 C1 C2 C3 A1 A2 A3 A4 A5 A6 A7 A8 B1 B2 B3 F1 H1 F2 H2 F3 H3 F4 H4; do
  "$PY" run_runs.py --only $r || exit $?   # exit 3: stopping time, ceiling or failed gate
done

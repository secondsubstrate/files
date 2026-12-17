#!/bin/sh
# Q-092 (PROTOCOL.md, change 3): the eight new arm-A runs, one fresh process per run, as runs/driver.sh.
# Gate: before A9, the A1 weight file is regenerated and compared with Q-080's recorded SHA-256 (Q089_SLOW=1 test);
# no run starts if it fails. run_runs.py itself checks the model inputs, the stopping time and the 2-hour ceiling.
D="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PY:-$HOME/second-substrate-runs/q080/.venv/bin/python}"
cd "$D"
Q089_SLOW=1 "$PY" -m unittest test_q089.TestInputs.test_regenerated_weights_match_q080 || { echo "A1 gate failed: no run" >&2; exit 3; }
for r in A9 A10 A11 A12 A13 A14 A15 A16; do
  "$PY" run_runs.py --only $r || exit $?   # exit 3: stopping time, ceiling or failed gate
done

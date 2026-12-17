#!/bin/sh
# One command: inputs, table, tests, power, positive control, main analysis.
#   ./run_all.sh            full run, including a fresh simulation of the model (about 2-3 hours on 9 cores;
#                           random, unseeded input, so its rates differ slightly from ours)
#   REPLAY=1 ./run_all.sh   no simulation: the control check is repeated from our accepted rates
#                           (results/positive_control_rates.csv, SHA-256 in the manifest); minutes
# Needs Python 3.12 with requirements.txt installed as `python3`, or set PY.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY inputs.py
$PY build_table.py
$PY -m unittest test_q032
$PY power.py
if [ "${REPLAY:-0}" = "1" ]; then
  $PY positive_control.py replay
  Q032_REPLAY=1 $PY analysis.py
else
  $PY positive_control.py run --n-proc "${N_PROC:-9}"
  $PY positive_control.py check
  $PY analysis.py
fi

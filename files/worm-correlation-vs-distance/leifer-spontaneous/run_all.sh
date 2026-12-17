#!/bin/sh
# Q-084c: inputs (pinned) -> tests -> analysis. Needs the inputs of Q-084 and Q-084b in their folders (run their
# run_all.sh or inputs.py first). Set PY to choose Python (numpy, scipy, h5py; see ../q-084b-*/requirements.txt).
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY inputs.py
$PY -m unittest test_q084c
nice -n 15 $PY analysis.py | tee run.log

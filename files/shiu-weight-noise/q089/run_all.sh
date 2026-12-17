#!/bin/sh
# Q-089: the tests, then the analysis from the published per-run MN9 spike counts (results/runs/*.csv).
# A few seconds; no simulation. Needs Python 3.12 with numpy and pandas (Q-080's requirements.txt) as `python3`, or set PY.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q089
$PY analyze.py

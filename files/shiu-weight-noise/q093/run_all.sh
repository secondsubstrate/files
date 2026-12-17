#!/bin/sh
# Q-093: the tests, then the analysis from the cached inputs (Q-091's results/path_multipliers.json and this folder's
# results/path_targets.json). A few seconds; no simulation. Needs Python 3.12 with numpy, pandas and scipy (Q-080's
# requirements.txt) as `python3`, or set PY. To re-read the path targets from the authors' connectivity file (see
# README): $PY analysis.py
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q093
$PY analysis.py --from-cache
$PY oos_q092.py   # Q-092: the preregistered out-of-sample test on A9-A16

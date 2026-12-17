#!/bin/sh
# Q-091: the tests, then the analysis from the cached path factors (results/path_multipliers.json). A few seconds; no
# simulation. Needs Python 3.12 with numpy, pandas and scipy (Q-080's requirements.txt) as `python3`, or set PY.
# To regenerate the factors from the seeds instead (needs the authors' connectivity file, see README): $PY paths.py
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q091
$PY paths.py --from-cache

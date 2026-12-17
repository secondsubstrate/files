#!/bin/sh
# Q-083c: tests -> analysis. data/neuron_sign.csv is committed; to rebuild it: $PYA signs.py (needs pyarrow and
# Q-032's connectivity file in external/, SHA-256 checked). Minutes on one core.
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY ../q-083-shiu-screen-distance/inputs.py
$PY -m unittest test_q083c
nice -n 15 $PY analysis.py

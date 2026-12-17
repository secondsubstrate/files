#!/bin/sh
# Q-083b: inputs (Q-083 annotation tables, SHA-256 checked) -> tests -> analysis. Minutes on one core.
# data/synapses_subset.csv.gz is committed; to rebuild it from the remote file: $PYA fetch_synapses.py
# (needs pyarrow; reads about 1 GB of column chunks by HTTP range).
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY ../q-083-shiu-screen-distance/inputs.py
$PY -m unittest test_q083b
nice -n 15 $PY analysis.py

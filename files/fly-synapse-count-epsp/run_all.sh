#!/bin/sh
# One command: unit tests, FlyWire counts (needs pandas + pyarrow), then the analysis. Seconds once inputs are present.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q082
$PY flywire_counts.py
$PY analysis.py

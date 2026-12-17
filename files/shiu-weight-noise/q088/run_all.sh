#!/bin/sh
# Tests, then the analysis (a few minutes on one core; no network).
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q088
nice -n 19 $PY analysis.py

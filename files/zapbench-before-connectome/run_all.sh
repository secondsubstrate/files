#!/bin/sh
# One command: tests, download (about 4.6 GB, skipped if data/ is present), baselines, tables.
# Set PY to choose the interpreter (Python 3.10+ with numpy).
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q031
$PY fetch_data.py
$PY baselines.py
$PY analysis.py
$PY -m unittest test_q031

#!/bin/sh
# One command: tests, then the analysis (downloads two Source Data files, checks their SHA-256). A few seconds.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q078
$PY analysis.py

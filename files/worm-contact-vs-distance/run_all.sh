#!/bin/sh
# One command: pinned inputs, tests, analysis (about a minute). Set PY to choose the interpreter.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY inputs.py
$PY -m unittest test_q037
$PY analysis.py

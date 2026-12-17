#!/bin/sh
# One command: pinned inputs, tests, analysis (about 1 minute). Set PY to choose the interpreter.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY inputs.py
$PY -m unittest test_q030
$PY analysis.py

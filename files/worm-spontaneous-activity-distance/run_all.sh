#!/bin/sh
# One command: pinned inputs, tests, analysis (about two minutes after the downloads). Set PY to choose the interpreter.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY inputs.py
$PY -m unittest test_q075
$PY analysis.py

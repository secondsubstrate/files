#!/bin/sh
# One command: pinned inputs (523 MB download the first time), tests, analysis. Set PY to choose the interpreter.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY inputs.py
$PY -m unittest test_q077
$PY -m unittest test_surrogates
$PY analysis.py
$PY surrogate_analysis.py

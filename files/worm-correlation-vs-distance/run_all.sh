#!/bin/sh
# One command: inputs of Q-084 and of this task (pinned, SHA-256 checked; about 870 MB the first time), tests, analysis.
# Needs Julia with JLD2 for the label export: JULIA="julia --project=<env>" (see README). Set PY to choose Python.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY ../q-084-worm-correlation-vs-distance/inputs.py
$PY inputs.py
$PY -m unittest test_q084b
$PY analysis.py

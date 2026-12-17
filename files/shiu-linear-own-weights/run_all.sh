#!/bin/sh
# One command: inputs, type table, tests, main analysis (a few minutes; no model simulation).
# The positive control is the one accepted in Q-032: linear_analysis.py checks that its manifest matches
# the current type table, inputs and accepted rates, and does not repeat the simulation.
# Needs Python 3.12 with requirements.txt installed as `python3`, or set PY.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
if [ -d q032 ]; then Q032=q032; else Q032=../q-032-shiu-screen-baselines; fi
$PY "$Q032/inputs.py"
$PY "$Q032/build_table.py"
$PY -m unittest test_q043
$PY linear_analysis.py

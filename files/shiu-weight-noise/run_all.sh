#!/bin/sh
# One command: the 17 tests, then the flip analysis from the published per-draw spike counts
# (results/draws/*.csv). A few seconds; no model simulation. Needs Python 3.12 with numpy and pandas
# (requirements.txt) as `python3`, or set PY.
# To rerun the simulations themselves (14 draws of about two hours each on nine cores; the model's random
# input is unseeded, so the spike counts will differ): delete results/draws/*.csv, then `$PY run_draws.py`.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q080
$PY analyze.py

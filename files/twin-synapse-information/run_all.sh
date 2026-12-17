#!/bin/sh
# One command: unit tests, then the analysis. First run downloads (through the Q-085 code) the Bartol tarball
# (545 MB; BARTOL_TARBALL=<path> to reuse a copy) and the Dorkenwald CSV, and here the 0.2 MB S1 Data of
# Dvorkin and Ziv 2016; all SHA-256 checked.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q086
$PY analysis.py
$PY -m unittest test_q086b
$PY addendum_b.py      # addendum B (Q-086b), about 3 minutes
$PY -m unittest test_q086c
$PY addendum_c.py      # addendum C (Q-086c), about 1.5 minutes; downloads 1.8 MB (PLoS) + 0.1 MB (GitHub) + 24 skeletons (CATMAID, Virtual Fly Brain)

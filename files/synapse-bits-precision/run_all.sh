#!/bin/sh
# One command: unit tests, then the analysis. First run downloads the authors' 545 MB tarball (set
# BARTOL_TARBALL=<path> to use a copy you have) and a 0.3 MB CSV from Zenodo, and checks their SHA-256.
# After the download, about 15 seconds.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY -m unittest test_q085
$PY analysis.py

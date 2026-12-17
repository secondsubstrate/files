#!/bin/sh
# Q-083: inputs (pinned, SHA-256 checked) -> tests -> analysis. About 2 minutes on one core.
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY inputs.py
$PY -m unittest test_q083
$PY analysis.py

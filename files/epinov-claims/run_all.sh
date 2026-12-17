#!/bin/sh
# One command: rebuild the registry table, the list of saved copies and the summary, then the tests (quotations included).
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY registry_history.py
$PY saved_texts.py
$PY summary.py > /dev/null
$PY quotes.py
$PY -m unittest test_q079

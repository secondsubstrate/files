#!/bin/sh
# Download the six consent-form PDFs, check their SHA-256 against sources/SHA256SUMS and extract the text
# that check_table.py compares the quotes with (pdftotext -layout, Poppler). The extracted texts are not
# republished on the site; this script rebuilds them from the banks' own PDFs.
# Note: icahn.mssm.edu answered 403 to a browser User-Agent on 2026-12-07; the default curl User-Agent worked.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$here/sources/pdf"
cd "$here/sources/pdf"
tail -n +2 "$here/data/forms.csv" | python3 -c '
import csv, sys
for r in csv.reader(sys.stdin):
    print(r[5].replace(".txt", ".pdf"), r[6])' | while read -r name url; do
  curl -sSL -o "$name" "$url"
done
shasum -a 256 -c "$here/sources/SHA256SUMS"
for f in *.pdf; do pdftotext -layout "$f" "../${f%.pdf}.txt"; done
echo "texts written to $here/sources/"

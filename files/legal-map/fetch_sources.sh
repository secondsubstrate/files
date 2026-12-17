#!/bin/sh
# Re-download the official texts into a scratch folder and the compilation PDF into sources/pdf/ (not in git); check its SHA-256.
# The .txt files in sources/ were made from these downloads (HTML -> text; PDF -> pdftotext); see their headers.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$here/sources/pdf"
curl -sSL -o "$here/sources/pdf/oar830-compilation-2026.pdf" "https://secure.sos.state.or.us/oard/viewCompDocument.action?compDocRsn=1639"
(cd "$here/sources/pdf" && shasum -a 256 -c "$here/sources/SHA256SUMS.check")
echo "ok; HTML sources: https://www.oregonlegislature.gov/bills_laws/ors/ors692.html, ors097.html; https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=3722 and 3724"

#!/usr/bin/env python3
"""Q-111: extract 'Burden on family, friends/caregivers' and 'Financial implications of
treatment' rows from Oregon and Washington Death with Dignity Act annual reports.

Usage: python3 -I extract.py SRC_DIR OUT_CSV
SRC_DIR holds pdftotext -layout copies: or_year{1..28}.txt, wa_{2009..2024}.txt.
For each calendar year the value is taken from the LATEST report that gives that year
in a separate column (RULE.en.md, step 3); the value from the year's own report, if
different, is kept in first_report_n / first_report_pct.
"""
import csv, re, sys
from pathlib import Path

OR_URL = "https://www.oregon.gov/oha/PH/PROVIDERPARTNERRESOURCES/EVALUATIONRESEARCH/DEATHWITHDIGNITYACT/Documents/year{}.pdf"
WA_URL = {y: f"https://doh.wa.gov/sites/default/files/legacy/Documents/Pubs/422-109-DeathWithDignityAct{y}.pdf" for y in range(2009, 2019)}
WA_URL[2016] = "https://doh.wa.gov/Portals/1/Documents/Pubs/422-109-DeathWithDignityAct2016.PDF"
WA_URL.update({2019: "https://doh.wa.gov/sites/default/files/2022-02/422-109-DeathWithDignityAct2019.pdf",
               2020: "https://doh.wa.gov/sites/default/files/2022-02/422-109-DeathWithDignityAct2020.pdf",
               2021: "https://doh.wa.gov/sites/default/files/2022-11/422-109-DeathWithDignityAct2021.pdf",
               2022: "https://doh.wa.gov/sites/default/files/2023-10/422-109-DeathWithDignityAct2022.pdf",
               2023: "https://doh.wa.gov/sites/default/files/2025-01/422-109-DeathWithDignityAct2023.pdf",
               2024: "https://doh.wa.gov/sites/default/files/2026-02/422-109-DeathWithDignityAct2024.pdf"})

# Calendar years given in separate columns, in column order, per report.
OR_COLS = {3: [2000, 1999, 1998]}
for i in range(4, 22):
    OR_COLS[i] = [1997 + i]           # year4 -> 2001 ... year21 -> 2018
for i in range(22, 29):
    OR_COLS[i] = [1997 + i, 1996 + i]  # year22 -> 2019, 2018 ...
WA_COLS = {2009: [2009], 2010: [2010, 2009], 2011: [2011, 2010, 2009], 2012: [2012, 2011],
           2013: [2013, 2012], 2014: [2014, 2013], 2015: [2015, 2014], 2016: [2016, 2015, 2014],
           2017: [2017, 2016, 2015], 2018: [2018, 2017, 2016]}
for y in range(2019, 2025):
    WA_COLS[y] = [y]

NUM = r"(<?\d[\d,]*|-)"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def or_header_ns(text):
    """Oregon: the column Ns of the table header nearest above the burden row."""
    lines = text.splitlines()
    k = [j for j, l in enumerate(lines) if re.match(r"\s*Burden on family", l)][-1]
    for j in range(k, max(0, k - 400), -1):
        ns = re.findall(r"N\s*=\s*([\d,]+)", lines[j])
        if ns:
            return [int(x.replace(",", "")) for x in ns]
    return []


def wa_denominator(text, year):
    """Washington, own-year report: number of decedents with concern data, as the report states it
    (the note that follows the end-of-life concerns table)."""
    lines = text.splitlines()
    k = [j for j, l in enumerate(lines) if re.search(r"Burden on family,", l)][-1]
    t = norm(" ".join(lines[max(0, k - 25):k + 60]))
    after = norm(" ".join(lines[k:k + 60]))
    m = re.search(r"data (?:are|were) available for (\d+) of the (\d+) participants in " + str(year) + r" who died", after)
    if m:
        return m.group(1), f"After Death Reporting form data available for {m.group(1)} of {m.group(2)} participants who died (own report)"
    m = re.search(r"End of [Ll]ife [Cc]oncerns.{0,900}?Total\s*\d*\s+(\d+)\s+--", t)
    if m:
        return m.group(1), "'Total' row of the end-of-life concerns table (own report)"
    m = re.search(r"After Death Reporting Forms?\s+for (\d+) participants", norm(text))
    if m:
        return m.group(1), "After Death Reporting Forms received (own report, summary); the table does not state its denominator"
    return "", "not stated"


def find_row(text, label_re, ncols, pct_has_parens):
    """Return (row_text, [(n, pct), ...]) for the first matching table row."""
    lines = text.splitlines()
    for k, line in enumerate(lines):
        if not re.search(label_re, line):
            continue
        # a label may wrap: join with the next two lines
        chunk = norm(" ".join(lines[k:k + 3]))
        if pct_has_parens:
            pairs = re.findall(r"(\d[\d,]*)\s*\((\d+(?:\.\d+)?|-)\)|(\d[\d,]*)\s+-(?=\s|$)", chunk)
            vals = []
            for a, b, c in pairs:
                vals.append((a, b) if a else (c, "-"))
        else:
            m = re.search(label_re + r"[^\d<]*(.*)$", chunk)
            if not m:
                continue
            toks = re.findall(r"<?\d[\d,.]*%?", m.group(1))
            # suppressed cell with a footnote marker, e.g. '<10 16 <5.0' (Washington 2021)
            if len(toks) >= 3 and toks[0].startswith('<') and toks[2].startswith('<'):
                toks = [toks[0], toks[2]] + toks[3:]
            vals = [(toks[j], toks[j + 1].rstrip('%')) for j in range(0, 2 * ncols if len(toks) >= 2 * ncols else 0, 2)]
        if len(vals) >= ncols:
            return norm(line), vals[:ncols]
    return None, []


def who(state, year):
    if state == "Oregon":
        if year <= 2005:
            return "attending physician; reporting forms and physician interviews (reports for 1998-2005)"
        return "attending physician; required reporting forms (physician follow-up questionnaire)"
    pop = "; counts participants who died, including some who did not ingest the medication"
    if year <= 2022:
        return "attending physician; After Death Reporting Form" + pop
    return "attending medical provider (amendment in effect July 2023 allows e.g. physician assistants); After Death Reporting Form" + pop


def wording(state, year):
    if state == "Oregon":
        return "Burden on family, friends / caregivers" if year <= 2000 else "Burden on family, friends/caregivers"
    return "Burden on family, friends, or caregivers" if year == 2021 else "Burden on family, friends/caregivers"


# Earlier Oregon reports that also give 1998 or 1999 but are superseded by the third report (year1, year2).
EARLIER = {("Oregon", 1998): 2, ("Oregon", 1999): 1}

NOTES = {
    ("Oregon", 1998): "Value from the third report (2001), the latest giving 1998 separately; the first report gave 2 of 15 (13%), the second 2 (13%) of 16. The third report's footnote: physician reports of this concern increased over 1998-2000 (Cochran-Armitage trend test, P<0.001). Affirmative answers only.",
    ("Oregon", 1999): "Value from the third report (2001); the second report gave the same 7 (26%) of 27.",
    ("Oregon", 2015): "Header N=132 deaths; percentage excludes unknowns.",
    ("Oregon", 2022): "Revised down in the next report (129/46.4% -> 133/43.8%).",
    ("Oregon", 2025): "Final year: not yet revised by a later report.",
    ("Washington", 2009): "Law in force from 5 March 2009.",
    ("Washington", 2015): "Own report: 105 (52%); the 2016 and 2017 reports give 96 (48%) for 2015. The change is not explained in the reports.",
    ("Washington", 2019): "The published share (57.6%) implies about 255 decedents with data; the table's 'Total' row (279) does not match it.",
    ("Washington", 2021): "Financial count suppressed (<10) for confidentiality.",
    ("Washington", 2024): "Last report: the state paused annual statistical reporting after the 2025 legislative session; a final report covers 2024.",
}


def main(src, out):
    src = Path(src)
    rows = {}  # (state, year) -> list of (report_key, n, pct, fin_n, fin_pct, row)
    for i, years in OR_COLS.items():
        t = (src / f"or_year{i}.txt").read_text(errors="replace")
        brow, b = find_row(t, r"^\s*Burden on family", len(years), True)
        frow, f = find_row(t, r"Financial implications( of)?", len(years), True)
        ns = or_header_ns(t)
        for j, y in enumerate(years):
            den = (str(ns[j]), "column N of the report's table (people who died after ingesting the medication); percentages exclude unknowns")
            rows.setdefault(("Oregon", y), []).append((f"year{i}.pdf", OR_URL.format(i), b[j][0], b[j][1], f[j][0] if f else "", f[j][1] if f else "", brow, den))
    for r, years in WA_COLS.items():
        t = (src / f"wa_{r}.txt").read_text(errors="replace")
        brow, b = find_row(t, r"Burden on family,", len(years), False)
        frow, f = find_row(t, r"Financial(?: implications)?", len(years), False)
        own = wa_denominator(t, r)
        for j, y in enumerate(years):
            den = own if y == r else ("", "")
            rows.setdefault(("Washington", y), []).append((f"DeathWithDignityAct{r}.pdf", WA_URL[r], b[j][0], b[j][1], f[j][0] if f else "", f[j][1] if f else "", brow, den))
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["state", "year", "report", "report_url", "burden_n", "burden_pct", "reported_denominator", "denominator_basis",
                    "financial_n", "financial_pct", "share_matches_denominator", "first_report", "first_report_burden_n", "first_report_burden_pct",
                    "reports_giving_year", "who_reports", "item_wording", "wording_changed", "note"])
        for (st, y) in sorted(rows, key=lambda k: (k[0], k[1])):
            lst = rows[(st, y)]
            # latest report = the one with the largest index (Oregon year number / WA report year)
            key = lambda e: int(re.search(r"(\d+)\.pdf", e[0], re.I).group(1))
            latest = max(lst, key=key)
            first = min(lst, key=key)
            fr = first if (first[2], first[3]) != (latest[2], latest[3]) else ("", "", "", "")
            n = int(latest[2].replace(",", ""))
            if (st, y) == ("Oregon", 2001):
                den, basis = "17", "table header: 'End of life concerns (available for 17 patients in 2001)' of N=21 deaths"
            elif st == "Oregon":
                den, basis = latest[7]
            else:  # Washington: the denominator is stated only in the year's own report
                den, basis = [e for e in lst if key(e) == y][0][7]
                if key(latest) != y and den:
                    basis += f"; value taken from the {key(latest)} report, whose denominator for this year is not stated"
            match = "" if not den else ("yes" if abs(n * 100 / int(den) - float(latest[3])) <= 1 else "no")
            w.writerow([st, y, latest[0], latest[1], n, latest[3], den, basis, latest[4].replace(",", ""), latest[5], match,
                        fr[0], fr[2].replace(",", "") if fr[0] else "", fr[3] if fr[0] else "", len(lst) + EARLIER.get((st, y), 0),
                        who(st, y), wording(st, y), "no (punctuation only)", NOTES.get((st, y), "")])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

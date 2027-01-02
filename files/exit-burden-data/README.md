# "Burden on family, friends/caregivers": what the Oregon and Washington reports record, year by year

Oregon (from 1998) and Washington (from 2009) publish yearly summaries of the end-of-life concerns that attending clinicians reported for people who died under their assisted-dying laws. Oregon counts people who died after taking the medication; Washington counts participants who died, including some who never took it. Reports are not complete for every death (for example, Oregon 2001: concerns available for 17 of 21 patients). This bundle collects one item of those summaries, "Burden on family, friends/caregivers" (and, alongside it, "Financial implications of treatment"), for every year: 28 years for Oregon (1998-2025) and 16 for Washington (2009-2024). Used in the reply to Objection 1 of the essay [The right to leave](/articles/right-to-leave/) and in registry records SS-0092 and SS-0093. Task Q-111, 13 December 2026.

## Files

- `RULE.en.md`: English edition of the rule, committed to our repository before any figure was extracted (see the caveat in the file).
- `search_log.md`: the search for prior work and what was used, with reasons.
- `table.csv`: one row per state and year: report used and its address, count and share for "burden", the denominator as the report gives it and what it is (`denominator_basis`; for Washington years taken from a later report, the denominator stated in the year's own report), whether the published share matches that denominator, count and share for "financial implications", the value in the year's own report where a later report revised it, who reports the concerns, the exact wording of the item, notes.
- `canada.csv`: a comparable item in Canada's reports; separate, and without values, because the primary reports could not be read (see `search_log.md`).
- `slopes.md`: output of `compute.py` on `table.csv`.
- `extract.py`: how `table.csv` was extracted from text copies of the reports (`pdftotext -layout`); the text copies are not republished.
- `compute.py`, `test_compute.py`: slopes and their test (`python3 -I test_compute.py`; Python 3 standard library only).
- `saved_texts.csv`: SHA-256, size, address and date of our copy of each source. We do not republish the reports; the hash identifies our copy.

## What the table shows

| | Oregon | Washington |
|---|---|---|
| First year | 1998: 2 of 16 (12%) | 2009: 10 (23%) |
| Highest | 2000: 17 of 27 (63%) | 2012: 63 (63%) |
| Last year | 2025: 159 (39.8%) | 2024: 252 (43%) |
| All years, as printed in Oregon's 2025 report | 1,686 of 3,691 (45.7%), 1998-2025 | not given by the reports |
| Slope, whole series | +0.72 percentage points a year | +0.85 |
| Slope, last six years | 2020-2025: -3.01 | 2019-2024: -2.65 |

The yearly rows of `table.csv` add up to 1,665 of 3,647 for Oregon, not to the report's total. See Table 1, page 16, Total column (source OR28 in `saved_texts.csv`). To recompute the slopes, run `python3 -I compute.py table.csv`. It prints the table in `slopes.md`.

- In both states the share has risen over the whole period and fallen over recent years; a straight line through all years and one through the last six point in opposite directions. The early Oregon years rest on small numbers (16-27 deaths a year).
- Jones, Paton and Rutaquio (*South Med J* 2026), analysing Oregon 1998-2024 and Washington 2009-2023, found a significant upward trend in both states and read it as "consistent with the claim that changing the law could have an adverse effect on the social perception and the self-perception of those who received care". That reading is theirs; they also write that "it is not possible to deduce ethical conclusions" from their results.
- Some years are revised by the next report (for example, Oregon 2022: 46.4% in the 2022 report, 43.8% in the 2023 report; Washington 2015: 52% in its own report, 48% in the next two).

## What it does not show

- **Not a cause of death and not evidence of pressure.** The item is a concern the clinician reported, with "don't know" counted as no (Oregon), and several concerns can be reported for one person.
- **No comparison group.** These annual series contain no comparison group that would show how the availability of an exit affects otherwise comparable people, so they cannot show whether the mere availability of an exit makes people feel they must justify going on (Velleman's objection). (Oregon's first report did compare 15 cases with 43 controls; it is not part of these series.)
- **Who reports changed slightly.** Oregon's early reports also drew on interviews with physicians; Washington allowed other attending providers (for example, physician assistants) from July 2023, when an amendment passed in April 2023 took effect.
- **Not about copies.** These are terminally ill people with a prognosis of six months or less. A copy whose running someone pays for, and which could pause instead of ending, is a different case; the figures are a measured analogy, not evidence about copies.
- We take no position on assisted-dying laws.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder and check them:

```sh
BASE=https://secondsubstrate.org/files/exit-burden-data
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Note (2 January 2027)

"What the table shows" now says that the total for all years comes from Oregon's 2025 report and differs from the sum of the yearly rows, and gives the command for the slopes. No code, data file, result or conclusion changed.

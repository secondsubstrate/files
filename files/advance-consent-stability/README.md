# How often people change a decision made in advance: published figures from three neighbouring areas

Nine published works with figures on how often people change a decision made in advance: (a) end-of-life treatment preferences and written directives, (b) consent to biobanks and its withdrawal, (c) organ donor registration. Used in section 3 of the essay [The right to leave](/articles/right-to-leave/) and in registry records SS-0085 to SS-0087. Task Q-105, 12 December 2026.

## Files

- `PROTOCOL.en.md`: English edition of the inclusion rule. The rule was committed to our repository before the table was compiled; the headline figures of the two reviews were already known (see the caveat in the file).
- `search_log.md`: what we searched, what we included and what we left out, with reasons.
- `table.csv`: one row per work: source, who was asked, consent to what, interval, share who changed, direction, capacity at re-ask, kind of change (stated answer or formal change of record), a verbatim quotation and where it is.
- `saved_texts.csv`: SHA-256, size, address and date of our saved copy of each source. We do not republish other authors' texts; the hash identifies our copy and is not a way to verify a new download.
- `preservation-cancellations.csv`: supplement of 18 December 2026, one row of annual membership cancellations from a preservation organization's own reports, kept outside `table.csv` (see below).

## What the table shows

- Stated preferences about end-of-life treatment are mostly but not always stable, and how stable depends on who is asked and how: in 17 of 24 studies with extractable data in a 2014 review more than 70% of preferences were stable; in 10 of 25 studies of seriously ill adults in a 2025 review at least half of patients changed.
- Recorded decisions change too, at rates that differ widely between decisions, populations and periods: 159 of 57,021 participants withdrew from the Mayo Clinic Biobank during its enrolment; Swedish registers recorded withdrawal of an earlier consent for about 1 in 19,000 laboratory referrals a year (referrals, not persons); fewer than 1% of registered organ donors removed themselves when asked to reconsider in a study; 114 of 1,174 patients of one health system had different donor designations, in either direction, on two identity documents about 3.5 years apart.
- Stated answers about one biobank option changed for 40% of Mayo Clinic Biobank donors asked again, in a sample built to over-represent those who had chosen the less common answer.
- These figures come from different decisions and settings and are not comparable with one another.

## What it does not show

- None of these works is about brain preservation, a scan or a copy. They are analogies.
- A changed answer in a survey and a formal withdrawal are different things; the table says which each row is.
- The populations are particular: directive holders recruited through two associations, patients of one health system (randomly sampled within it), donors of one biobank, volunteers in a laboratory, one country's laboratory referrals.
- How often people change their minds does not settle whose decision should count, the earlier or the later one.
- The search was not exhaustive (see `search_log.md`).

## Supplement, 18 December 2026 · Membership cancellations

[One additional row](preservation-cancellations.csv) records annual cancellations from Alcor’s own membership reports. We kept it separate because the inclusion rule for the nine works requires peer review for data from preservation services.

We found annual counts for six years (2006–2011) in a targeted, not exhaustive, search covering 2006–2025. Before collecting, we had required at least ten comparable years for any comparison with the nine works, so we stopped there. Each year column gives a count of events. Blank cells mean unknown. We kept the 74 terminations reported for 2017 separate because we could not establish that they counted the same events.

Some memberships ended over unpaid fees. These counts cannot tell us how many people withdrew consent. See [SS-0095 and the six annual sources](/registry/#SS-0095).

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/advance-consent-stability
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

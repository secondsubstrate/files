# Search log, task Q-111 (13 December 2026)

## Prior work (step 1)

- OpenAlex, works citing Velleman, "Against the Right to Die" (*J Med Philos* 1992; OpenAlex W2114052918): 116 records. By title, none concerns digital minds, emulations, uploads or copies. The one with "AI" in its title (AIES 2026, doi:10.1609/aies.v9i2.43233) is about how AI systems affect human agency.
- OpenAlex full-text search, seven queries (digital minds / emulation / mind uploading / AI welfare with right to exit, right to die, self-perceived burden, assisted dying), first 10 records each. Nearest: *AI Rights with an Off-Switch* (arXiv:2610.24782; already cited in the essay) and "Is there a tension between AI safety and AI welfare?" (*Philosophical Studies* 2025), neither using these data.
- Web search, two queries. Nearest: "'Alive by default': an exploration of Velleman's unfair burdens argument" (*Bioethics* 2019, doi:10.1111/bioe.12677), the 2026 trend paper and its blog summary, a 2019 report of the US National Council on Disability: all about people, none about copies or digital minds.
- Result: no work found that applies these data to digital minds. The search was not exhaustive (titles and excerpts, not full texts).

## Sources (steps 2-3)

- **Oregon:** all 28 annual reports (`year1.pdf` to `year28.pdf`, oregon.gov). The third report (2001) is the latest that gives 1998 and 1999 separately, so under the rule it supersedes the first two for those years. The first report gave 2 of 15 (13%) for 1998 (alongside a comparison with controls); the second gave 2 (13%) of 16 for 1998 and 7 (26%) of 27 for 1999 from physicians (separately from family interviews); the third gives 2 (12%) of 16 and 7 (26%) of 27. The earlier values are kept in the notes of `table.csv`. From 2018 each year appears in two reports; the later is used.
- **Washington:** the 16 annual reports for 2009-2024 listed on doh.wa.gov. Washington's table counts participants who died, including some who never took the medication. The 2024 report is the last: the state paused annual statistical reporting after the 2025 legislative session. Reports for 2010-2018 repeat earlier years; the latest report giving a year is used.
- **Threshold:** the item "Burden on family, friends/caregivers" has the same wording, apart from punctuation, in all 28 Oregon years.
- **Trend paper:** Jones DA, Paton D, Rutaquio P, *South Med J* 2026;119(6):281-287, doi:10.14423/SMJ.0000000000001978 (full text on the journal's page). Its data: Oregon 1998-2024, Washington 2009-2023, 6,853 deaths; each year updated from the following year's report, as here.
- **Canada:** a comparable item exists ("Perceived burden on family, friends or caregivers", reported by the practitioner as part of the person's suffering), but the population differs (all recipients of medical assistance in dying; from 2021 also people whose natural death is not reasonably foreseeable). The government pages could not be downloaded on 13 December 2026 (refused by our downloader, the web reader unavailable), so under the rule `canada.csv` gives no values. Not combined with the US data, not in the slopes, not in the essay.
- A secondary retelling (59% for Oregon 2019 in a 2020 article in *The BMJ* (doi:10.1136/bmj.m2919)) was not used; the primary reports give 59.0% (2019 report) and 59.2% (2020 report).

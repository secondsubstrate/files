# The original BRAIN CONNECTS projects

These files pair annual NIH awards for the first 11 BRAIN CONNECTS grants with the aims and timing in their original abstracts. The records cover fiscal years 2023–2026, with a check for fiscal 2027 on 25 December 2026.

[Article](https://secondsubstrate.org/articles/brain-connects-funding/) · [Project register](projects.csv) · [Counting rule](RULE.en.md)

Start with **projects.csv**. Each row gives a grant’s first and latest institution, nominal dollars by US fiscal year, total awards and two project end dates. A blank year means no record. Use the last two columns to open the initial abstract and latest record in NIH RePORTER. The column `check` describes what to look for. Only `abstract_deadline` captures timing stated in the abstract. A project end date is a reminder to check again.

## Repeat the count

Run `python3 count.py` in this folder (Python 3.9 or later, standard library only). The script prints the annual counts, amounts, comparison with the projection, dates and timing codes. It rebuilds projects.csv. Run `shasum -a 256 -c MANIFEST.sha256` afterwards to compare it with the supplied copy.

- [records.csv](records.csv) contains selected fields from 20 December 2026 (UTC). Of the 81 rows, 41 fall outside the original 11 grants and are included so you can check the selection. We kept investigator names only in the two rows used to verify the transfer from Baylor to Stanford. The 11 links in the [launch announcement](https://web.archive.org/web/20240201003547/https://www.ninds.nih.gov/news-events/highlights-announcements/nih-brain-initiative-launches-projects-develop-innovative-technologies-map-brain-incredible-detail) supply the order in `ninds_order`. The [NIH summary](https://www.nimh.nih.gov/research/research-funded-by-nimh/inside-nimh/2024-winter-inside-nimh) also gives the five-year projection of $150 million.
- [aims.csv](aims.csv) contains our reading of those 11 initial abstracts, with short phrases for locating the passages. The timing judgement is a human-readable input to the count. Read the linked abstracts to check it. The calls for [primate](https://grants.nih.gov/grants/guide/rfa-files/RFA-NS-22-047.html), [mouse](https://grants.nih.gov/grants/guide/rfa-files/RFA-NS-22-048.html) and [technology](https://grants.nih.gov/grants/guide/rfa-files/RFA-NS-22-049.html) projects give the maximum periods in Section II and require annual milestones in the application.
- [count.py](count.py) classifies each row. In [RePORTER](https://api.reporter.nih.gov/v2/projects/search), we searched for the phrase BRAIN CONNECTS in titles, terms and abstracts (`screen`), by the three opportunity numbers (`calls`) and by the 11 core grant numbers alone (`cohort`). We combined results by application ID. The core search keeps [a transfer](https://reporter.nih.gov/project-details/11159346) that the calls search misses. Two subprojects would double-count $596,492. No supplements qualified.
- [recheck.csv](recheck.csv) repeats the core search on 25 December 2026 UTC. Both downloads contain the same awards and no FY2027 records. The sum of direct and indirect costs exceeded the award amount in seven records on 20 December and eight on 25 December. Only the cost breakdown of [11175435](https://reporter.nih.gov/project-details/11175435) changed. We don’t know why. We used the award field throughout. The sums of the funding institutes’ totals (`ic_total`) agree with that field.

[Licence](LICENSE) for our work. NIH data and quotations remain subject to their source terms.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/brain-connects-funding
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

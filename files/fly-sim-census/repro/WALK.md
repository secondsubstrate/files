# Selection walk (protocol §4), done 2026-12-06 before any run

Rows in order of first public date (census C01–C71). Criteria: (a) downloadable code under a licence that permits running it; (b) a named command/script that regenerates a number; (c) nothing says the run needs a GPU cluster or more than 8 h on one machine; public data only.

| Row | Result of the walk |
|---|---|
| C01 | **selected** — MIT (LICENSE file is the MIT text; the GitHub API reports NOASSERTION), `run_conditions.py` ≈ 65 min per condition on a laptop |
| C02 | **selected** — MIT; commands listed in `experiments/README.md`; 5-s LIF runs ≈ 20–100 s on an M1 Max |
| C03 | skipped (a): no code linked in the record |
| C04 | skipped (a): no repository linked in abstract or comment |
| C05 | skipped (a): repository has no licence |
| C06 | skipped (a): no code (results "will be made available") |
| C07 | **selected** — MIT; `run_flylite.py`; one condition needs minutes (full Phase A grid ≈ 9 h, not needed) |
| C08 | **selected** — Zenodo record with code (MIT) and a reproduction pipeline; download of the 224 MB archive pending at walk time |
| C09 | **selected** — MIT; `evo_paper.py` + `check_shortcuts.py`; full set 55 GPU-h, but the target is generation 0, which the README says re-runs reproduce exactly |

Walk stopped at five.

## Notes added 2026-12-07, after the independent check

**How the 8-hour rule was read.** Criterion (c) was applied to the run needed for the target number, not to a work's full set of experiments: C07's full grid is estimated at 9 hours and C09's full set at 55 GPU-hours, but each target needed minutes. C01 has no abstract; its target was taken from the README summary, the only public statement of results.

**The walk above used dates that were later corrected.** The walk ordered rows by the date of the record we had found. The independent check found earlier versions of several Zenodo records, an earlier Zenodo deposit for C09, three works our searches missed (C72, C73, C75), one excluded work that should have been a row (C74), and one row (C56) whose first version predates the window. With the corrected dates (census.csv, `first_public`), the first rows in order are: C72 (4 Sep; missed in the first search; code availability unchecked during the original walk), C01 (16 Sep, selected), C03 (16 Sep, no code), C02 (selected), C09 (21 Sep, selected), C04 (no code linked), C05 (no licence), C06 (no code), C07 (24 Sep, selected), C08 (25 Sep, selected). The order of the five selected works changes (C09 now comes before C07), but no other row that passed the criteria comes before C08. If C72's code turned out to be public, licensed and runnable within the limits, it would have displaced C08 and nothing else. **Follow-up, 2026-12-07:** C72's v1 names a figshare item (10.6084/m9.figshare.33389446) for its data and code; on 2026-12-07 the DOI returned 404 and the figshare API did not find the item, and we found no other public code (GitHub, Zenodo and OSF searches). Applying criterion (a) with the evidence available on 7 December, we would skip C72; on that basis the corrected order gives the same five works. Whether code was accessible when the walk was run (6 December) cannot be established. We did not rerun the walk: the five attempts were chosen by the rule as it stood when they were run, and the backlog limits the task to five. (C37 briefly appeared earlier in the corrected order because its Zenodo concept begins with a 22 September release of the benchmark tool; the result the row reports first appears on 26 October, and the census uses that date.)

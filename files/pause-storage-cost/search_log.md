# Q-106: search log

All searches 12 December 2026.

## Step 1: novelty (before the inclusion rule)

We looked for any published work that sets estimates of data volume and storage price against keeping a paused emulation, or against a right to be paused and restarted.

- Keenable web search, three queries: (1) cost of storing a paused or archived whole brain emulation; (2) what Hanson's *The Age of Em* says about archived copies and storage; (3) pausing digital minds, the right to be restarted and storage cost (2020–2026). Found: Binder 2026 (already named in the task); the report's online cost calculator for brain-emulation projects (a calculator, not a published estimate; not included); a 2026 master's thesis that cites Collins et al. 2025 for "roughly $2B for storage costs of raw imaging data of a human brain" (we went to the original); Sandberg 2014, "Monte Carlo model of brain emulation development", which leaves storage out of its model because storage requirements are "very likely fulfilled many years before the corresponding processing requirements" (no figure); a technical report from an organisation we could not trace (not included); a news article (not included); Hanson's chapter summaries at ageofem.com ("Ems can afford to save archive copies at least every 5 subjective minutes"; "Slow retirement is very cheap"; no volumes or prices); Bostrom and Shulman's proposal of about 0.1% of the running budget for storing AI systems' state (already cited in the essay); a 2026 legal paper on reversible suspension of AI systems ("While data storage expenses are far from trivial", no figure); and normative essays on suspension and forks of AI systems, without storage costs.
- Keenable, two follow-up queries: Collins et al. 2025 (found: *Cell Reports Methods* 2025, PubMed 39970909, arXiv:2405.10488); Sandberg 2013, "Feasibility of Whole Brain Emulation" (Springer chapter; the figure "less than 2 × 10^16 bytes" is known to us only through an encyclopedia summary; no open copy found; not included).
- OpenAlex keyword search, first 10 records each: `brain emulation storage cost`, `whole brain emulation paused storage`, `mind uploading storage cost`, `emulation suspension right to restart`, `cost of human-level information storage`. No work on the cost of storing a paused emulation. The AI Impacts page is not indexed by OpenAlex, so works citing it could not be listed there.
- Conclusion: we found no published comparison of these estimates applied to keeping a paused emulation. The search read titles, snippets and open pages, and is not exhaustive.

## Step 2 onwards: sources (after the rule was committed)

- Binder 2026: the original page names Damon Binder as author; a copy on LessWrong was posted by another account and links to the original. The storage figure ($2.4B a year for 10 EB) is in an appendix section that the author says was drafted with an AI system.
- State of Brain Emulation Report 2025: two versions differ. The arXiv PDF assumes two bytes per voxel (human brain at 10 nm: 2–2.8 zettabytes); the PDF on the report's site, with its Executive Materials, assumes one byte (1–1.4 zettabytes). The 1–3 PB figure for the memory of a human brain simulation is in the site version's Executive Materials; we did not find it in the arXiv text we hold.
- Sandberg and Bostrom 2008, Table 8: the memory column is headed "Memory demands (Tb)" but the arithmetic shows terabytes (see our scorecard of the roadmap's hardware forecasts). The "earliest year, $1 million" column is about buying that much memory (RAM) to run the emulation, not about archive storage.
- AI Impacts: the page's metadata gives 23 July 2015 as its publication time; the page itself shows no date of its own.
- Our assumed archive price: Amazon S3 Glacier Deep Archive, "$0.00099 per GB-month", page read 12 December 2026.

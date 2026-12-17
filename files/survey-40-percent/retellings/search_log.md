# Q-036 search log

All searches run on 2026-12-07, after the protocol commit (`8dac65a`).

## Citing works

- OpenAlex `cites:W4411599495` (the article; the preprint DOI resolves to the same OpenAlex work): 5 works — `openalex_citing.json`. With a number: the physicians' article (C16). Without: Forensic Sciences 2025 (C38, abstract only), IJMS 2026 (C40), PNAS 2026 (C39, not retrievable), arXiv 2611.00186 (C37).
- Semantic Scholar citations of the DOI: 4 works, all in the OpenAlex list — `s2_citing.json`.

## Web (Keenable, top 20, published after 2024-11-01)

The ten queries of PROTOCOL.md section 3, in that order. No extra queries were needed: the results repeated heavily after the fourth query. Every distinct non-forum page that mentioned the survey or the physicians' follow-up was added to `candidates.csv` (C01–C42). Forum threads (Reddit, Hacker News) were seen and not collected (section 4: no social media). Mirrors and copies seen: Yahoo News (Futurism), digitalgroundmedia.com (Gizmodo), Lifeboat News (IFLScience), archyde.com (News-Medical), intotunes.com / downtowndallasnews.com / misryoum.com / Eurozine (New Humanist), NewsBreak (Discover).

## Retrieval

`fetch.py` (curl; the Internet Archive returned 429/403 for every request on this day) and, for pages that block curl, the Keenable page reader (`import_keenable.py`, raw responses not kept; the saved text is what the reader returned). PDFs from arXiv and OSF were converted with `pdftotext`. What was used for each text: `fetch_log.csv`.

## Added after the independent review (same day)

The reviewer found eligible texts the screening had missed: C38 and C39 were already candidates, but only an abstract (C38) or nothing (C39) had been retrieved, so their passages were not seen; C43 (the first author's short story, Substack; LessWrong linkpost C48) and C44 (MINT Research) were not in our results. C45 (CryoDAO) and C46 (Taipei Times, reprint of C03) were also pointed out. Ranked result lists for the ten queries were not saved, so which query returned which candidate cannot be reconstructed.

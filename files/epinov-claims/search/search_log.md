# Q-079 search log

All searches on **2026-12-08** (times are UTC+3). The protocol (`PROTOCOL.md`, commit `b88db82`, 15:55) was committed before any of them. Two working sessions: the first (15:55–16:14) downloaded the registry record, ran the database queries and saved 17 pages; the second (16:20–17:00) ran the Keenable queries of protocol sections 3–5, the conference abstract books and the remaining full texts, and built the tables. The first session did not log which Keenable queries led it to the 17 pages it saved; all of them were found again by the logged queries below (Deviation 2 in `PROTOCOL.md`).

## 1. Registry

| Place | Result |
|---|---|
| ClinicalTrials.gov API v2, `/api/v2/studies/NCT03643016` | saved as `registry/current.json`: status COMPLETED, start 2019-06-26, primary completion 2023-06-12 (actual), study completion 2023-06-12 (actual), enrolment 356 (actual), last update submitted 2026-11-17, posted 2026-11-20; `hasResults: false`; no references module (no publication linked to the record) |
| ClinicalTrials.gov history API, `/api/int/studies/NCT03643016/history` | answered 403; the history pages were used instead, as the protocol allows |
| ClinicalTrials.gov history pages, versions 1–4 (`?a=N&tab=history`) | saved as `registry/history_v1.html` … `history_v4.html` with their text; four versions exist (2018-08-21, 2022-10-03, 2022-11-04, 2026-11-17); comparison in `results/registry_history.csv` |
| WHO ICTRP, `trialsearch.who.int/Trial2.aspx?TrialID=NCT03643016` | the record mirrors ClinicalTrials.gov ("Last refreshed on: 30 November 2026", status Completed); every results field is empty (`search/ictrp_nct.html`) |
| EU Clinical Trials Register, search `EPINOV` | "Request Rejected" (`search/euctr_epinov.html`); CTIS not tried (needs an account for full search). The trial tests software, not a medicine, so it would not be expected in these EU registers; we state only that we could not search them |

## 2. Literature databases (first session, 15:58–15:59)

| Database | Query | Hits | What they are |
|---|---|---|---|
| PubMed | `NCT03643016` | 1 | Wang Q et al. 2023 (*Acta Epileptologica*), a review: trial "underway" |
| PubMed | `EPINOV` | 3 | the 2023 *Sci Transl Med* method paper (before the window), a 2021 atlas paper, Afnan et al. 2026 (funding acknowledgement only) |
| PubMed | `"virtual epileptic patient" AND (randomized OR randomised OR trial)`, 2023-01-01 to 2026-12-08 | 2 | no trial outcome |
| PubMed | `"virtual epileptic patient"`, 2024-01-01 to 2026-12-08 | 10 | titles and abstracts in `pubmed_abstracts.txt`; none reports a trial outcome |
| Europe PMC | `NCT03643016` | 18 | |
| Europe PMC | `EPINOV` | 47 | |
| Europe PMC | `"virtual epileptic patient" AND (randomized OR randomised OR trial)`, 2023–2026 | 28 | |
| Europe PMC | `"virtual epileptic patient"`, 2024–2026 | 58 | |
| HAL API | `EPINOV` | 35 | method and secondary papers; none reports the primary outcome |
| OpenAlex | `search=EPINOV` | 90 | same; none reports the primary outcome |

The 71 Europe PMC hits first published from 2023-06-12 were screened by `search/epmc_sentences.py`: of the 64 open full texts read, 27 name EPINOV or NCT03643016 in the body (every such passage is in `search/epmc_sentences.txt`) and 37 do not; 3 open full texts could not be fetched after three attempts (PMC12210390, PMC12453607, PMC12648176: Europe PMC answered with an error page or timed out; their titles are not about the trial), and 4 hits have no open full text (three preprints on modelling methods, and Riva et al., *Epilepsia* 2026, a commentary without an abstract whose publisher also refused our fetch). No full text or abstract reports a number for the primary outcome. Several are retellings (`candidates.csv`).

## 3. Keenable (second session, 16:25–16:45), top 10 each

Conference and general queries (protocol 3.4):

| Query | Relevant hits |
|---|---|
| `EPINOV trial results` | registry pages; EBRAINS/VBT news of 9 Dec 2025; openneuroscience EPINOV page; INS closing news (2023); HBP news (2019). No result |
| `EPINOV randomized trial virtual epileptic patient results seizure freedom` | Lancet Neurology comment (March 2023); Nature news (April 2023); retrospective VEP studies. No result |
| `EPINOV NCT03643016` | registry; AP-HM press release PDF (14 Nov 2023); INS closing. No result |
| `"EPINOV" essai résultats épilepsie` | AP-HM pages; ANR project page; 2018 launch documents. No result |
| `EPINOV trial abstract 2025` | EBRAINS Summit report (9 Dec 2025); EBRAINS news; Lemaréchal et al. 2024. No result |
| `EPINOV trial abstract 2026` | Frontiers review 2026; registry history page. No result |
| `virtual epileptic patient randomized controlled trial primary outcome` | registry; unrelated trials. No result |
| `EPINOV abstract Epilepsia supplement` | Brain Topography review 2026; INS project page. No result |
| `EPINOV virtual epileptic patient abstract`, site `aesnet.org` | AES abstracts on the VEP, one of them (2021) on the trial's design; none on EPINOV's outcome; the AES abstract search itself needs a browser session and was not queried directly |

Institutions (protocol 3.5), query `EPINOV` with the site filter:

| Site | Relevant hits |
|---|---|
| `ap-hm.fr` | closing news and press release (14 Nov 2023); 2018–2020 documents |
| `univ-amu.fr` | CRMBM closing news (16 Nov 2023); 2018 news; a thesis page (undated) |
| `ins-amu.fr` | closing news (15 Nov 2023); project pages (undated); VB-Tech job posting (7 Jul 2026) |
| `ebrains.eu` | news of 9 Dec 2025; Summit reports; news of 15 and 20 Oct 2026; older HBP items |
| `virtualbraintech.com` (VB-Tech's address) | science and software pages (undated) |
| `vb-tech.fr` | no results |
| `thevirtualbrain.org` | home page (undated); BrainXplore page (undated; our fetch failed); 2021 newsletter |
| `humanbrainproject.eu` | news 2018–2023 (27 Sep 2023 in the window; our fetch failed) |
| `anr.fr` | project page (undated); regional lists of funded projects |
| `inserm.fr` | news of 2 June 2025 |

Retelling queries (protocol section 5), top 10 each: `EPINOV "virtual epileptic patient" clinical trial 356 patients`; `"EPINOV" virtual brain twin epilepsy trial proven`; `"EPINOV" trial validated virtual epileptic patient`; `"EPINOV" clinical trial digital twin epilepsy surgery`; `virtual epileptic patient clinical trial 356 patients results`; `"EPINOV" ongoing clinical trial virtual epileptic patient 2026`; the first and the third again with `published_after` 2025-12-08. New relevant hits: openneuroscience Virtual Brain Twin page; techanatomy.co (8 Nov 2026); IT'IS lecture slides (16 Apr 2026); Padova talk abstract (24 Sep 2026); EBRAINS "From brain maps to brain twins" (20 Oct 2026); *J Korean Neurosurg Soc* review (15 May 2026); 3DS press release (2019, before the window); Wikidata item (registry mirror).

## 4. Extra queries (allowed by protocol section 3, last paragraph)

| Query | Reason | Result |
|---|---|---|
| `EEC2024 AbstractBook Condensed pdf European Epilepsy Congress Rome book of abstracts` | to record the address of the EEC 2024 abstract book the first session had saved | `epilepsycongress.org/.../EEC2024-AbstractBook-Condensed.pdf`; abstract 928 is the trial's design abstract: enrolment of 356 by June 2023, analysis described, no outcome number |
| `International Epilepsy Congress 2025 Lisbon abstract book pdf` | protocol 3.4 names IEC 2025; the abstract book is searchable as a PDF | `ilae.org/files/dmfile/iec2025_abstract-book.pdf` saved; no mention of EPINOV, NCT03643016 or "virtual epileptic patient" |
| `European Epilepsy Congress 2026 abstract book pdf` | protocol 3.4 names EEC 2026 | `epilepsycongress.org/.../eec_2026_abstract_book_01_09.pdf` saved; one abstract (388) uses 20 EPINOV patients for an imaging analysis; no outcome |
| HAL API `halId_s:hal-05088658` | the HAL page refused our fetches (bot check) | `search/hal_05088658_record.json`: an archive copy, deposited 28 May 2025, of an *Epilepsy & Behavior* article published in 2023 |
| Wayback Machine CDX for three undated pages | to date them | answered 429 (too many requests); the pages stay undated and excluded |

## 5. What was not found

On 2026-12-08, in the places above, we did not find a document of any of the four kinds of protocol section 2 that gives a number for EPINOV's primary outcome: no article, no preprint, no results section in ClinicalTrials.gov or ICTRP, and no conference abstract with such a number in the EEC 2024, IEC 2025 and EEC 2026 abstract books or in the AES abstracts Keenable indexes. This is a statement about these places on this date, not a statement that no result exists.

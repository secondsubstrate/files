# Q-079: the EPINOV trial (NCT03643016) — what has been published about its primary outcome, and how it is retold

EPINOV is a randomised trial in 356 patients with drug-resistant focal epilepsy: in one group the surgical team planned with a model of the patient's brain (the "Virtual Epileptic Patient", a network of neural mass models, one per brain region, fitted to the patient's MRI and intracranial recordings, built with The Virtual Brain), in the other the model's results were withheld. Its primary outcome is freedom from seizures without disabling side effects 12 months after surgery. This folder asks three things, with the rules fixed in `PROTOCOL.md` before any search: has a number for that outcome been published; did the registry record change; and how do texts written after the trial's registered primary completion date describe it. Page: https://secondsubstrate.org/articles/brain-simulation-forecasts-scorecard/ (paragraph "Not a forecast"); registry entry SS-0073.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/epinov-claims
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Findings (8 December 2026)

1. **No published number for the primary outcome.** In the places listed in `search/search_log.md`, as searched (Deviation 10) (ClinicalTrials.gov and WHO ICTRP; PubMed, Europe PMC, HAL, OpenAlex; the abstract books of the European Epilepsy Congresses 2024 and 2026 and the International Epilepsy Congress 2025; Keenable searches of the trial's institutions and of the web) we found no article, preprint, registry results section or conference abstract with a number for EPINOV's primary outcome. This is a statement about those places on that date, not a statement that no result exists, and not a negative result.
2. **The registry record** (`results/registry_history.csv`, four versions). The primary outcome never changed. No version of the record was submitted between 4 November 2022 (status Recruiting, primary completion estimated 23 December 2024) and 17 November 2026 (posted 20 November), when it was set to Completed, with primary and study completion on 12 June 2023 (actual) and enrolment 356 (actual). The investigators' abstract for the European Epilepsy Congress of September 2024 says that "By June 2023, 356 SEEG patients were enrolled"; the primary outcome is assessed 12 months after surgery. In December 2025 an EBRAINS news item said that "The evaluation phase of the EPINOV trials is expected to conclude by late2026" [sic]. We report these dates side by side and do not judge them; whether the trial is subject to a rule on posting results is outside this task.
3. **Retellings** (`results/retellings.csv`, 12 texts dated 12 June 2023 to 8 December 2026, at most one per source; 59 candidates and why each was kept, dropped or excluded in `search/candidates.csv`). Codes: `result` 1 (openneuroscience.org: the method is "proven at RCT level by EPINOV"; the same page says the trial "validated" it), `preliminary` 1 (EBRAINS, December 2025: "Preliminary clinical results show how neurotechnology is beginning to transform epilepsy care"), `ongoing` 9, `completed-no-result` 0, `other` 1 (one code was changed after the independent check: Deviation 11). Kill criterion (b) applies (fewer than three `result` codes): the page gets one sentence of finding and one sentence of limits, not a table (Deviation 8).
4. **A correction to our own backlog.** The ideas run listed a HAL "preprint of 1 December 2026" calling the trial "ongoing"; it is an archive copy, deposited in 2025, of an article published in 2023 (Deviation 1 of the protocol).

**What this does not show.** A model of brain regions fitted to one patient's recordings is not an emulation of that patient's brain. We do not assess the Virtual Epileptic Patient as an aid to treatment, do not compare it with other ways of planning epilepsy surgery and do not judge whether a rule on posting results applies to the trial. The absence of a published result is not a negative result. A sentence coded `result` describes the sentence, not its author's knowledge: it may rest on information that is not public. We did not contact the trial's sponsor, investigators or the authors of the retellings.

## Run

Python 3.9 or later; no packages to install.

Do not run `sh run_all.sh` in the downloaded folder. It needs unpublished files in `texts/` and `registry/`. Without them it replaces `results/registry_history.csv` and `search/saved_texts.csv` with header-only files and stops. If this happened, download the bundle again into an empty folder. To count the published rows without changing any files, run the following command from the bundle folder. It does not verify quotations or rebuild the registry history.

```sh
python3 -c "import csv,collections; read=lambda p:list(csv.DictReader(open(p,encoding='utf-8'))); r=read('results/retellings.csv'); c=collections.Counter(x['code'] for x in r); print(len(r),len(read('search/candidates.csv'))); print([(k,c[k]) for k in 'result preliminary ongoing completed-no-result other'.split()])"
```

Expect 12 retellings from 59 candidates. The five counts in order are 1, 1, 9, 0 and 1. See `search/saved_texts.csv` for the source addresses and the hashes of our saved copies.

## Files

| File | What |
|---|---|
| `PROTOCOL.md` | What counts as a published result, where we looked, how retellings were chosen and coded; committed before the collection; deviations at the end |
| `registry_history.py` | Reads the four history pages of the ClinicalTrials.gov record and writes `results/registry_history.csv` (first, last and every version that changed a compared field) |
| `quotes.py` | Checks every quotation in the two result tables and in `page_quotes.csv` against the saved copy it names |
| `saved_texts.py` | Writes `search/saved_texts.csv` (file, SHA-256, address, date, method) |
| `summary.py` | Writes `results/summary.json` (counts, kill criteria) |
| `test_q079.py` | Tests: quotations, the quotation matcher, the registry table, SHA-256 of the saved copies, the one-per-source and ceiling rules, the summary |
| `fetch.py` | How the pages were saved (curl or headless Chrome; PDFs through pdftotext) |
| `page_quotes.csv` | The quotations used on the site and in the registry entry, with their saved copies |
| `results/registry_history.csv` | Status, dates, enrolment and the primary outcome in versions 1, 2 and 4 of the record (version 3 changed none of them) |
| `results/retellings.csv` | The 12 retellings: publisher, kind, relation to the trial, date and how it was established, verbatim quotation, a second statement where there is one, code and reason, saved copy and its SHA-256 |
| `results/summary.json` | The counts |
| `search/search_log.md` | Logged queries, search coverage and access limits: dates, hits and what they were |
| `search/candidates.csv` | All 59 candidate texts and what happened to each |
| `search/saved_texts.csv` | The saved copies |
| `search/epmc_sentences.py`, `search/epmc_sentences.txt` | The passages naming the trial in the open full texts of the 71 Europe PMC hits from June 2023 |
| `search/epmc_text.py` | Turns a Europe PMC full text into the plain text the quotation check reads |
| `search/hal_05088658_record.json` | The HAL record that dates the text excluded in Deviation 1 |
| `search/fetch_log.csv` | Every fetch: address, date, method, HTTP code, length |

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `PROTOCOL.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our fact-check log or our registry of checked claims (`/registry/`). Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

## Note (2 January 2027)

The section "Run" now warns that `run_all.sh` cannot run on the downloaded files and gives a command that counts the published rows. No code, data file, result or conclusion changed.

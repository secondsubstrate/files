# Q-105: search log

All searches 12 December 2026.

## Step 1: novelty (before the inclusion rule)

- OpenAlex, works citing Auriemma et al. 2014 (`cites:W2042222676`): 238 records, titles read. None concerns cryonics, brain preservation, revival or uploading. Found in passing for area (c): Sehgal et al. 2016 (organ donor designations on driver's licences).
- OpenAlex keyword search, first 10 records each: `cryonics advance directive`, `brain preservation consent revocation`, `cryonics consent change of mind`, `mind uploading advance consent`, `whole brain emulation consent advance directive`, `cryopreservation consent stability`, `brain preservation euthanasia consent`. No figures on changed decisions applied to preservation or uploading. Nearest: legal papers on cryonics (Med Law Rev 2017; PMC10639002, 2023) and a 2026 case report on organ donation and brain preservation after assisted dying (doi:10.1186/s12910-026-01586-1).
- Keenable, two queries (preservation or cryonics and changed decisions; stability of directives and uploading). Nearest: Kim, *Consentability* (Cambridge University Press 2019), a general statement that the longer the time between consent and performance, the likelier a change of mind, using a cryonics example, with no figures; a survey of people enrolled in cryonics programmes (Philosophia 2019, doi:10.1007/s11841-019-0727-4), cross-sectional.
- Conclusion: no work applying these rates to preservation or copying found. The search read titles and snippets, not full texts, and is not exhaustive.

## Step 2 onwards: sources (after the rule was committed)

Included (see `table.csv`):

- (a) Auriemma et al. 2014; Murali et al. 2025; van Wijmen et al. 2018 (PLoS ONE); van Wijmen et al. 2020 (Patient Educ Couns; full text read in the thesis version of the chapter at research.vu.nl, numbers quoted from the journal abstract).
- (b) Pacyna et al. 2020 (repeated question to Mayo Clinic Biobank donors); Johnsson et al. 2008 (count of withdrawals, Sweden; the denominator is laboratory referrals, not persons, which the table states); Olson et al. 2019 (count of withdrawals, Mayo Clinic Biobank).
- (c) Sehgal et al. 2016 (records: two licences per person); Kessler and Roth 2025 (real registry status changed in a study session).

Found, not included:

- Generation Victoria (Frontiers in Genetics 2026, doi:10.3389/fgene.2026.1994180), withdrawal 0.8%; Kids Heart BioBank (Cardiology in the Young 2024), withdrawal 0.4%. Seen in snippets only; full text not read, so eligibility is unresolved. Not screened further, to stay within the time limit.
- HUNT (Norway): 1,187 (1.9%) withdrew after a 2002 letter about genetic research, quoted second-hand (PMC7538395, citing Holmen et al. 2004). Excluded: the letter asked about a new use of samples, so this is not withdrawal of a consent already given to that use, and the primary source was not read.
- Korean conference abstract on cancellations of donor registration after news events (Transplantation 2019, P.171): no denominator. Excluded.
- News report of body donors withdrawing from a medical school programme after a scandal (2024): not peer-reviewed or official statistics. Excluded.
- Surveys of registered body donors (Ohio State 2024; Mississippi 2021) and of people who enquired but did not register (2013): no repeated question or count of withdrawals. Excluded.
- Taiwanese survey of advance decision preferences (BMC Med Ethics 2025): cross-sectional. Excluded.

Each quotation in `table.csv` was checked word for word, ignoring whitespace, against our saved copy of the source (`saved_texts.csv`); for van Wijmen et al. 2020 against the PubMed abstract.

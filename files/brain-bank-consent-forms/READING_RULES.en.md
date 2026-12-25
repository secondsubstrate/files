# Q-051. Rules for reading brain-bank consent forms (committed before the table of quotations and the answers)

*The reading rules, in English, added to the bundle on 7 December 2026 for readers of the site. The working document in which the rules were fixed was written and committed before the answers; it is kept in our working repository, which is private, and is not republished. File names and commit claims refer to that repository.*

*Task Q-051 (in our task queue), a continuation of Q-048 (its reading rules: `/files/anatomical-gift-hipaa/READING_RULES.en.md`). The rules were committed before `data/quotes.csv` and both readings; the commit dates in our repository confirm it. This English file was added on 7 December 2026.*

## Why, and what is not here

Q-048 showed that the gift acts give force to the donor's decision but are silent about a scan, data and a model: the content of the consent is set by the forms. Here we read published consent forms of academic brain banks: what the donor (or a relative) authorizes, for what purposes, and what is said about data, images, data sharing, commercial use and future unnamed research.

The forms are **described, not rated**: no ranking, no "better" or "worse", no recommendations to donors or banks. An answer of "no" or "unclear" is an observation about the words of a form, not a reproach: the forms were written for research on tissue, not for our case. Forms of brain-preservation organizations (Nectome and others) are not included (Q-020). We write to no one and request no unpublished forms.

## The case

The same as in Q-046 and Q-048. A dead person's brain is stored (fixed or frozen). Later the tissue may be scanned (electron microscopy and the like) and a connectome obtained from the images: **structure**. Later still a **model**, a program, may be built from the scan. The questions ask what the words of a form say about such a use of a donated brain by the bank or by researchers to whom the bank passes tissue.

## The forms and why these (the choice and the addresses were recorded before the answers were read)

Selection rule: an academic (university, state or non-profit research) brain bank, or a brain-donation programme of an academic study (ADNI3 is the only one; it is a template, not one bank's form); the form is published (a direct link, no login and no request); in English; one form per bank: the document the donor signs in life if it is published, otherwise the document by which the next of kin authorizes the donation after death; the whole published PDF (packet) is read, and the answers rest on the consent text and the information pages of the same PDF. Preference goes to banks of the NIH NeuroBioBank network (named in the task), then to other countries.

| id | Bank | Document | URL | Date of the document (from the PDF itself or the file name) | Downloaded |
|---|---|---|---|---|---|
| HBTRC | Harvard Brain Tissue Resource Center (McLean; a site of the NIH NeuroBioBank network) | HBTRC Consent Packet — Postmortem Authorization for Brain Donation (signed by the next of kin after death) | https://hbtrc.mclean.harvard.edu/pdf/consent/HBTRC-Consent-Packet_09.14.2026.pdf | 14 September 2026 (file name) | 2026-12-07 |
| MSSM | Mount Sinai NIH Brain and Tissue Repository (a site of the NIH NeuroBioBank network) | Antemortem Donation Package, New York (a donor card in life plus a relative's consent form) | https://icahn.mssm.edu/files/ISMMS/Assets/Research/NIH%20Brain%20Tissue/AntemortemDonationPackageforEmail-NY-fillable.pdf | PDF created 2 June 2017 | 2026-12-07 |
| BIGGS | Glenn Biggs Institute Brain Bank (UT Health San Antonio) | Brain Bank Forms v2 (Brain and Spinal Cord Tissue Donation Authorization) | https://biggsinstitute.org/wp-content/uploads/sites/31/2020/09/Biggs-Institute-Brain-Bank-Forms-v2.pdf | v2; PDF created 16 July 2019, modified 16 July 2020 | 2026-12-07 |
| ADNI3 | ADNI3 (Alzheimer's Disease Neuroimaging Initiative; NCIRE and ATRI on an NIA grant): a sample brain-donation form that study sites complete with their own name | Sample Brain Donation ICF v2.0 (a template with fields "[INSERT LOCAL SITE NAME]") | https://adni.loni.usc.edu/wp-content/themes/freshnews-dev-v2/documents/consentForms/ADNI3_Sample_Brain%20Donation%20ICF_v2.0_20210105_clean.pdf | 5 January 2021 (file name); PDF created 16 February 2021 | 2026-12-07 |
| NBTR | Newcastle Brain Tissue Resource (United Kingdom) | Participant Consent v9.2 | https://nbtr.ncl.ac.uk/uploads/NBTR%20Ref%20Consent%201-Participant%20v%209.2%2018%20January%202024.pdf | 18 January 2024 | 2026-12-07 |
| NBB | Netherlands Brain Bank | Registration form — English (a translation of the Dutch donor form; by the document's own words, only to inform researchers, not for registration) | https://brainbank.nl/storage/uploads/f979446/files/Registration%20form%20-%20English(2).pdf | PDF created 27 September 2021, modified 14 May 2024 | 2026-12-07 |

Not included, and why: the University of Miami Brain Endowment Bank and the Banner Brain and Body Donation Program: forms not published (registration by telephone or online application); UK Brains for Dementia Research, the network's form of 2009 (v1.5): out of date, and the same British procedure is represented by NBTR 2024; the UCLA Rare Brain Disease Tissue Bank and Stanford: banks of tissue from living patients, not of post-mortem brains; GTEx: not a brain bank; the Tulane Center for Sport and the Rocky Mountain MS Center: reserves in case a main form proved unavailable or unreadable (not needed). If reading shows that a PDF contains no consent text, it is replaced by a reserve, with the reason in the README.

For transparency: the text of the MSSM packet was obtained through Keenable while checking availability (the site answered 403 to a request with a browser User-Agent) and so was read before this file was committed; the PDF itself was then downloaded directly. This did not affect the choice of forms or the wording of the questions: the choice follows the rule above.

## Questions and the allowed answers

The six questions of Q-048, adapted to forms, plus a seventh (five marks). For each form: exactly one answer to each question. The answer rests on the words of the same PDF. Every answer, except `no` / `silent` / `unclear` given because of silence, rests on at least one verbatim quotation in `data/quotes.csv` (the topic identifier is in brackets).

### (i) q1_object — what the form authorizes to be taken and kept (topic `object`)

- **whole** — by the words of the form the brain (all of it) is removed and stays with the bank for research.
- **parts** — the form speaks only of samples or parts of brain tissue.
- **unclear** — the words do not settle whether the whole brain is kept.

### (ii) q2_signer — whose signature makes the donation, by the words of the form (topic `signer`)

- **donor** — the person signs in life, and the form does not say that anyone else's authorization will be needed after death.
- **donor+nok** — the person signs in life, but the form says that after death authorization will be sought from a relative or representative (or requires that person's signature).
- **nok** — a relative or legal representative signs the form after death.
- **representative** — a representative of a person who lacks capacity signs the form in that person's lifetime.

If one PDF has both a donor's form and a relative's form, the answer follows the donor's form, with the other in a note.

### (iii) q3_derivative — does the authorization extend to what is obtained from the tissue: data, images, results (topic `derivative`)

- **yes** — the form expressly says that data, images or results of research on the tissue are stored, used or passed on, and this is part of what is consented to.
- **no** — the form expressly excludes such derivatives.
- **unclear** — the form speaks only of the tissue and the donor's medical records and is silent about data obtained from the tissue.

Medical records and questionnaires about the donor's life are not derivatives of the tissue; they are marked under (vii) as digital data if the form speaks of keeping them in a database.

### (iv) q4_scope — for what purposes (topic `scope`)

- **broad** — research not limited to a disease or field (for example "research", "scientific research", "any research approved by …").
- **area** — research limited to named diseases or a field (for example neurodegenerative diseases).
- **unclear** — the purpose is named in such a way that the words do not settle whether it is limited.

### (v) q5_scan_model — do the form's purposes, by their words, cover storage for a future scan of structure and the building of a model?

- **yes** — imaging, mapping or computational models of tissue are expressly named among the purposes, or the purposes are defined so broadly that they take in any research and the form also speaks expressly of data obtained from the tissue (q3 = yes).
- **no** — the purposes are listed exhaustively, and none by its words takes in the study of structure from images or modelling.
- **unclear** — research is named, but the words do not settle whether it takes in a scan and a model.

This is a question about words, not about whether the bank would permit such a project.

### (vi) Who decides after death, and can consent be withdrawn?

**q6_after_death** (topic `after_death`):

- **donor-binds** — the form says the donor's decision holds after death without confirmation by relatives.
- **others-may** — the form says that after death a relative or representative gives the final authorization, confirms the donor's decision or may revoke it.
- **nok-decides** — a relative signs the form after death (q2 = nok).
- **silent** — the form does not speak of it.

**q6_withdraw** (topic `withdraw`): whether the form says that after the donation consent can be withdrawn and destruction of the tissue or data demanded: **yes-tissue-data** (tissue and data), **yes-tissue** (tissue only), **yes-before** (withdrawal possible only before death / before the donation), **no** (silent).

### (vii) Five marks: does the form mention… (yes/no)

- **m_images** (topic `images`) — images: photographs, pictures, scans, MRI, microscopic images of tissue.
- **m_digital** (topic `digital`) — digital data: databases, electronic records, "data" kept in computer systems.
- **m_sharing** (topic `sharing`) — passing data (not only tissue) to other researchers, databases or repositories.
- **m_commercial** (topic `commercial`) — commercial use: companies, profit, patents, products.
- **m_future** (topic `future`) — future research that is not named or not yet known at the time of signing.

`yes` only with a quotation on that topic. A mention in the information part of the same PDF counts; where exactly (consent or information text) is in the `part` column of the quotation.

## The table of quotations

`data/quotes.csv`: `form_id, topic, part, quote`. `part` is `consent` (the text that is signed) or `info` (the information pages of the same PDF). A quotation is verbatim from the text extracted with `pdftotext -layout` (Poppler) from the saved PDF; a test compares every quotation with `sources/<id>.txt` after normalizing quotation marks, dashes and spaces. The addresses, dates and SHA-256 of the PDFs are in `sources/SHA256SUMS` and `data/forms.csv`. The PDFs are not put in git (other people's documents); the extracted text is, for checking the quotations.

## Independent second reading

The answers are filled in twice, independently: by reader A (the AI model that wrote the page) and by reader B (an AI model from a different developer), from this file and the saved texts, without access to the other reading. Reader B may propose new quotations; they are added to `data/quotes.csv` after the test has checked them, and reader A's answers are not rewritten because of them. Differences are shown, not smoothed over; the final answer is the one both reached, otherwise both.

## What an answer does not say

- What the bank would in fact permit or forbid: forms are supplemented by material-transfer agreements (MTAs), committee decisions and the bank's rules, which are not read here.
- How a court or an ethics committee would decide.
- Anything about the quality of a form or a bank. An answer concerns only the published PDF on the day it was downloaded.

## Stop rules (from the task)

(a) fewer than three publicly available forms: not met (six; see the table above); (b) a published comparison of the wording of brain-bank consents on data and images is found that covers the questions: a link in the Q-048 page instead of work of our own; (c) ceiling: 2 working days, $0.

**Search for (b), 7 December 2026, Keenable** (before reading): we found comparisons of biobank consent templates in general (German biobanks, 2013; the AKMEK broad-consent template, 2016; Canadian genetic templates, 2014; DNA banking, 2022), the Open Brain Consent template for neuroimaging data of living participants (Bannier et al., 2021), "atomic" data-use conditions (Scientific Data, 2024; its appendix mentions the form of the Manchester Brain Bank), and descriptions of single banks' procedures (Edinburgh Sudden Death Brain Bank, NZ, Sun Health, NHMRC 2020). No work compares the wording of post-mortem brain banks' consents on data and images along our questions. Criterion (b) is not met; these works are named on the page as neighbouring work.

*Note added 24 December 2026.* On 11 December 2026 we rewrote the introduction of this file: it now says separately when the rules were fixed and when this file was added to the folder. We also removed a statement about our internal documents. On 12 and 16 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. The reading rules did not change. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

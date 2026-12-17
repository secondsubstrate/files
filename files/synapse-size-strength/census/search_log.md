# Q-087. Search log

All searches on 2026-12-09, after `RULE.md` was committed (df509a0).

## 1. Search helper (Keenable search and reader; 44 tool calls)

Brief: find primary studies with an EM size and a physiological strength on the same synapse or connection, any organism; any census that counts such synapses; reviews that only assert the relation. Seeds given: Holler 2021 and its references and citing works, Holderith 2012, Branco 2010, Murthy 2001, Molnár 2016, Gulyás 1993, Buhl 1994, Tamás 1997, Markram 1997, Feldmeyer 1999/2002, Silver 2003, Cooper/Atwood (crayfish), Korn 1981, Liu 2022, Tobin 2017, Scholl 2021, Béïque 2006, Matsuzaki 2001, Bosch 2014.

Queries the helper reported: Holler 2021 structure function; Holderith 2012; Liu/Jeanne 2022; correlative uncaging + EM; works citing Holler 2021; Molnár 2016; Branco/Marra/Staras; Cheetham pansynaptic; Scholl 2021; Murthy 2001; reviews on synapses with both measures; Éltes 2017; Rebola 2019; Mauthner club endings quantal analysis + EM; Cooper/Atwood crayfish; Tobin 2017; Béïque 2006; Gulyás 1993; Buhl 1994; Tamás 1997; Ia afferent EM + EPSP; C. elegans / zebrafish size-strength; uncaging uEPSC + EM same spine; Biró 2005/2006; Feldmeyer 1999; Korn 1981; review size-strength; Drosophila NMJ active zone + EM; paired recording + volume EM; Meyer 2014.

Result: about 30 candidates with a verdict each, and "no census that counts synapses with both measures". The helper's report is in `helper_report.md`. Every inclusion decision and every number in `census.csv` was made by the worker from the saved abstracts and the texts listed below; numbers the helper reported from texts we could not open are not used (RULE, change 4).

## 2. Worker's searches (Keenable)

| Query | What it added |
|---|---|
| review counting studies that correlated synapse ultrastructure from serial EM with physiological strength of the same synapse | no census; found Mackenzie et al. 1999 (J Neurosci 19:RC13), cultured cortical neurons, 20 synapses; a Physiol Rev review (Xu-Friedman & Regehr 2004) pointing to Schikorski & Stevens 2001 |
| paired recording followed by serial-section EM, PSD area, EPSP amplitude, same synapse, 2021 onwards | nothing new with both measures on the same synapse (methods papers for correlative 2P–EM, 2025; Chen et al. 2024 Neuron, paired recordings and structure — not checked, see below) |
| Schikorski Stevens 2001 FM1-43 photoconversion docked vesicles | abstract of Schikorski & Stevens 2001 |
| glutamate uncaging current at a single spine then serial EM of the same spine | Zito et al. 2009 (already a candidate); Meyer et al. 2014 states "At the single synapse level, only the correlation between spine size and glutamate sensitivity has been studied" (light microscopy); Walker et al. 2017 (separate samples); a 2019 fragile X study (PMC6811549; uncaging, STED and SBEM; size of the uncaged spines by light microscopy, authors not recorded) — not entered |

## 3. Texts read

- PubMed records (title, authors, abstract) of all 34 works in `sources.csv`, saved by `fetch_sources.py` (`sources/*.xml`, SHA-256 in `sources.csv`).
- Full text of Holderith et al. 2012 (Europe PMC open-access XML, `sources/holderith2012_fulltext.xml`, `fulltext_log.csv`).
- Read through the Keenable reader with an extraction prompt, not saved whole (quotations entered in `census.csv`, column `evidence`): Murthy et al. 2001 (cell.com full-text page), Branco et al. 2010 (PMC3084449), Mackenzie et al. 1999 (authors' lab PDF), Zito et al. 2009 (cell.com), Biró et al. 2005 (PMC6725207; only the abstract came back).
- Not opened: journal pages behind a "verify you are human" check (jneurosci.org, pmc.ncbi.nlm.nih.gov by direct download); we did not try to get around them.

## 3a. Follow-up (2026-12-09, accepted proposal of the worker)

Full texts sought for Silver 2003, Biró 2006, Feldmeyer 2002 and Chen 2024, only where lawfully free; no paywall or robot-check bypass.

- Biró et al. 2006: free full text on jneurosci.org, read through Keenable — 4 pairs with both N_F and N_EM (3.7 ± 0.9 active zones), rats, acute slices. Row updated (≈15 active zones).
- Feldmeyer et al. 2002: free full text on PMC (PMC2290091), read through Keenable — contacts counted in light microscopy (4.5 ± 0.5, 13 pairs), EM confirmation reported for two pairs ("five of five" in one), no statistic relating contacts to EPSP. Added as disputed.
- Chen et al. 2024: open access (CC BY), PDF saved from the ISTA repository — EM and freeze-fracture labelling in separately perfusion-fixed mice; boutons per connection counted in light microscopy. Excluded (E3/E1).
- Silver et al. 2003: Science full text behind a paywall; science.org refused the reader; PubMed lists only paid sources (Atypon, Ovid); no free copy found. Count stays unknown.

## 4. Known gaps

- Not checked: Rollenhagen/Lübke papers on L4 and L5 beyond the 2018 one; spinal Ia–motoneuron work (Redman & Walmsley); calyx of Held correlative studies. Any of them could add rows; none is likely to change the main finding (two studies in mammalian cortical slices with an EM size; none in vivo), because the helper's and our searches for correlative EM plus physiology found no such study after 2012 besides Holler et al. 2021.
- Silver et al. 2003 (paywall), Schikorski & Stevens 2001 (paywall, Nature Neuroscience), Cooper et al. 1995 and Msghina et al. 1998 (jneurosci.org returned only abstracts to the reader): number of synapses not read.

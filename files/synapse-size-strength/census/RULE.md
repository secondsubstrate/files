# Q-087. Inclusion rule (fixed before counting)

*Written 2026-12-09, before any candidate was coded. Changes after this commit go to "Changes after the commit" at the end, with date and reason; the counts are rerun on both rules if a change moves a work.*

Question: in how many published studies, and on how many synapses, were **both** the size of the same synapse (or the same connection) read in the electron microscope **and** the physiological strength of that same synapse or connection measured?

## 1. A work is included when all of these hold

- **I1. Same object.** Both measures are taken on the same identified synapse, the same bouton/terminal, or the same connection (one presynaptic cell or axon onto one postsynaptic cell). Correlations between population averages, between different animals, or between different synapses of the same type do not qualify.
- **I2. Size from electron microscopy.** The structural measure used in the comparison is read in EM (serial-section TEM, SBEM, FIB-SEM, ATUM, electron tomography; correlative light→EM counts if the size comes from the EM). Accepted measures: PSD area or length, active-zone area, contact (apposition) area, spine head or bouton volume, docked or total vesicle number, number of synapses / active zones / release sites in a connection when the count was made or verified in EM for that connection.
- **I3. Strength measured physiologically on that object.** Accepted measures: unitary or quantal postsynaptic response (EPSP, EPSC, IPSP, IPSC, potential or current), quantal parameters (n, p, q from fluctuation analysis), release probability measured functionally at that synapse (presynaptic or postsynaptic Ca²⁺ imaging of evoked transmission, FM-dye release / photoconversion, glutamate sensor), response to glutamate uncaging at that spine.
- **I4. Primary data.** A research article, preprint or thesis reporting the measurements. Reviews and commentaries are not counted; they go to a separate list (`reviews.csv`) if they state the size–strength relation.
- **I5. Any organism, any preparation.** Every row is classed as: dissociated culture; organotypic culture; acute slice; in vivo; invertebrate or other whole preparation.

## 2. Excluded (listed with the reason in `excluded.csv`)

- **E1.** Size from light microscopy only (two-photon or confocal spine volume, fluorescent puncta, light-microscopy counts of putative contacts with no EM check).
- **E2.** The functional measure is a sensory response or tuning property of the synapse in vivo (it mixes the activity of the input with the strength of the synapse), not a measure of transmission per spike.
- **E3.** Structure and function on different synapses or in different animals.
- **E4.** The same measurements reported again (a later paper, a preprint of the same paper, a reanalysis). Data are counted once, under the first full report; the repeat is listed.
- **E5.** EM used only to confirm that a contact exists, with no structural quantity compared with strength (not even the number of contacts).

## 3. Disputed cases

A work that meets I1–I4 only in part (for example, EM verification of a subset of light-microscopy contacts; size and function at the same synapse but reported without any comparison; a functional measure whose link to transmission strength is indirect) goes to the main table with `status = disputed` and a one-line reason. Main counts are given without disputed rows; a second count with them is printed beside.

## 4. What is counted (script `count.py` on `sources.csv`)

For each included work: organism, region, preparation class, synapse/connection type, number of connections and number of synapses with both measures, size measure, strength measure, level of the comparison (`synapse` — one synapse, one strength; `connection` — summed size against the connection's strength), reported relation (r or ρ, slope, or "none reported"), whether the paired values are open (Source Data, repository, table in the paper).

Main numbers:

1. Works and synapses with both measures, all organisms.
2. The same restricted to **mammalian cerebral cortex** (neocortex and hippocampus; each also given alone), split into slice / in vivo against culture.
3. How many of these synapses enter a synapse-level comparison and how many only a connection-level one.

Where a work gives only a range or "at least", the lower bound is counted and marked. Where the number of synapses with both measures is not stated and cannot be read from the figures or tables, the row is counted as a work and left out of the synapse total, with a note.

## 5. Sensitivity row

If an included work has open paired values for at least 5 objects, compute on them the same quantity as Q-078/Q-080: e = ln(measured / predicted by the ordinary least-squares line through the other objects), σ = sample SD (n − 1) of e, set beside σ = 0.7132 of Holler et al. No new conclusion is drawn from it; it is one row of the table.

## 6. Kill criterion (from the task)

(a) A published census with synapse counts is found: link at SS-0071 and one sentence on the Q-078 page, no table. (b) Fewer than three works besides Holler et al. are included: one sentence listing them, no section. (c) Ceiling: one working day, $0.

## 7. Search

Searches (Keenable; PubMed / Europe PMC through the reader) are logged in `search_log.md`: query, date, what was opened. Seeds: references and citing works of Holler et al. 2021; reviews of correlative light–electron microscopy of synapses; paired recordings followed by EM (1990s onwards); fly synapse counts against physiology. A search-helper AI model may search; the worker decides every inclusion.

## Changes after the commit

All made on 2026-12-09 while coding, after the first candidate list was read; none moves a work between include, disputed and excluded, and none was made to reach a count.

1. **Approximate synapse numbers.** Two abstracts give a mean number of synapses per connection and the number of connections, not a total (Biró et al. 2005; and, among disputed rows, Feldmeyer et al. 1999 and Markram et al. 1997). The total is entered as mean × connections, rounded, with `n_bound = approx`; the count prints ≈ beside any sum that contains one. §4 had foreseen only lower bounds.
2. **Column `size_kind`** (`dimension`: area, volume, vesicle number; `count`: number of synapses or contacts per connection). I2 already accepted both; the column lets the count show how many synapses carry a *size* in the sense in which connectomes use it, which is the task's question, apart from studies that compare a count of contacts with a count of release sites.
3. **I3, clarification.** Presynaptic Ca²⁺ transients (Ca²⁺ influx into a bouton) are not counted as a measure of strength: I3 accepts Ca²⁺ imaging of evoked *transmission* (optical quantal analysis), and influx is a step before it. This decided one exclusion (Éltes et al. 2017) and one note (the Ca²⁺ set of Holderith et al. 2012; its release-probability set is included).
4. **Unread numbers.** Where only the abstract was open to us and it gives no number of synapses, the row is counted as a work with `n_bound = unknown`; numbers that only the search helper reported from a text we could not read are not entered.
5. **Column `strength_kind`** (after the independent check, 2026-12-09): `transmission` (response of the receiving cell, quantal content or release sites, release probability, quantal Ca²⁺ response, uncaging current) or `vesicle_pool` (a dye-labelled releasable or recycling pool counted in the same terminal). I3 had admitted dye-based measures; the check found two more such studies (Marra 2012, Rey 2015), and the column keeps them from being read as measures of transmission. Murthy 2001 and Schikorski & Stevens 2001 are `vesicle_pool`. No study changes group because of this column.
6. **Coding corrections after the independent check** (not rule changes): Zito et al. 2009 from disputed to included (its Table S1, which we had not read, pairs PSD area with uncaging current for nine spines); Biró et al. 2006 from included to disputed (its active zones per pair are partly estimated from other boutons, against I1/I2); Buhl et al. 1995 from excluded (E4) to disputed (overlap with Buhl 1994 not documented); three studies found by the check added (Marra 2012 included, Propst & Ko 1987 included, Rey 2015 disputed); denominators of Mackenzie 1999 (18 synapses with a size; 13 with contact area) and Biró 2005 (six pairs with junction counts, four with a quantal comparison) corrected.
7. **After the independent re-check** (2026-12-09, coding only): Rey et al. 2015 from disputed to included (`vesicle_pool`, 22 fully reconstructed synapses); Mackenzie 1999 count marked as a lower bound; Tamás 1997 synapses not counted (overlap with the recorded connections not stated); Biró 2005 open data `partial` (per-pair counts tabulated).

*Note added 24 December 2026.* On 12 December 2026 we changed how this file refers to our AI tools, our team or our internal files. We did not note this here at the time. No rule, number or result changed. What was edited in each file: https://secondsubstrate.org/files/protocol-notes/README.md

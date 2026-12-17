# Search log: responses to the essay and independent checks of the works it lists

One pass, 15 December 2026, 03:05–03:40 UTC, under the section "Search for responses and independent checks" of [`RULE.md`](RULE.md). The parts "Queries" and "Found" record the results as returned; "Read" was added after reading. "Not found" everywhere means "not found by this pass". Row identifiers E1–E8 are those of `table.csv`; the note's rows 1–7 are E2–E8, and its row 8 is E1.

## 1. Responses to the essay

| No. | Where | Query | Window | Results |
|---|---|---|---|---|
| 1 | web search engine | "response or commentary on Benjamin de Bivort's essay "Is our optimism about the fly connectome warranted?" in The Transmitter" | from 2026-12-13 | 10 |
| 2 | web search engine | "critique checking the listed successes of fly connectome simulations (ring attractor, visual system model, feeding model, walking central pattern generator) against baselines, after de Bivort essay on structure-function in flies versus worms" | from 2026-12-13 | 10 |

**Found.** The essay itself (two addresses), the author's social-media post of 14 December linking to the essay (by its excerpt, an announcement without analysis of the works), reprints of the headline on aggregators. The rest were pages unrelated to the essay. **No analysis of the essay checking the listed works was found**, so stopping criterion (b) did not apply. The author's post was not opened and is not quoted.

In passing, the second query returned arXiv:2610.29205 ("Reconstruction differences rival individual differences in the fly compass connectome…") and arXiv:2602.17997 (a trained controller on a connectome graph); neither concerns a listed work, and neither was read.

## 2. Independent checks of each work

### Citations (free APIs)

| Row | Europe PMC, `/{SRC}/{id}/citations` | Citing works | Looks like a check, by title | OpenAlex, `cited_by_count` |
|---|---|---|---|---|
| E1 | MED/41928985 | 2 | 0 | 11 |
| E2 | MED/28261066 | 74 | 0 | request failed (HTTP 429) |
| E3 | MED/39261740 | 99 | 3 (none checks this model: PPR1216743, PPR1105629, PPR1059245) | 229 |
| E4 | MED/40067954 | 15 | 0 | 24 |
| E5 | MED/39358519 | 80 | 1 (PPR1059245, not a check) | 170 |
| E6 | no record (arXiv) | — | — | 1 |
| E7 | MED/42951971 | request failed (timeout, three attempts) | — | 27 |
| E8 | PPR/PPR1312635 | 0 | 0 | 1 |

Selection by title used the regular expression `replicat|reproduc|baseline|null|robust|shuffl|rewir|stress|test|audit|reanaly|re-analy|rebuil|does not|fail|limits?|when does|how much` (a one-off script, not kept). **OpenAlex** gave the counts but not the lists of citing works: every `filter=cites:` request returned HTTP 429 (two series, with pauses). The citation search is therefore **incomplete**: Europe PMC does not index arXiv or Zenodo, where most of the checks we found are, and row E7 was not obtained at all. Europe PMC's `/search` timed out or returned HTTP 500 during that hour; only direct requests worked.

### Web search, one query per row

| Row | Query | Results |
|---|---|---|
| E1 | "randomly connected recurrent network instead of worm connectome controls fly body walking: follow-up test of the "digital sphinx" claim by Brunton, Abe, Hu, Tuthill" | 6 |
| E2 | "independent replication or test of the Kakaria and de Bivort 2017 spiking protocerebral bridge ring attractor model against the electron microscopy connectome or a shuffled wiring baseline" | 6 |
| E3 | "independent test of Lappalainen et al. 2024 connectome-constrained fly visual system model (flyvis) predictions against new recordings, silencing data or a wiring-only baseline" | 6 |
| E4 | "follow-up or replication of Churgin et al. eLife "A neural correlate of individual odor preference in Drosophila" antennal lobe connectome model of individual variation" | 6 |
| E7 | "Pugliese Chou Abe Tuthill Brunton bioRxiv preprint "Connectome simulations identify a central pattern generator for fly walking" full text" (searching for the open preprint; checks were found in passing) | 10 |
| E8 | "replication or reanalysis of Seki, Kohsaka, Zwart, Nose larval Drosophila A18f A02j excitatory-inhibitory connectome firing-rate model of forward locomotion waves" | 6 |

E5 and E6 had no separate query: E5 is analysed on our own pages (row 5 of the [simple-comparison table](https://secondsubstrate.org/articles/connectome-function-baselines/)), E6 in our [census](https://secondsubstrate.org/articles/fly-connectome-simulations-census-2026/) (C35), and its rebuild (arXiv:2611.31644) was already known to us.

### Found and selected for reading (ceiling three per row, fifteen in all; nine selected)

| Row | Work | What was read | What was found |
|---|---|---|---|
| E2 | Liu, arXiv:2611.14508 (census C45) | abstract | a different compass model on FlyWire wiring; "head-direction topography is required for a persistent bump"; the 2017 model is not tested |
| E2 | Chang et al., *J Comp Physiol A* 2023, doi:10.1007/s00359-023-01615-z | search excerpt only | compares classes of spiking models, one following Kakaria and de Bivort; not read |
| E3 | Ryan, Zenodo 10.5281/zenodo.23050532 (C14) | title and record description | 192 results from 23 papers; agreement better than chance (weighted kappa 0.49 over 120 results); by its title, "no better than their wiring diagram" |
| E3 | Dhawan, arXiv:2610.13018 (C29) | abstract | a robustness check; conclusions "must be scoped to the model family, intervention, representation and trained solution" |
| E3 | Karaneen, Schomburg, Chklovskii, bioRxiv 10.64898/2026.04.18.717873 | abstract | retraining: clusters with the lowest task error "do not reliably correspond to experimentally observed neural tuning" |
| E6 | Muñoz Arias, arXiv:2611.31644v1 (C58) | full text | a rebuild: 22.8 of 32 (fidelity criterion not met), shuffled network 6.2, random walk 1.9; with the odour rule switched off, 1.9 |
| E7 | Guan et al., arXiv:2609.38665 (C15) | abstract | "rhythm is generic but antagonist coordination is not", on its own simplified model, not on the Pugliese model |
| E7 | Ju and Wu, bioRxiv 10.64898/2026.11.11.765831 (C62) | abstract (bioRxiv API); the full text only through a reader returning excerpts, from which nothing is quoted | an independent repetition; rhythm kept in 20 of 48 variants; among degree-preserving networks rhythm "stayed rare" |
| E7 | Ning, Zenodo 10.5281/zenodo.22957835 (C08) | carried by reference: our census | 51 of 128 parameter sets saved by the authors give a stable rhythm; we reran the classification (census page) |

Not selected (by title and excerpt, not a check of a listed work): bioRxiv 10.64898/2026.06.10.731214 ("Representational geometry as a fidelity metric…", E3: a similarity measure with three families of random wiring; close, but a fourth for the row); arXiv:2610.29205 (E2: other, trained compass models); arXiv:2606.17745 (E8: an operator on the whole larval connectome, not this model); *Front. Comput. Neurosci.* 2026, doi:10.3389/fncom.2026.1916261 (E4: cites, does not check); census records C04 and C59 (E7: named in the table by reference, not read).

**Not found:** independent checks of the models of E1, E2 (the 2017 model itself), E4 and E8; a published run of "a random network instead of the worm connectome" for E1.

After the independent check of the note (15 December 2026), further independent checks were added to `table.csv` from our census: C54, C55 and C63 for E3; C30, C55 and C61 for E5.

## 3. Access

One text was closed: the journal version of E7 (*Nature*, main text paywalled); its preprint v2 in PMC was read. For E8, v1 was read (v2 of 1 December: title and abstract only, since bioRxiv does not serve pages to automated readers and Europe PMC holds v1). Open full text was thus read for 8 of 8 works; stopping criterion (c) did not apply.

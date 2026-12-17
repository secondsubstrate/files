# Search log (Q-031)

All searches ran on 8 December 2026 (UTC). Search engine: Keenable (web search API); citation lists: Semantic Scholar Graph API and OpenAlex API; arXiv metadata: arXiv API. Full texts were fetched directly (`fetch_sources.py`, log in `sources/fetch_log.csv`).

## Web searches (Keenable)

| # | Query | Restriction | Results read |
|---|---|---|---|
| 1 | paper reporting forecasting results on ZAPBench zebrafish activity prediction benchmark MAE | published after 2025-03-01 | 30 |
| 2 | ZAPBench leaderboard table of results whole-brain zebrafish neural activity forecasting | – | 20 |
| 3 | ZAPBench | site arxiv.org | 40 |
| 4 | ZAPBench zebrafish forecasting model outperforms baselines | site biorxiv.org | 20 |
| 5 | ZAPBench zebrafish activity prediction | site openreview.net | 20 |
| 6 | we evaluate on ZAPBench test MAE compared with TSMixer UNet stimulus baseline new model | published after 2025-09-01 | 30 |
| 7 | ZAPBench results AI agent discovered model neural activity prediction zebrafish state of the art MAE | – | 30 |
| 8 | ZAPBench zebrafish forecasting code repository results | site github.com | 30 |
| 9 | zebrafish whole-brain connectome ZAPBench fish release synapse-level reconstruction activity prediction with connectome | published after 2026-06-01 | 15 |
| 10 | "ZAPBench" evolved program whole-brain forecasting MAE agent discovery TTT-Discover AlphaEvolve ShinkaEvolve OpenEvolve | published after 2025-09-01 | 20 |
| 11 | Station AI agents ZAPBench neural activity prediction result dataist.ai | – | 10 |
| 12 | zebrafish whole-brain activity forecasting foundation model evaluated on ZAPBench 71,721 neurons outperforms UNet TSMixer | published after 2025-06-01 | 20 |
| 13 | ZAPBench leaderboard | – | 10 |

## Citation lists

- Semantic Scholar, works citing arXiv:2503.02618 (15) and arXiv:2503.00073 (6): `raw/s2_citations_*.json`.
- OpenAlex, works citing W4415335357 (benchmark paper) or W4415080853 (video paper): 24 distinct works, `raw/openalex_citations.json`.

The indexes are incomplete: Semantic Scholar's list lacks The Station and SimpleTES, OpenAlex's lacks SimpleTES. The citation lists are therefore a second net, not a complete one; the census can miss works that neither the searches nor the indexes surface.

## Kill criterion (a): is there a maintained table of third-party results?

Checked on 8 December 2026: the benchmark's website (https://google-research.github.io/zapbench/, which redirects to https://zapbench-release.storage.googleapis.com/landing.html): no leaderboard, results table or submission instructions; the repository (README, CHANGELOG with one release, 0.1.0 of 2025-03-03; no results file); https://paperswithcode.co/paper/2503.02618: no results table; search 13: nothing. Not met.

## Connectome status

The benchmark's website, read live on 8 December 2026: "The recorded brain is undergoing synaptic-level anatomical mapping, enabling future integration of detailed structural information." and "We'll be sharing key updates, e.g., related to the forthcoming connectome, through our announcement list via email." Search 9 found no release of the connectome of this fish.

A draft exists outside the benchmark's own pages. Janelia's Fish Fire&Wire project page (https://www.janelia.org/fish-firewire, undated, read 8 December 2026; collaboration of Janelia, Harvard and Google Research): "Investigators at Janelia, Google, and Harvard have constructed at single synapse resolution the wiring diagram of a young behaving zebrafish. The neuronal activity of the same animal's brain was also recorded"; "The data is now available for analysis under terms provided by the developers."; "The work is not yet complete"; access before publication through a form. Google Research, 3 September 2026 (https://research.google/blog/a-connectomics-milestone-mapping-the-complete-male-fruit-fly-brain/): "Our team also released a preliminary version of a dataset that combines neural activity and structure in the same larval zebrafish brain, as an open resource to the research community." The post names ZAPBench in the preceding sentences but does not say that the Fish Fire&Wire animal is the benchmark's fish; neither does the project page. We did not request the draft. The task was planned as a page "before the connectome is out"; what holds on 8 December 2026 is narrower: before any published forecast on the benchmark uses wiring.

# Q-090. Short verbatim excerpts

Hashes and addresses of the copies: `sources.csv`. Full texts are not in the repository. Page numbers of the Wellcome report are PDF pages (they equal the printed ones).

## Wellcome 2023, *Scaling up connectomics*

- **p. 7:** "This has reduced human labour by about 50-fold, transforming the 2,000 person-year project of a whole fly brain into an effort of about 40 person-years." … "the road to a mouse connectome is still a long one – over 10,000 times longer than the fly based on the amount of neural wiring in each brain."
- **p. 8, conclusion 5:** "With today's cutting-edge technology, the most costly step (in time and money) in generating a whole mouse connectome would still be the manual proofreading required to fix errors in the automatic reconstruction of neurons. This must be reduced from the ~100,000 person-years it might take today."
- **p. 20:** "we estimate the costs for a mouse connectome at $7.5–21.7 billion ($7.5–21.7k million) using current state-of-the-art technologies (Figure 5, see box for detailed breakdown). In these estimates, by far the largest fraction ($7–21bn) is spent on proofreading, followed by registration and segmentation ($300–400mn) and imaging ($200–300mn)."
- **p. 21, box under Figure 5 (image; read from the page image):** "Proofreading: Based on estimates from the fly connectome, proofreading a whole mouse brain would require 0.3–1mn person years. At $20k per year per proofreader this translates into $6–20bn in total. Cloud hosting of the proofreading infrastructure would add up to an additional $1bn over the course of 10 years." The bar of the figure reads "Proofreading: $7–21bn".
- **p. 24:** "It would be much better to go into a whole mouse brain project with clear evidence from a stepping-stone volume that proofreading costs of <$100mn could be expected."
- **p. 56, gap analysis:** "improvements of at least 30x seem a requirement to bring the cost of proofreading into the same realm as the rest of the pipeline. However, even this would represent a huge logistical challenge (thousands of person-years of proofreading)."
- **p. 60:** "Unless and until the requirement for proofreading falls by at least 10,000x, it seems likely that proofreading a mouse brain connectome would rely on similar distributed teams."
- **p. 82, conclusion:** "the cost is large and uncertain (an estimated $7.5–$21bn)".

Search of the whole text (`person-year`, `person year`, `100,000`, `100k`, `0.3`, `mn`, `proofread`, `$20k`, `20,000`, `fly`, `FlyWire`, `hemibrain`; pages 12, 13, 21, 29 also as images): "~100,000" occurs once in a proofreading context (p. 8; the other hit, p. 19, counts voxels); "0.3–1mn" occurs once (p. 21 box). No passage relates the two figures or says what distinguishes them.

## PATHFINDER, bioRxiv 10.1101/2025.05.16.654254 v1 (CC-BY 4.0)

- **Abstract:** "Using a dataset of all axons in an IBEAM-mSEM volume of mouse cortex, we show that PATHFINDER reduces the error rate in axon reconstruction by an order of magnitude over previous state of the art, leading to an improvement in proofreading throughput of up to 84× relative to prior estimates in the context of a whole mouse brain."
- **Results:** "To demonstrate the effectiveness of PATHFINDER we therefore focused our analysis on the more challenging axons only." … "Prior work analyzing data on a similar spatial scale achieved a global (i.e., including axons, dendrites, and cell bodies) nERL of only 52% (Januszewski et al., 2018) and required two orders of magnitude more proofreading time for volumes of comparable size (Januszewski et al., 2018; Motta et al., 2019)."
- **Table 1** (axons; Stage, nERL, Splits, Mergers): FFN v1.5 (agglo) 82.0%, 23,085, 33; PATHFINDER 94.2%, 2,862, 702. (All rows in `chain.py`.)
- **Conclusions:** "PATHFINDER's nERL of 94.2% for axons in an IBEAM-mSEM volume of mouse cortex translates to an estimated proofreading throughput of up to 67,200 µm3/h for exhaustive axon reconstruction (Supplementary) — an 84-fold increase over previous „optimistic" estimates in the context of a potential whole mouse brain project (Jefferis et al., 2023)." … "Relative to recent work (Schmidt et al., 2024), the PATHFINDER reconstruction shows simultaneous improvement in split and merge error rates by an order of magnitude." … "PATHFINDER marks a turning point where the once-dominant cost of proofreading becomes comparable to the cost of image acquisition and processing at the scale of a whole mouse brain (Jefferis et al., 2023)."
- **Supplementary, Volume statistics:** "The total analyzed volume is a cuboid 80.4 × 84.8 × 99.2 µm3 = 676,338 µm3 in size".
- **Supplementary, Proofreading cost estimates (p. S12–S13):** "The human labor component of a whole mouse brain connectome project has recently been estimated at $6B-$20B, corresponding to 0.3-1 million person-years of work (Jefferis et al., 2023). The volume of a mouse brain was assumed to be ∼500 mm3 and therefore with a person-year of 2080 h, the shorter end of the estimate corresponds to a PT of 800 µm3/h." … "To estimate an upper bound of PT for the present study, we consider the time necessary to fix all errors affecting axons within the volume." … "This results in a PATHFINDER PT of 67 200 µm3/h, assuming 10 s as a optimistic mean time to fix a split or merge error." … "In order to be efficiently solved, errors also need to be detected and localized." … "In prior estimates (Jefferis et al., 2023), the proofreading effort for a whole mouse connectome was projected to last 10 years. At the originally estimated speeds, this would require an unrealistically large workforce of at least 30,000 full-time proofreaders. PATHFINDER reduces this by a factor of up to 84×".
- No dollar figure and no person-year figure for a whole brain *with* PATHFINDER appears in the text we read.

## MoGen (OpenReview HpIxllcNtb; search snippets)

- "We take the lower 300,000 person-years workload estimate of Jefferis et al. (2023), reduce it by a factor of 84 due to the use of PATHFINDER (Januszewski et al., 2025), and multiply the result by the 4.4% error reduction shown in our experiments".
- "At the scale of a complete mouse brain, this corresponds to an estimated savings of about 157 person-years of manual proofreading work".

## Viren Jain, Latent Space, 2026-11-30 (YouTube wxGF8K5Yk-0, automatic caption track `en-orig`, 00:43:06–00:43:59)

"So, you know, a couple of years ago the Wellcome Trust did a study on, okay, well how much would it cost to do a whole mouse brain? Connectome of a whole mouse brain. And, you know, they basically calculated it all out and found that the largest cost would be the human proofreading given the current error rates of automated systems. It would actually be something like $8 billion you know, of you know, basically put into human time of of proofreading all the mistakes that our algorithms are making, right? Since that time Mihail Yanevski on my team has developed a new automated approach called Pathfinder which reduces the number of errors by let's say two orders of magnitude roughly, right? So that gets to instead of $8 billion you know, it gets to something like $80 million or maybe even a bit less, right? And you know, that starts to be a number which is obviously significant, but for let's say like a grand milestone in science, you know, something at you know, on the order of hundreds of millions of dollars is not unprecedented at all, right? You know, especially for the first version of something."

("Mihail Yanevski" is the caption's spelling of Michał Januszewski, first author of PATHFINDER.) A search of the whole caption track for "axon", "84", "optimistic", "person", "Wellcome" and "Pathfinder" finds no other passage on this estimate; the conditions under which 84× was obtained are not named in the episode.

## Retellings (how it is retold; search snippets, 2026-12-10)

- BigGo Finance (2026-12-01): "Mihail Yanevski's Pathfinder approach cut errors by roughly two orders of magnitude, bringing the estimate to something like $80 million or less"; its table: "~$8B proofreading estimate, cut to ~$80M with Pathfinder".
- podwire.ai (Nov 30): "Pathfinder later reduced automated errors by about 100x, bringing a Wellcome Trust estimate for proofreading a mouse connectome down from roughly $8B to about $80M."
- BidClub (2026-12-07): "Pathfinder's roughly two-orders-of-magnitude error reduction implies mouse-connectome proofreading could fall from the earlier $8 billion estimate to around $80 million or less".

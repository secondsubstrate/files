# Q-090: what proofreading a mouse brain would cost, by the sources

A 2023 Wellcome report estimated the labour cost of human proofreading for a whole mouse connectome, a 2025 preprint (PATHFINDER) estimated a proofreading throughput, and a November 2026 podcast gave a dollar figure built on both. This folder traces each figure to its page, recomputes the arithmetic that links them, and records what we published from it. Page: https://secondsubstrate.org/articles/permutation-city-ai-column/ (section 9); registry records SS-0043 (corrected) and SS-0082 (new). A later section, "Machine cost of tracing", adds the computing side: five published estimates of the GPU time or cloud cost of tracing a whole mouse brain and one benchmark on a single dataset, and the derivation of a December 2026 preprint's "21,000 → 4,400 GPU-years" for "the tracing of large objects" (registry record SS-0083).

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/mouse-proofreading-cost
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only.

```sh
python3 chain.py                    # prints the table in results_chain.txt
python3 -m unittest test_chain      # checks that each source's printed numbers are reproduced
```

## Findings

1. **The Wellcome report gives two figures for proofreading and does not reconcile them.** Conclusion 5 (p. 8): "the ~100,000 person-years it might take today". Box under Figure 5 (p. 21): "0.3–1mn person years. At $20k per year per proofreader this translates into $6–20bn in total." At the box's rate, 100,000 person-years would be $2bn. A search of the whole text (and of the figure pages as images) finds no passage that says what distinguishes them. The rest of the report's cost figures follow from the box: $7–21bn for proofreading on p. 20 is $6–20bn plus $1bn at each end (the box gives $1bn as the most cloud hosting would add), and $7.5–21.7bn in all adds imaging and segmentation. The box says only "Based on estimates from the fly connectome"; neither figure's derivation is shown. (For scale only, and our arithmetic: p. 7 gives about 40 person-years for a fly brain today and a mouse brain "over 10,000 times longer" by wiring length; if labour scaled with wiring length, that would suggest roughly 400,000 person-years.)
2. **Later work uses the box figure.** PATHFINDER: "$6B-$20B, corresponding to 0.3-1 million person-years". MoGen: "the lower 300,000 person-years". Our SS-0043 and section 9 quoted only the ~100,000 figure until 10 December 2026.
3. **Where 84× comes from.** PATHFINDER converts the lower end (0.3 million person-years, 500 mm³, 2,080 h per person-year) into a proofreading throughput of 800 µm³/h, and its own result into "up to 67,200 µm³/h": the time to fix every split and merger in the axons of one 676,338 µm³ block of mouse cortex (about 1/740,000 of a 500 mm³ brain), at an assumed "optimistic" 10 s per error, without the time to find the errors. 67,200 / 800 = 84. From Table 1 (2,862 splits + 702 mergers, 10 s each) we get 68,300 µm³/h, within 2% of the printed figure. Against the report's other figures the same throughput would be 28× (100,000 person-years) or 280× (1 million).
4. **The "$8 billion → $80 million" claim** (Viren Jain, Latent Space, 30 November 2026, at 43:06; YouTube's automatic captions). "$8 billion" lies inside the report's ranges. The preprint gives no dollar figure for a whole brain; at the report's $20k rate its throughput gives 500 × 10⁹ µm³ ÷ 67,200 µm³/h ÷ 2,080 h per person-year = 3,577 person-years, about **$72 million**, close to "$80 million or maybe even a bit less" (an optimistic extrapolation of proofreading labour). Jain's own route is $8 billion ÷ 100 for errors. "Two orders of magnitude" is close to the estimated throughput gain of up to 84× (10^1.92), not to the preprint's errors ("by an order of magnitude"; in Table 1, 6.5× fewer splits and mergers than the preceding automated stage, at most 22× fewer than any stage listed, and more mergers than the preceding stage). The preprint itself says "two orders of magnitude more proofreading time" of 2018–2019 work on similar volumes. The podcast names none of the conditions of the 84×.
5. **Verdict under the rule fixed in advance (`RULE.md`, W2):** (i) holds; (ii) holds for the amount but not for the divisor Jain names (errors ÷ 100, where the preprint's 84× is throughput); (iii) does not hold. So, in the rule's terms, the $80 million does not follow from published figures as stated; a similar amount (about $72 million) follows only if the preprint's upper bound for the axons of one block of cortex is carried to a whole brain. The preprint takes that step for the size of the workforce ("reduces this by a factor of up to 84×"), not in dollars. (Our first draft said "can be reproduced from published figures"; the independent check pointed out that this conflated the two divisors.) The 84× is itself an estimate from counted errors and an assumed 10 s per error, not a timed trial.
6. **Not changed:** row WT23m of the connectome-forecast scorecard quotes the report's $7.5–21.7 billion, which the box's parts reproduce (rule W5); a link to section 9 was added under that table.

Kill criteria (`RULE.md` §5): (a) did not apply, as the report does not explain the difference; (b) did not apply, as the words were checked in the publisher's caption track; (c) the work took under one working day, one independent pass and one recheck of the fixes, at no cost.

## Machine cost of tracing (Q-094, added December 2026)

The figures above are about human proofreading. Five published estimates for a whole mouse brain and one benchmark on a single dataset give the **machine** cost of turning a mouse brain's images into traced neurons; `mouse-tracing-compute.csv` lists each with its microscope, voxel size, volume, step, GPU, unit as given, page and quote. They count different things.

```sh
python3 estimates.py                  # writes mouse-tracing-compute.csv and prints results_estimates.txt
python3 -m unittest test_estimates    # checks that each printed number is reproduced
```

1. **The preprint's "21,000 → 4,400 GPU-years" for "the tracing of large objects" shows its derivation, and it reproduces.** Wadduwage (bioRxiv, 7 December 2026), expansion light microscopy (LICONN, 18 × 18 × 24 nm voxels): ten test crops of 972 µm³ took 12,984 s with full FFN in float32 and 2,688 s with "fast FFN" on one B200 (Table 1, p. 9); about 1.03 million crops per mm³, 500 mm³ per brain, 365.25-day years (Methods, pp. 16–17). That gives 21,165 and 4,382 GPU-years (printed "about 21,000" and "about 4,400"; +0.8% and −0.4%) and 42 and 9 GPU-years per mm³ (printed "about 42" and "about 9"). The figures are for "large objects" — objects with at least 20,000 voxels inside a crop's margin and at most 350,000 in the crop (pp. 11–12) — and the preprint calls them "a lower bound for a full tracing pipeline", leaving out "small objects, stitching between crops, data movement and proofreading" and assuming the test volume's density of large objects "holds across the brain" (p. 11). The abstract's first figure, "over 20,000 GPU-years to trace a whole mouse brain", does not repeat the "large objects" qualifier. The passages of two retellings of 8 December 2026 that quote the figures omit both qualifications. (Our ideas-run probe had not found the derivation; it is in the PDF's Discussion and Methods.)
2. **Sheridan et al. (*Nature Methods*, 2023)**, electron microscopy: "1,000 contemporary GPUs … about 226 years" for "the processing of a complete mouse brain" with FFN, "assuming linear scalability". The volume is not stated; 500 mm³ at their FFN throughput of 0.07 µm³ per GPU-second (their prediction throughput on the zebra finch benchmark, Supplementary Table 5(A), p. 12, 1,000 P100 workers) gives 226.3 years (our arithmetic). Agglomeration is not counted.
3. **Wellcome (2023)**, electron microscopy at 10 nm: "Cloud compute costs for image registration and subsequent segmentation are estimated at $300–400mn" (p. 21). No GPU, rate or throughput is given, so it cannot be put in GPU-years by the report's own assumptions.
4. **Rodriques (blog, 15 July 2023)**, optical with barcodes, 50 nm: "roughly $2M at current cloud computing costs of $1.10 per A100-hour" (about 207 A100-years at that rate). The rate behind it, "one GPU-hour per 4.4 gigavoxels", is taken from Schubert et al. (SyConn2, *Nature Methods*, 2022), whose pipeline "requires existing dense neuron reconstructions": it takes an existing electron-microscopy cell segmentation as input, and its rate, timed on P100 GPUs, covers steps such as synapse extraction and morphology analysis, not segmentation itself. The post assumes the same rate for optical reconstruction on an A100. With the post's own numbers, 4 × 10¹⁵ voxels (one imaging pass) gives about $1.0 million and 4 × 10¹⁷ (all ~100 rounds) about $100 million; the voxel count behind "$2M" is not shown.
5. **E11 Bio roadmap (3 December 2024)**: "10-100x lower costs for segmentation efficiency compared to the Wellcome Trust estimate above", crediting local shape descriptors (Sheridan et al.). Applying that factor to the combined registration-and-segmentation budget of $300–400 million in the chart above it gives $3–40 million (our arithmetic).
6. **SkNeXt (arXiv, September 2026)**, super-resolution fluorescence: segmentation of a 0.3-PB hippocampal dataset "in approximately three days using a single NVIDIA RTX PRO 6000 Blackwell GPU", after manual proofreading of skeletons and with image access only along them. Not a whole brain; we do not scale it.

**Spread.** By each source's own assumptions, the whole-brain figures range in GPU-years from about 207 (Rodriques, A100) to 226,000 (Sheridan et al., P100-class), a ratio of about 1,090 (more than three orders of magnitude), and in dollars from $2 million (Rodriques) to $400 million (Wellcome), a ratio of 200. GPU generations (P100, A100, B200, Blackwell workstation) are named, not converted. The columns `usd_at_common_rate_OUR_ASSUMPTION` and `gpu_years_at_common_rate_OUR_ASSUMPTION` apply one rate, $1.10 per GPU-hour, to every GPU; they are our assumption and are not used in the text.

**What this does not show.** No two of these figures count the same thing: microscope (electron or optical), voxel size, volume (whole brain, large objects only, one dataset), step (registration, segmentation, tracing, post-segmentation analysis) and GPU differ. The spread is therefore not a measure of how fast tracing has become cheaper, and none of the figures is a measured whole-brain run.

Kill criteria (`RULE-q094.md` §5): (a) did not apply — all six give microscope, volume, step and unit; (b) did not apply — the derivation of 21,000 and 4,400 is in the preprint and reproduces within 1%; (c) did not apply — no published summary of these estimates was found (Keenable search, 2026-12-10), and the independent check knew of none; (d) under one working day of the AI coordinator, one independent pass, $0.

## Files

| Path | What |
|---|---|
| `README.md` | This file |
| `MANIFEST.sha256` | Every other file of the bundle with its SHA-256 |
| `RULE.md` | What we would say for each possible finding, fixed (and committed) before the podcast transcript and the preprint's supplement were read |
| `excerpts.md` | Short verbatim excerpts with pages or timestamps |
| `sources.csv` | Address, date, method, size and SHA-256 of each copy we read; the copies themselves are not published |
| `chain.py`, `test_chain.py`, `results_chain.txt` | The arithmetic, its tests and its output |
| `other_pages.csv` | Sentences on our other pages and files that name the same objects, with our codes |
| `RULE-q094.md` | Machine cost of tracing: word rules and kill criteria, fixed (and committed) before the preprint's full text, code and data records were read |
| `excerpts-q094.md`, `sources-q094.csv` | Short verbatim excerpts with pages; address, date, method, size and SHA-256 of each copy we read |
| `estimates.csv` | Each machine-cost estimate as its source gives it (the inputs) |
| `estimates.py`, `test_estimates.py`, `results_estimates.txt` | The arithmetic, its tests and its output; `estimates.py` writes `mouse-tracing-compute.csv` |
| `mouse-tracing-compute.csv` | The table: each estimate with microscope, voxel size, volume, step, GPU, unit as given, page and quote |
| `other_pages-q094.csv` | Sentences on our other pages and files that name the same objects, with our codes |

`registry_edit.py` (in our repository, not in this bundle) made the first draft of SS-0043 and SS-0082; the wording after the check was edited by hand (the list of edits is kept in our working repository).

What this does not do: it does not estimate what a mouse connectome will cost. It checks what the sources say and how one figure was carried to the next.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

## Note (16 December 2026): addresses of our internal files

In `RULE-q094.md` and `RULE.md`, paths to files of our working repository, which a reader of this folder cannot open, now read as what they point to: our ideas log, our operating rules, our registry of checked claims (`/registry/`), the address of the published file or folder on this site or the address of the page on this site. Only the paths changed: task numbers, dates, rules and results are as before, and nothing was recomputed.

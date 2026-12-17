# Q-094 — verbatim excerpts

Short excerpts (≤ ~40 words each) from the files in `sources.csv`; ellipses mark cuts. Page numbers are those printed on the page.

## P — Wadduwage, bioRxiv 10.64898/2026.12.03.771193 v1 (2026-12-07)

- **Abstract, p. 1:** "With the flood-filling networks (FFNs) currently demonstrated for light-microscopy-based connectomics (LICONN), it would take over 20,000 GPU-years to trace a whole mouse brain."
- **Abstract, p. 1:** "Scaled to a whole mouse brain, our fast FFN variant would bring the tracing of large objects from about 21,000 to about 4,400 GPU-years".
- **Results, p. 3:** "LICONN images expanded mouse cortex at an effective voxel size of 18 × 18 × 24 nm".
- **Table 1, p. 9** (ten test crops, one B200): full FFN, float32, 1 at a time — time "12,984 s"; fast FFN (mixed precision, 32 at once) — "2,688 s"; fine-tuned SegNeuron "2,281 s"; 4-block student "971 s".
- **Discussion, p. 11:** "Each test crop covers 972 𝜇m³ of tissue, so a cubic millimeter of LICONN cortex holds about a million such crops, and a mouse brain, about 500 mm³ (Wellcome, 2023), about 500 million."
- **Discussion, p. 11:** "the large objects of a cubic millimeter would take about 42 GPU-years with full FFN in float32 one object at a time, and about 9 with fast FFN".
- **Discussion, p. 11:** "For a whole mouse brain, fast FFN's figure becomes about 4,400 GPU-years against 21,000 for full FFN in float32, or about four years on a thousand B200s."
- **Discussion, p. 11:** "These figures assume that this volume's density of large objects holds across the brain, and they leave out small objects, stitching between crops, data movement and proofreading, so they are a lower bound for a full tracing pipeline."
- **Methods, Timing and cost comparison, pp. 16–17:** "The whole-brain estimate in the Discussion divides 1 mm³ by the tissue volume of a 500³-voxel crop at 18 × 18 × 24 nm (9 × 9 × 12 𝜇m, 972 𝜇m³; about 1.03 million crops) and multiplies by each method's mean crop time … on one B200 (Table 1: 1,298 s for full FFN in float32 one at a time, 269 s for fast FFN …)."
- **Same paragraph, p. 17:** "A year is 365.25 days, and a mouse brain is taken as 500 mm³ (Wellcome, 2023)."
- **Methods, pp. 11–12:** "Large objects are those that pass the benchmark's size rule below, of any class." Rule (p. 12): "at most 350,000 voxels in the crop and at least 20,000 inside the 16-voxel margin".
- **Introduction, p. 1:** "a recent assessment put a whole mouse brain at about 100,000 person-years with current practice (Wellcome, 2023)" (the report's lower of two figures; see Q-090).

## S — Sheridan et al., *Nature Methods* 20, 295 (2023; online 30 Dec 2022)

- **Introduction:** "Consider the computational time required by the current state of the art, flood-filling network (FFN): assuming linear scalability and the availability of 1,000 contemporary GPUs (or equivalent hardware), the processing of a complete mouse brain would take about 226 years."
- **Introduction:** "To reconstruct circuits in a full mouse brain, however, it will require the acquisition of around 1 exabyte of raw data".
- **Supplementary Table 5(A) Prediction, p. 12** (computational costs on the zebra finch benchmark): "FFN 1,000 (P100) 11,054 0.07" (workers; total process time, s; throughput, µm³ / GPU seconds).
- **Results/Methods (main text):** "We therefore only consider inference costs for all affinity-based networks, since agglomeration is a post-processing step done on the CPU. … we do not count FLOPS during FFN agglomeration".

## W — Wellcome 2023, "Scaling up connectomics"

- **p. 20:** "by far the largest fraction ($7–21bn) is spent on proofreading, followed by registration and segmentation ($300–400mn) and imaging ($200–300mn)."
- **p. 21, box under Figure 5 (image):** "Registration and segmentation: Cloud compute costs for image registration and subsequent segmentation are estimated at $300–400mn."
- **p. 21, same box:** "A single multibeam SEM can image ~5 mm³ at 10 nm resolution per year. To image the 500 mm³ of the mouse brain in 5 years …"
- **p. 54:** "Throughout this report, we have used 10 nm isotropic voxels as a standard size."

## R — Rodriques, blog post, 2023-07-15

- **Section on imaging:** "we would need to image roughly 0.5 cubic centimeters at roughly 50nm^3 isotropic resolution, and each voxel would need to be imaged roughly 100 times … This corresponds to roughly 4*10^17 voxels".
- **Section "Reconstruction":** "For reconstruction and segmentation, a detailed analysis is not provided in the Wellcome piece. However, Schubert et al. [7] estimated that reconstruction of EM data requires roughly one GPU-hour per 4.4 gigavoxels."
- **Same section:** "if we assume conservatively a similar computational requirement of one hour of a NVidia A100 per 4.4 gigavoxels, then reconstructing the entire brain at 50nm isotropic resolution would require roughly $2M at current cloud computing costs of $1.10 per A100-hour."
- **Same section:** "in the limit of perfect optical barcoding, segmentation and even reconstruction per se may not even be necessary".

## C1 — Schubert et al., *Nature Methods* 19, 1367 (2022), SyConn2 (cited by R)

- **Main text:** "Here we introduce SyConn2, which requires existing dense neuron reconstructions".
- **Main text:** "The SyConn2 processing speed was about 34 megavoxels per hour per central processing unit (CPU) core and 4.4 gigavoxels per hour per graphics processing unit (GPU)." … "about US$2,000 per teravoxel of 8-bit raw VEM data at a voxel size of 10 × 10 × 25 nm3".
- **Methods, Cost estimation:** "24 compute nodes (n1-highmem-32), each with 2 Tesla P100 GPUs … to store the input data (aligned EM data, cell segmentation, myelin, sj, mi, vc and synapse type predictions)."

## E — E11 Bio roadmap (Payne; December 2024)

- "Here are estimates for time and cost to scan and reconstruct one mouse connectome using electron microscopy-based technologies, adapted from a Wellcome Trust report" — followed by a chart (image): "REGISTRATION & SEGMENTATION $300-400mn".
- "by using GPU-efficient segmentation methods such as local shape descriptors[14], PRISM can achieve 10-100x lower costs for segmentation efficiency compared to the Wellcome Trust estimate above." (ref. 14 = Sheridan et al., doi:10.1038/s41592-022-01711-z)
- "By using light-sheet microscopes and expansion microscopy, we can achieve similar resolution and throughput as electron microscopy at 1/10th the cost".

## K — SkNeXt, arXiv:2609.09832v1 (2026-09-09)

- **Abstract, p. 1:** "we reconstructed neurons from a petabyte-scale super-resolution fluorescence dataset of the mouse brain on a single GPU within one week, without requiring exhaustive dense inference across the complete imaging volume."
- **p. 8:** "We next applied SkNeXt to a substantially larger, 0.3-PB super-resolution hippocampal neuronal dataset".
- **pp. 8–9:** "Following skeleton proofreading, we performed skeleton-guided instance and semantic segmentation over the entire 0.3-PB dataset. … the complete segmentation inference was finished in approximately three days using a single NVIDIA RTX PRO 6000 Blackwell GPU."
- **p. 8:** "proofreading a SkNeXt-generated skeleton required approximately 0.5 person-hours per neuron".

## Retellings (W4)

- **hangingcontext.com, 2026-12-08** (Keenable snippet): "Reconstructing every neuron in a single mouse brain with standard flood-filling networks would take 21,000 GPU-years … cutting the estimate for a whole mouse brain from 21,000 to 4,400 GPU-years."
- **newsy-today.com, 2026-12-08:** "a mixed-precision flood-filling network that reduces whole-mouse-brain neuron reconstruction from about 21,000 GPU-years to 4,400". The quoted passages omit both qualifications ("large objects", "lower bound"); the Hanging Context page itself returned 404 to us, so only the search snippet was read.

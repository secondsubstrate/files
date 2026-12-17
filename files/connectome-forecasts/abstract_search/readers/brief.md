# Reading task: conference abstracts that report a connectome map

You read passages cut from conference abstract volumes (Cosyne, FENS Forum, Society for Neuroscience). Each passage is headed
`===== PASSAGE k of n | <file id> | lines a-b =====` and holds about 60 lines of the volume around a search hit, so a passage
usually contains several abstracts, most of them irrelevant, and may start or end in the middle of an abstract.

Read EVERY passage in your input file(s) completely, with the Read tool (in pieces of at most 700 lines; do not skip, do not
sample, do not rely on grep alone). For each abstract inside a passage decide which class it falls in:

- **A — reports a map as existing.** The abstract itself reports, as a result already obtained (not a plan), an electron-microscopy
  (or other synapse-resolving) map of nervous tissue made by the authors' own project: an image volume that has been acquired, an
  automated segmentation with synapses, or a wiring diagram / connectome (neurons and the connections between them), AND it names
  the species and what is covered (whole brain, whole central nervous system, a nerve cord, an optic lobe or other named region, a
  stated volume such as a cubic millimetre). Typical wording: "we have reconstructed", "we present the connectome of", "has been
  imaged", "we generated a dense reconstruction of". Species of interest above all: fruit fly (Drosophila) adult or larva,
  zebrafish, mouse, human; but record any species.
- **B — plan or work in progress.** Same kind of object, but described as planned or under way: "we will", "we are reconstructing",
  "is under way", "ongoing", "we aim", "towards a", a methods proposal.
- **C — uses a map that others (or the same group earlier) already published**, e.g. analysis of the hemibrain, FAFB/FlyWire,
  MICrONS or H01 data sets, without reporting a new map. Record it only if it states something about the extent or completeness
  of the map at that time (e.g. "the whole-brain connectome is now complete", "X% of neurons proofread").
- **D — irrelevant** (MRI "connectome", tracer maps, light microscopy, anything else). Do not record; only count.

When in doubt between A and B, or A and C, record it and say what the doubt is. Do not use outside knowledge about when a data set
was published: classify from the wording of the abstract only. Do not search the web.

Write your result to the output file named in your task, as Markdown, one entry per recorded abstract (classes A, B, C):

```
## <class A/B/C> | <file id> | passage k | lines a-b
- presentation number / poster number: ...
- session date and time as printed (or "not printed in the passage"): ...
- title: ...
- authors (first three, last three) and affiliations as printed: ...
- species; what is covered; kind (image volume / automated segmentation / wiring diagram): ...
- verbatim sentences that carry the claim (copy exactly, keep line breaks out, do not paraphrase): "..."
- why this class; any doubt: ...
- abstract cut off by the passage edge? yes/no
```

At the end of the file add a table: for every passage (file id, k) — number of abstracts in each class (A, B, C, D). Every passage
of your input must appear in that table; this is how I check that nothing was skipped.

Your final message: the output file path, the number of passages read, the number of entries per class, and the two or three
strongest class-A entries in one line each. Report only what you read; if you could not read part of the input, say exactly which
passages.

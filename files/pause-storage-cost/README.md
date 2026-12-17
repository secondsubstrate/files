# What keeping a paused emulation would have to store, and what storage costs: published estimates

Published estimates of how much data a human brain or its emulation would need, what exactly each one counts, and the price of storing it as each source gives it, with one column of our own arithmetic at a published archive price. Used in section 7 of the essay [The right to leave](/articles/right-to-leave/) ("A right to leave without a right to run") and in registry records SS-0089 and SS-0090. Task Q-106, 12 December 2026.

## Files

- `RULE.en.md`: English edition of the inclusion rule and the wording rule. The rule was committed to our repository before the table was compiled; numbers from search snippets had already been seen (see the caveat in the file).
- `search_log.md`: what we searched, what we included and what we left out, with reasons.
- `table.csv`: one row per estimate: source, year, what is stored, kind, volume and unit as given, price and rate named by the source, running cost named by the source, share of storage in running cost where the source names it, a verbatim quotation and where it is.
- `compute.py`: converts volumes to terabytes and computes a yearly cost at our assumed archive price; writes `results.csv`. Run `python3 compute.py` in this folder (Python 3.10 or later, standard library only).
- `test_compute.py`: tests of the unit conversion and of the sources' own arithmetic where it can be checked (Binder's $2.4 billion a year for 10 EB at about $20/TB-month; Collins et al.'s $2,262,700,000 for 205.7 EB at $11/TB; AI Impacts' $0.007–0.07 an hour). Run `python3 -m unittest test_compute` in this folder.
- `results.csv`: output of `compute.py`.
- Quotations in `table.csv` are verbatim except that exponents flattened by PDF extraction are written with `^` (10^15), citation markers are shown as [ref. N] and whitespace is normalized; "..." marks omitted text.
- `saved_texts.csv`: SHA-256, size, address and date of our saved copy of each source. We do not republish other authors' texts; the hash identifies our copy and is not a way to verify a new download.

## What the table shows

| What is stored | Volume | Source | Price named by the source |
|---|---|---|---|
| Information the brain stores (memory content) | probably 10–100 TB | AI Impacts | $300–3,000 of storage at $30/TB; between a twenty-millionth and a seventy-thousandth of the cost of the brain's computation (on its TEPS-based estimate) |
| Memory a running emulation needs, by level of detail | 50 TB (population model), 8,000 TB (spiking network), 10,000 TB (electrophysiology), up to 10⁹ TB and more for finer levels | Sandberg and Bostrom 2008, Table 8 | the year $1 million (2007 dollars) buys that much memory (RAM), not archive storage |
| Memory of a real-time human brain simulation (about 10 KB per neuron with synapses) | 1–3 PB | State of Brain Emulation Report 2025 (site version) | none |
| Synapse state held in memory while running | roughly 1–5 PB, depending on precision and pruning (pruning not validated for biophysical simulations, by the author's account) | Binder 2026 | none for storage; running: $20,000–80,000 an hour |
| Structured connectome (about 100 bits per synapse) | about 2 PB | Binder 2026 | none |
| Raw scan, 18 nm voxels, 1 byte per voxel | 205.7 EB | Collins et al. 2025 | about $2.26 billion of hard disks at $11/TB (2023), one-time |
| Raw scan, 10 nm, compressed 100-fold | 10 EB | Binder 2026 | roughly $2.4 billion for one year at about $20/TB-month (standard cloud storage) |
| Raw scan, 10 nm | 1–1.4 ZB (1 byte per voxel) or 2–2.8 ZB (2 bytes per voxel) | State of Brain Emulation Report 2025, two versions | none |
| Full state of an AI system (not an emulation) | not given | Bostrom and Shulman | a proposed allocation of "perhaps on the order of 0.1% of the budget" |
| Archive copies of emulations (in a scenario) | not given | Hanson, *The Age of Em* (author's summaries) | "Ems can afford to save archive copies at least every 5 subjective minutes"; "Slow retirement is very cheap" |

The estimates span from tens of terabytes to zettabytes because they count different things; they are not rival estimates of one quantity.

**Our arithmetic (an assumption, not a source's figure).** At one published archive price, $0.00099 per GB-month (Amazon S3 Glacier Deep Archive, read 12 December 2026; decimal units), a terabyte costs $11.88 a year. A year of 1–5 PB then costs about $12,000–59,000; a 10 EB compressed scan about $119 million; a 1–2.8 ZB raw scan about $12–33 billion. Retrieval, requests, extra copies and migration to new media are not included.

## What it does not show

- No source we found prices a paused emulation, and none says whether the working state of an emulation would be enough to restart it or whether the scan would also have to be kept. Whether a pause is cheap depends on that.
- These sources do not establish how much state is enough to reproduce a person; they are engineering estimates for models that do not exist, and the roadmap calls its own figures "merely order of magnitude estimates".
- Storage prices change, and a cloud archive is one choice among several; the sources' prices are from different years.
- Keeping data is not the same as being able to run it later: hardware and software age (the essay lists this as a separate open question).
- We do not estimate the cost of a restart beyond the running costs a source names.
- The search was not exhaustive (see `search_log.md`).

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/pause-storage-cost
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

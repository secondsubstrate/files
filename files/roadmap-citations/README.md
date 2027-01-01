# Which fields still cite the 2008 Whole Brain Emulation Roadmap?

OpenAlex metadata for works citing [Sandberg and Bostrom’s report](https://openalex.org/W7225212055), retrieved on 21 December 2026 UTC. The unit is a work ID. The field comes from its primary topic. The files contain no citation passages.

## Repeat the count

Run `python3 count.py` here with Python 3.9 or later, standard library only, without optimisation. No network access is needed. The script prints the article figures, checks the annual table row by row and recreates both sample selections. It compares recorded judgements. It cannot reproduce a reader’s judgement.

- [Counting rule](RULE.en.md) and [preview](probe.csv). The preview preserves IDs and fields in first-page order on 19 December, before the rule.
- [Report](report.csv) and [standard list](records.csv). The latter holds short IDs, publication years, primary topic IDs and fields from [the citing works query](https://api.openalex.org/works?filter=cites:W7225212055&per-page=200&page=1), pages 1 and 2. Prefix short IDs with `https://openalex.org/` to look up works. The live index can change. We found no second report ID in the title search or repeated DOI among the 307 available. Versions or chapters can have separate IDs.
- [Field counts](fields.csv) for 2009–2026. Percentages use all records with a year in the period, including Unknown. Empty years have blank percentages. Total pools records across years.
- [Counter reconciliation](links.csv). Extra IDs in the [wider query](https://api.openalex.org/works?filter=cites:W7225212055&include_xpac=true) map to themselves for expansion records or to their parent work for components. Take the union of counted IDs and standard IDs. See [counter coverage](https://help.openalex.org/data/works/attributes/#cited_by_count). These extras never enter the field table.
- [Sample checks](audit.csv) in selection order. The arbitrary prefix `Q-188|` fixes the random order of IDs. Keep it unchanged to reproduce the sample. The two columns give topic and field judgements by separate AI systems. Titles are included for the two examples in the article. Both checks questioned the bottlenecks paper because a technical forecast in the Journal of Artificial General Intelligence has the topic “Neuroethics, Human Enhancement, Biomedical Innovations” in Arts and Humanities.
- [Script](count.py) and [licence](LICENSE). OpenAlex metadata are CC0. Our code is MIT licensed and our own text and tables are CC BY 4.0.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/roadmap-citations
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

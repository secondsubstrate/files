# Counting rule for the roadmap study

English rendering of the protocol recorded on 21 December 2026 before the full download. The clarification at the end describes what the two checks actually did.

## Prior knowledge

On 19 December the counter read 386 and the standard list reported 355 results. A text search gave 279 results, a different measure. The first 200 records in list order were a non-random preview. All had primary topics and dates in 2010–2026. The largest fields were Arts and Humanities (90), Computer Science (53), Neuroscience (13), Social Sciences (11) and Physics and Astronomy (9). There were 93 articles, 41 book chapters and 25 preprints.

We therefore expected Arts and Humanities to outnumber Computer Science and Neuroscience together over the whole period. We made no prediction about changes over time.

## Selection and count

1. Check the 2008 report and search titles for “whole brain emulation” and “roadmap”. Check possible duplicates by title, authors, year and ID. Count only citations to W7225212055. Report overlap and additional IDs for any confirmed duplicates separately.
2. Retrieve every page of the standard OpenAlex list with `filter=cites:W7225212055`, without year, type or topic restrictions. Check distinct work IDs against the list size and investigate differences from the report counter, including wider coverage. Recheck repeated pages and stop if incomplete. Keep distinct versions with distinct IDs. Report repeated DOIs, missing years and years outside 2009–2026 separately.
3. Use the OpenAlex ID and name of the field of the primary topic. Retain missing topics or fields as Unknown. For each year and the full period divide field counts by all records in that period. Leave shares undefined for empty years. Treat 2026 as incomplete and allow for indexing delays. Compare Arts and Humanities with Computer Science plus Neuroscience. A lead is robust to missing fields if its size exceeds the Unknown count. Flag uncertain years and withhold an overall result if missing fields could erase the overall lead. Describe annual variation only.
4. Sample without replacement by sorting short work IDs by the SHA-256 digest of the UTF-8 string `Q-188|W…` (substitute the work ID for W…) and taking the first 25. Verify year, topic and field against individual metadata. Assess plausibility from title and venue where available, recording reasons for compatible, questionable or unclear judgements. Retain the original classifications. Do not infer the purpose of a citation from metadata.

## Clarification after the count

The rule left the sampling population and the emphasis of the judgement open. The first check sampled dated records and assessed topic fit to the title, allowing interdisciplinary work. The second sampled the entire standard list and stressed field fit to the venue. The same IDs came up in the same order. The judgements are not corrections or estimates of classification error.

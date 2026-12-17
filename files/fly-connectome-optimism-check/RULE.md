# The reading rule (fixed before the essay and the full texts were read)

This rule was committed to our working repository on 15 December 2026 at 03:04 UTC, before the essay, the full texts of the works and any responses were read. This is its text for readers; internal file paths are replaced by the names of the files in this folder, and nothing in its content has changed.

**Disclosure.** Before the rule was committed we had seen only what our task description recorded: the essay's address and date, two excerpts from it ("an empirical claim—a hypothesis—that time and toil will test"; "with as few as one or zero free parameters"), a list of identifiers of the works as our idea pass recorded it, and one search excerpt about the rebuild arXiv:2611.31644. Already known to us from our own published pages: the table of [simple comparisons](https://secondsubstrate.org/articles/connectome-function-baselines/) and our [census of fly-connectome simulations](https://secondsubstrate.org/articles/fly-connectome-simulations-census-2026/). The rule sets what is recorded and how it is decided, not what the reading finds.

## The event

Benjamin de Bivort, "Is our optimism about the fly connectome warranted?", The Transmitter, 14 December 2026, https://www.thetransmitter.org/connectomics/is-our-optimism-about-the-fly-connectome-warranted/.

## The list of works

1. The list is taken **from the essay as a whole**: every work the essay refers to (by link or by name) as a simulation or model built on a fly connectome, or as a caution about such models. Nothing is added or removed. If our task's list differs from the essay, the essay's text wins and the difference is recorded.
2. The essay's links to anything else (the connectomes themselves, worm work, general reviews, news) go into a separate list, `essay_links.csv`, marked `not a fly simulation claim`, and not into the table.
3. One work, one row. If the essay credits one work with several successes, the row is one and the wordings are listed.

## Which version is read

The journal version if its full text is open (publisher's site, PMC, Europe PMC); otherwise the latest preprint version; the version is recorded in the row. No paid downloads. If only the abstract is open, every assessment field is `not assessed`, with a note of what was available. The words `none` and `not shown` are used only on the basis of the full text of the version, including methods and figure legends; supplementary material if available, otherwise the note says `supplement not read`.

## What is recorded (`table.csv`)

- `id`: E1, E2, … in order of appearance in the essay;
- `work`: authors, year, venue, identifier;
- `version_read`: journal / PMC / preprint vN / abstract only / not open;
- `essay_wording`: **the essay's wording**, a verbatim excerpt about the work, at most 40 words;
- `claim_structure_to_function`: yes / no / partly, whether the work's claim goes from structure to function in the sense of item 1 of the [inclusion rule](https://secondsubstrate.org/files/connectome-function-baselines/INCLUSION_RULE.md) of the simple-comparison page (a connectome, or a quantity read from it, predicts or explains a measured function: neuron responses, activity correlations, behaviour), and what exactly was measured;
- `measured_function_compared`: which **measurements** the model was compared with quantitatively (what, how many units, which measure, the number, where published); `qualitative only` if the comparison is in words or by picture; `none` if the model is compared only with itself or with a task;
- `free_parameters_authors`: **free parameters in the authors' words**: what the authors call fitted, trained or tuned (number and kind), a verbatim excerpt of at most 30 words; `not stated` if the text gives no number. We do not count beyond the authors' words; parameters taken from the literature are listed separately as `fixed from literature`;
- `comparison_uses_less`: **comparison with a predictor that knows less** (definition of item 3 of the same inclusion rule: a predictor without the wiring diagram, such as distance, a constant answer, the majority answer or chance, or with less of it, such as a count or sum of paths, a linear sum on the same weights, the same model on shuffled or random wiring): `shown by the authors` (which, the number) / `not shown` / `shown by others` (who, where, the number);
- `independent_checks`: published independent checks (reproductions, rebuilds, tests on new data, our pages and registry records), each with an address and one sentence on what was found;
- `our_rows`: links to analysis we have already done (row of the simple-comparison table, row of the census, `Cnn`, registry record, `SS-nnnn`). Where one exists, it is **carried by reference**, not retold; new fields are filled from the primary source only where our analysis lacks them;
- `quote`: a verbatim excerpt of the primary source on which the row's main field rests, at most 30 words;
- `note`.

The inclusion rule of the simple-comparison page is not changed and is used as a definition of "from structure to function" and of "a comparison with a predictor that knows less". A work on the essay's list enters this table whether or not it would have entered that page's table: there the condition was a published check of ours, here the essay sets the sample.

## The essay's own claims

A separate file, `essay_claims.csv`: general statements of the essay that can be checked (in particular "as few as one or zero free parameters" and the hypothesis that structure and function are tied more strongly in flies than in worms), with a verbatim excerpt, the work the essay refers to, and what that work says. Evaluations and forecasts are recorded as they stand and not checked.

## Search for responses and independent checks (`search_log.md`)

One pass; queries and numbers of results are recorded before anything selected is read:

1. Responses to the essay: a web search engine, two queries by meaning (the essay's title; a check of the works it lists), window from 14 December 2026.
2. For each work in the table: citations through Europe PMC and OpenAlex (free APIs) and one web query by meaning ("reproduction / rebuild / test on new data / comparison with a baseline"). At most three works per row and fifteen in total are selected for reading by title; selections and reasons for rejection are recorded.
3. "Not found" means "not found by this pass", and is written so.

## What our numbers say about the essay's hypothesis

The note's section on this is built only from the **published** numbers of rows 1–5 of the simple-comparison table (worm, rows 1–4; fly, row 5), word for word. Recorded in advance, whatever the reading finds, is what they cannot say: statistics of different rows are not comparable (as that page says); one fly row against four worm rows, chosen by us, gives no fly-versus-worm comparison; a check of the list neither confirms nor refutes the hypothesis. No new calculation.

## Saved texts

The essay and the primary sources are saved in our fetch cache (outside this folder); `saved_texts.csv` gives hash, address, date, method and completeness. Only short excerpts appear in the tables.

## Stopping criteria

(a) Every work on the list is already in the simple-comparison table with nothing new to say: no note. (b) A published analysis of the essay doing the same check is found: a link to it instead of a note. (c) More than half the primary sources are closed: the table stays internal. (d) Ceiling: half a day, no spending, no new calculations.

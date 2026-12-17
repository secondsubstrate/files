# Inclusion rule: which of our checks enter the table of baselines

Committed before the table was assembled (13 December 2026). No new calculation is made for the page; every row restates a published page of secondsubstrate.org or a published entry of its claims registry.

## Unit

One row is one **case**: a work by others (a paper, a preprint, a project page or a benchmark release) together with one claim in it.

## A case is included when all of the following hold

1. **The claim goes from structure to function.** The work says that a connectome, or a quantity read from it (the wiring diagram, synapse counts, membrane contact, paths in the diagram, or a model whose connections are set by it), predicts or accounts for a measured function: responses of neurons to stimulation, correlations of activity, or behaviour.
2. **We published a check of that claim** before this rule was committed: an article on secondsubstrate.org (not a draft) or an entry on its registry page.
3. **The check reports at least one comparison** of the work's predictor against a **reference that uses less**: a predictor that does not use the wiring diagram (distance between neurons, a constant answer, the majority answer, chance), or uses less of it (a count or sum of paths, a linear sum on the same weights, the same model on shuffled or random wiring). A comparison is counted whether we computed it or the authors did.

## Included regardless of the outcome

- A case enters whether the comparison favoured the work, went against it, or was undecided.
- A case enters when the authors themselves showed the simple comparison; the row is then marked "shown by the authors".
- If several of our pages check the same claim, they form one row, and every comparison they report is listed.

## Not included

- Reruns or reproductions of a published number with no reference predictor (for example, the reruns in our census of fly-connectome simulations, or a reproduction of a figure on its own).
- Checks of a model against perturbed versions of itself with no reference that uses less (for example, noise added to weights), unless the page also reports such a reference; then only that comparison is used.
- Checks whose only comparison is against a predictor that uses more than the work's (for example, synapse density in place of synapse count) or that test how well the work's own predictor generalises (for example, leaving one connection out).
- Claims that do not go from structure to function (precision of synapse sizes, forecasts, surveys, law).
- Benchmarks or works that make no connectome-based claim.
- Our own preregistrations without results, and summary pages (they restate other pages, which are screened instead).
- Registry entries that only report what a work says, without a check of ours.

## How the rule is applied

Every article listed on secondsubstrate.org/articles/ and every registry entry of kind `assessment` is screened, and the decision for each, with its reason, is written to `screening.csv` in this folder before the table is written.

## Stop rule (from the task)

If fewer than six cases pass, there is no separate page; a paragraph is added to the summary of the worm checks instead.

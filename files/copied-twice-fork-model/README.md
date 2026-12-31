# Copied twice: our rules in a published model of forked agents

Files behind one paragraph of [If you were copied twice](/articles/copied-twice/) (the rule on debts). December 2026.

**The question.** Our page proposes that a promise to act binds only a copy that reaffirms it after waking, that a promise to refrain binds every copy, and that a debt from before the split is collected once. The page left open how copies coordinate a payment that must be made exactly once. R. R. Mahapatra published a simulation of that case for forked software agents ("Who keeps the promise", *Mind Frontier* No. 61, [his page](https://rajeshrmahapatra.com/papers/mind-frontier/u1026-who-keeps-the-promise.html)), with five rules of his own. We rebuilt his model from its description and ran our rules in it.

**Status: exploratory.** Before any code we fixed a test of the rebuilt model: one reading of his description under which every figure in his main table comes within one percentage point. 19 of the 20 figures passed with readings fixed in advance; the last, how often his random control leaks secrets (27.2%), did not (11.9%, 39.4% and 49.1% under the three readings fixed in advance, 20,000 forks). His text says how that control assigns payments, not secrets. Only after seeing the figure did we try "each copy is bound to a secret with probability 0.5, ignoring R", which gives 27.4% (20,000 forks) and 27.1% (400,000). Under our own advance rule, his model is therefore not reproduced; everything below rests on that one later reading, which enters none of our own calculations.

**What we found** (realistic case, 400,000 simulated forks; standard errors of the payment shares below are 0.04 points or less, of the share of secrets leaked 0.03; all in the tables).

- If every copy that reaffirms a payment pays it ("R1"; a copy shut down before the due date cannot pay), two or more copies send the payment in 7.3%, 25.7% and 74.6% of payments when a copy that remembers the promise reaffirms it with probability 0.25, 0.5 and 1. "Sent twice" is the author's measure: our debt rule says the total recovered cannot exceed the debt, so the creditor must return or refuse the excess; we did not simulate the return.
- The creditor's claim leaves no payment missed in the end, but the share not paid by the due date is 57.8%, 29.4% and 3.2%.
- Of the procedures we tried, two sent each payment once: (a) copies pay an earlier debt only when the creditor claims it ("R2"; a rule our page does not state; we assume the creditor claims after the due date, so nothing is paid before it), and (b) reaffirmations go to a record every copy can see and the first excludes the rest ("R1 + record"). (b) has no handover: at *a* = 1 the payment is late in 10.1% of cases (1.9 points because nobody reaffirmed, 8.2 because the copy that reaffirmed first was later shut down). Like the author's ledger, (b) decays when copies cannot reach the record: sent twice in 59.7% of payments at a partition probability of 0.8.
- If a copy can know it is bound to keep a secret only by remembering the promise, the copies that forget it disclose as under the author's "copy everything": 11.9% of secrets leak. If every holder can learn it is bound, none leak.
- Check-ins, as promises to act, are missed on 57.8%, 29.4% and 3.2% of evenings.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/copied-twice-fork-model
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Files

| file | what it is |
|---|---|
| `RULE.en.md` | an abridged version of the reading rule and the preregistration (both fixed before the code), with the outcome appended |
| `fork_model.py` | the model and all rules; `python3 fork_model.py all` rewrites the five tables (about 20 seconds; Python 3 and numpy) |
| `test_fork_model.py` | 17 tests: the author's minimal case and exact formulas, and our rules in small cases; `python3 test_fork_model.py` |
| `reproduction.csv` | his five rules under every reading of his description, and his ledger under network partition, at 20,000 and 400,000 forks, against his printed figures; `posthoc = True` marks readings chosen after seeing his figures |
| `results.csv` | our rules: R1, R2, R2′ (every remembering copy pays, nobody claims: equal to his "copy everything"), R2′ + creditor (equal to R1 at *a* = 1), R1 + record under partition; with his "copy everything" and ledger rows; per cent, with standard errors by fork |
| `secrets.csv` | secrets leaked: S1 (a copy knows only through memory), S2 (every holder knows) |
| `checkins.csv` | check-ins per evening and evenings without a call, by *a* |
| `boundaries.csv` | his ledger under network partition, realistic case, a separate run (his figures: 0.047, 0.093, 0.189, 0.384, 0.774) |
| `saved_texts.csv` | the copies of the author's two texts and of one related paper that we read: address, date of download, method, SHA-256 and size; the copies themselves are not republished |
| `LICENSE` | terms of use of these files |
| `README.md`, `MANIFEST.sha256` | this file, and the list of every other file with its SHA-256 |

Columns of `results.csv`: `reading`, `a` (probability that a copy that remembers the promise reaffirms it), `p` (partition probability, drawn per payment), `twice` (sent by two or more copies), `missed_final` (after the creditor's claim), `not_on_time` (before it), `wrong` (paid by, or collected from, a copy below his continuer threshold of 0.3, or a stranger; our rules do not use that threshold, so for them this is his measure, not a breach), `D` = `twice` + `missed_final`; `*_se` are standard errors.

## Limits

The model is the author's toy, and he says so: how often real copies forget, are reset or are shut down is not known. The grid for *a* is a grid, not an estimate. We assume every copy inherited enough to pay all six payments. The author's own code was not available to us; the reconstruction rests on readings of his text, listed in `RULE.en.md`, and on one reading chosen after seeing his figure. Nothing here was reviewed by the author or by any philosopher or lawyer. An AI model from a different developer re-implemented the calculation independently; its numbers agree with ours within sampling error.

The author's text is not redistributed here. Its address, date of download and SHA-256 are in `saved_texts.csv`.

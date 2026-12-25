# How Often Is Silence Counted as Consent?

These files follow the nine entries in our earlier [table](https://secondsubstrate.org/files/advance-consent-stability/table.csv). The [source manifest](https://secondsubstrate.org/files/advance-consent-stability/saved_texts.csv) identifies the saved copies. For C2 we used the available portion of the author PDF as text, which ends mid-sentence. The required passages are present. We reproduce no source papers here.

We fixed the rules on 18 December 2026 (commit `aac19dca36ce66461c5e407cf60260d3ae7b00c1`) after seeing the published counts and before recalculating rates. This is a follow-up on a fixed set of works. A targeted search for earlier reviews of passive consent and repeated decisions found related discussions but no equivalent recalculation. The search could have missed one.

## Reproduce the tables

Run `python3 calculate.py` with SciPy (tested with 1.17.1). This reads `counts.csv` and replaces `rates.csv` and `comparisons.csv`. The study IDs, locations and reasons for missing estimates are in `inventory.csv`. Empty input cells mean a category was not used. Unknown retention is never coded as zero. No work supplies a matched comparison of formal withdrawal with changed survey answers.

- **A3.** Read each column of Table 2 separately by association. A is the number reporting a life event, eligible for the follow-up item. R adds unchanged or stronger (same), doubt and changed. X is changed. People can recur across waves. The remainder has no classified answer here. We cannot assign a reason. We exclude the separate question about revising a directive.
- **B1.** A counts people mailed the survey, once each, including those sent a reminder. Delivery is unknown. T1 is the earlier choice on access by next of kin after death. T2 is the survey. For each T1 group add its two Table 3 counts to get R. X counts switches to the other option. The totals agree with Table 2 and Results. Of 1,680 mailings to distinct people, 1,207 yielded returns, including 43 survey refusals. The 473 without returns and 43 refusals together account for 516 outside R. We do not split either disposition by prior choice. The investigators matched the sample on age and sex and oversampled initial restrictors.
- **C2.** A counts previously registered people by screen, X counts removals, C = A − X counts retained registrations. Only the checkbox screen could be left blank. There R = X and all C = 307 retentions occurred without a selection. With mandatory choice R = A and all 353 retentions were explicit. Figure 3 checks the same totals by wave group (236 + 430 initially registered, 2 + 4 removed). We cannot cross wave with screen. The only combined estimate is the fraction of retentions without a selection in this particular mix of screens.

## Read the outputs

`rates.csv` gives k, n, percent and two-sided exact 95% Clopper–Pearson limits in percent. For k of n the limits use beta quantiles at 0.025 with shapes k and n−k+1 and at 0.975 with shapes k+1 and n−k, with endpoints 0 for k = 0 and 1 for k = n. These descriptive intervals assume independent Bernoulli trials with a common probability within each estimate, conditional on the design. For the combined screen fraction this treats retained people as draws from the observed mixture. It does not model variation in how screens are assigned. Identities have empty limits. No interval addresses response bias, dependence across survey rounds or generalisation to a wider population.

- **X/A** gives observed changes per person asked. **R/A** gives coverage. **X/R** gives changes among classified answers. A3 and B1 rely on author classifications. Requiring demonstrable explicit selections would leave only the mandatory C2 arm for a two-way comparison.
- **S_blank/C** gives blank screens among retained registrations. In the combined row this is 307/660 (46.52%, model interval 42.66–50.40%). For unreturned requests we would need the intersection of earlier permission retained and no return. No such fraction can be calculated here. Neither a record with no reported withdrawal nor a stable preference establishes retention after a request.
- **comparisons.csv** gives A, R, X, A − R, the difference 100 × (X/R − X/A) in percentage points and the ratio (X/R)/(X/A). All observed numerators are positive, so this ratio equals A/R. The tenfold flag was set in advance. Only the one-sided screen passes it, by construction. No interval is attached to nested differences. We do not pool waves or studies, compare ratios across studies or impute missing choices.

The decision to proceed required three works with at least one calculable fraction beyond a design identity or coverage alone. Three support change among classified answers, one supports the separate blank-screen question and none establishes retention after nonreturn.

See `LICENSE` for terms on our work. Original sources retain their own terms.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/silence-as-consent
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

# Can you say “it depends”? — files and evidence

We screened documented questions in the [earlier list](https://secondsubstrate.org/files/uploading-survey-numbers/motives/motive_surveys.csv). The list covers related topics and repeated reports. A negative screen concerns the material available to us. It says nothing about unseen items. This is a comparison of formats within a fixed list. It gives no estimate of how common each format is in surveys generally.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/it-depends-surveys
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

* [frame.csv](frame.csv) records all 14 decisions with primary sources. [items.csv](items.csv) is reader A’s original assessment of the eligible items before comparison with reader B. Anchors and options for the website are from the printed form. “Complete” describes the evidence for the menu, “public_pairs” whether we could verify accessible, linked replies.
* [counts.csv](counts.csv) counts administrations under reader A’s assessment and two alternative scenarios. Run `python3 count.py` in this folder with [count.py](count.py) and items.csv. The script prints the new table to the terminal and leaves the downloaded `counts.csv` unchanged. To compare them, run `python3 count.py > counts-new.csv` and then `diff counts.csv counts-new.csv`. No output from `diff` means the two tables match. Each test gives the number that pass among n, the counts that fail and remain unknown, bounds in counts (low to high), and passes among resolved cases. No sampling intervals apply. Main uses the general question in preference to a restricted situation. Any means at least one item passes the entire test. An unknown survives unless another item passes.
* [routing.csv](routing.csv) checks the opportunity to explain each choice. Run [routing.py](routing.py) with Python 3.12, pyreadstat 1.3.8, pandas and a local path to the 82-case SPSS file in [Angela Thornton, Mind uploading – freedom or slavery?](https://doi.org/10.17639/nott.7132), University of Nottingham, CC BY 4.0. We counted nonblank explanations by choice. The script checks the file hash and reads only Q6a and Q6b. Keep the source private. It contains sensitive data. We reproduce no participant text.

## Why we stopped at the published figures

Both readers independently agreed on all 14 screening decisions. They found that neither of the two published breakdowns of willingness distinguished a conditional answer from uncertainty and refusal. This finding rests on the reported categories alone.

The readers agreed on the full set of item and format decisions for only one of the two surveys (50%, below the required level of more than 80%). For Afterlives (A8b), reader A marked the menu, strict menu and linked field as unknown for the full sample. Reader B assessed the printed form and marked all three as failing. The latter reading corresponds to the `printed_form` scenario in counts.csv. Both readers agreed on the `released` result for each survey. We leave the question of which form all 128 saw open.

For the 80 nonblank pilot explanations, each reader saw shuffled text without the corresponding choice. We required more than 80% agreement and a Cohen’s kappa above 0.60 on each of two tests. Kappa accounts for agreement expected by chance given how often each reader used each label.

| Test | Agreement | Kappa |
|---|---|---|
| Did the answer express a dependency (C+ or C?)? | 91.25% | 0.42 |
| Did it express conditional willingness (C+)? | 93.75% | −0.02 |

Both tests fell short on kappa. We stopped the combined analysis and kept the readers’ codes separate from the survey choices. The counts in routing.csv record only whether an explanation was present. We draw no conclusion about how many people meant “it depends” or would have agreed under particular conditions.

## What counts

Y accepts the offer as made, R declines it and U expresses uncertainty. C+ explicitly qualifies a yes. C? makes the choice contingent without committing to yes. A concern on its own need not be a condition. X covers a neutral, mixed or unclear answer, a rating without a decision or an opt-out. Researcher-supplied circumstances do not count as the respondent qualifying an answer.

Menu requires separate C, U and R choices on the same item. Strict requires C+ in place of either kind of C. Field requires a linkable, unrestricted answer or explanation for that decision across the choices. Either allows menu or field. Released checks whether published closed categories preserve the distinction. An incomplete menu or unverified routing leaves the corresponding test unknown. A chart can settle the released test by itself.

## Source decisions

1. **Pilot.** [Thesis](https://repository.nottingham.ac.uk/handle/123456789/56822), Appendix A p. 362, Q6 and the SPSS labels agree on the three choices. The appendix moves on after Q6. Q5b asks about favourability. The file specifically records Q6b alongside Q6a and shows nonblank replies for every choice. We use this direct evidence over the printed omission. We cannot tell whether a blank means the person skipped a displayed field. The 2024 article explicitly identifies the earlier 2020 pilot of 82 in §4.8. We count it once.
2. **Website.** [Thornton, Lang, Perez Vallejos and Papadopoulos (2024)](https://jeet.ieet.org/index.php/home/article/download/140/131/647), pp. 5, 7–8 and 17. Figure 17 gives Yes 38%, No 28%, Not sure 30% and No response 5% as printed. They add to 101%. We do not reconstruct people from these percentages or count nonresponse as a selectable label. Figure 5 gives Yes, No and Not sure for the robot question. Neither chart separates a conditional choice. The paper reports one sample of 128 recruited through Prolific in two stages for funding reasons (February 2023 and November 2023 to February 2024). We use this pooled report. Independence of waves is unverified. The split calculation allows two administrations instead, leaving both sets of stage-specific results unknown. The pooled charts still show exactly the same categories.
3. **Version check.** The form in Appendix G of Thornton’s thesis relates to an earlier group of 53 people in early 2023 (ten panel members and 43 new respondents, including three recruited through personal connections, §§3.11.5–7 and 4.5.14). Figure 4.36 reports the two groups separately. We use the thesis as instrument evidence for the website, with no assumption that the samples coincide. The [website data record](https://doi.org/10.17639/nott.7428) did not yield a usable main workbook in our source collection. We cannot verify the full interface or routing for all 128. The printed_form calculation shows what follows if Appendix G applies throughout. Q7 (p. 396, also Table 4.6) asks about accepting an upload when a robot body is the only choice. Q31 (p. 422) asks the more general question when dying. Each has just three choices. Neither has a linked explanation in the printed form. Q30 asks what would make life worthwhile before Q31. Q37 invites general comments.
4. **Boundary checks.** Q8 (p. 396) forces a preference between survival as an original only (C+, qualified willingness) and survival as either a copy or an original (Y). Both options express a wish to survive. Even treating this as another upload decision would add neither an undecided answer nor a rejection, nor a linked field on the printed form (see also Figure 7 in the paper). Q24 (p. 419) assumes an upload. Its avatar and physical body alternatives pick a form, alongside No preference, Not sure and Depends on form of physical body. Figure 6 reports 27% for dependence on form and 9% for uncertainty. These percentages belong to that choice alone.

## Note (2 January 2027)

The entry for counts.csv now says how to compare a new count with the published one. No code, data file, result or conclusion changed.

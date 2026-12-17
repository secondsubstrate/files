# Reading rule and formalization

The reading rule and the preregistration were committed to our working repository before any code (16 December 2026). This is a later, abridged version of both, written after the calculation; the readings, grids and thresholds they fixed in advance are unchanged. The outcome, and three corrections made after an independent review, are appended and marked as such.

## The model we rebuilt

R. R. Mahapatra, "Who keeps the promise: Relation R, branching agent copies and the conservation of obligation", *Mind Frontier* No. 61 (undated; https://rajeshrmahapatra.com/papers/mind-frontier/u1026-who-keeps-the-promise.html), section "A ledger for promises". His code (`tools/ledger50.py`) is named on the page without a link, and was not available to us; we worked from the text and from the formulas in the page's own interactive simulator.

His description, verbatim:

> "A branch remembers a commitment, and holds a piece of private information, with a probability equal to its R. Some forks include a reset branch: a fresh deployment that kept the name and the credentials but almost nothing else, with R of 0.05. Some branches are shut down before the due date. A branch that is not bound by a secret discloses it with probability 0.3. The continuer threshold, below which a branch does not count as carrying the commitment, is 0.3."
>
> "The simulation runs twenty thousand forks. In each, every branch has an R drawn evenly between 0.55 and 1.00. There is a 20 per cent chance that one branch is a reset and a 25 per cent chance that one branch is shut down before the due date. Each fork carries six payments, three secrets and three check-ins."

His five rules: copy everything; bind only the original; an R-weighted split without coordination; a shared ledger; a random control.

## Places where the description allows two readings

| | question | readings | taken |
|---|---|---|---|
| M1 | which branch can be the reset | (a) any of three; (b) only one of the two new branches | (b) |
| M2 | which branch is shut down | (a) any, independently of the reset; (b) never the reset branch | (a) |
| M3 | remembering a secret's promise and holding the secret | two independent events, each with probability R | — |
| M4 | who can disclose | (a) live branches only; (b) also a shut-down branch | (a) |
| M5 | "original only" and secrets | (a) the original is bound if it remembers; (b) always bound; others are free | (b) |
| M6 | the R-weighted split | act with probability R_i/ΣR, (a) only if the branch remembers / (b) regardless; ΣR over (a′) all three / (b′) live branches | (a, b′); (a, c′) — live branches at or above the threshold, found by the independent review after the calculation — also fits |
| M7 | the random control | payment to one of three branches or a stranger, 1/4 each, paid for sure if alive (a) / only if the branch remembers (b); "wrong agent" = assigned to a stranger or a branch below the threshold; secrets: (a) as copy everything, (b) one random agent bound, (c) none bound | payments (a); secrets: none of (a)–(c) — see below |

Not ambiguous in his text, but a choice of ours: a partition is drawn per payment. "Taken" is the only combination that reproduced his figures. The test fixed in advance: one shared choice of M1, M2 and M4 under which all four printed figures of every rule (paid twice, missed, paid by a non-continuer, secrets leaked) fall within one percentage point on a 20,000-fork run, his 1.998 check-ins per evening within 0.03, and his ledger's partition curve within 0.01 at each point. This is numerical agreement under the readings we chose, not proof that they are his.

**What did not reproduce.** No reading fixed in advance gave his random control's leak of 27.2%: (a) 11.9%, (b) 39.4%, (c) 49.1% (20,000 forks, M1 b, M2 a, M4 a). His text says how the control assigns payments, not secrets. After seeing this we tried a reading not fixed in advance — each branch is bound by a secret with probability 0.5, ignoring R — and it gives 27.4% (20,000 forks; 27.1% at 400,000). With it, one combination reproduces all five rules and the partition curve (M1 b, M2 a, M4 a); M2 b also fits his main table but misses the partition curve at 0.8 (0.762 against 0.774). By the rule we fixed in advance, his model is therefore **not** reproduced; with one reading chosen after seeing his figure, it is.

## Our rules in his model

Our rules ("If you were copied twice", section 4): a promise to act binds only a copy that reaffirms it after waking, and one that does not "owes at most money, by the next rule"; a promise to refrain binds every copy; a debt from before the split is "collected once, in total: the creditor may claim it from any copy". Nothing else in his model changes.

- **Reaffirmation.** A live copy that remembers a promise to act reaffirms it with probability *a* = 0.25, 0.5 or 1 (a grid, not an estimate). A copy that does not remember the promise cannot reaffirm it. A copy reaffirms at waking; if it is shut down later, it can no longer act.
- **R1, "the copy pays".** Every live copy that reaffirmed a payment makes it, without knowing what the others did. If nobody paid by the due date, the creditor collects it once from one live copy (chosen at random; his model has no assets, so we assume every copy inherited enough). Our debt rule caps what the creditor may keep at the debt, so a second payment must be returned or refused; it does not stop two copies from sending it. We count payments sent, as he does ("paid twice"), and do not simulate the return. A creditor who accepts the first payment and refuses the rest would keep its books once, as in R2, while the copies still send twice.
- **R2, "the creditor collects".** A payment owed from before the split is a debt; copies never pay it on their own, and the creditor collects it once, after the due date (so nothing is paid on time; a claim before the due date would change that). This needs a rule our text does not state: a copy pays an earlier debt only when the creditor claims it. Without that rule, an honest copy that remembers the debt pays it: R2′, which equals his "copy everything" (with the creditor's fallback claim added, it equals R1 at *a* = 1).
- **R1 + record.** R1, but reaffirmations go to a record all copies can see, and the first excludes the rest. There is no handover: if the copy that reaffirmed first is later shut down, nobody pays on time and the creditor collects. Under a network partition (probability *p* per payment) every reaffirming live copy pays, as in R1. (His ledger differs: it gives the duty to the strongest live continuer, hands it over on shutdown, and under partition every copy above the threshold claims it.)
- **Secrets.** S1: a copy knows it is bound only if it remembers the promise (as under copy everything). S2: every copy holding the secret knows it is bound (as under his ledger).
- **Check-ins** are promises to act: only copies that reaffirmed call.

Outputs, as in his table: paid twice or more; missed (after the creditor's claim, and separately "not paid on time" — before it); paid by, or collected from, a copy below his continuer threshold, or a stranger; secrets leaked.

## Thresholds fixed before the calculation

D = paid twice or more + missed after the claim, realistic case, 400,000 forks.

- D ≤ 1 percentage point at every *a* in both R1 and R2 → "in this model the rules coordinate a payment: the creditor collects once".
- D > 1 point in R1 at some *a* → "rule 1 needs a shared record of reaffirmations (the first excludes the rest)", with R1's figures by *a*; R2 named as the conditional answer.

**Outcome (appended after the calculation).** D in R1 is 7.3, 25.7 and 74.6 points at *a* = 0.25, 0.5 and 1; in R2 it is 0. The second outcome applies — but only under the reading of his random control chosen after seeing his figure; under the rule fixed in advance there is no comparison. Of the procedures we tried, R2 and R1 + record sent each payment once; we did not show that nothing else would.

**Corrections after the independent review (appended).** (1) Under M2 (b), with no reset, one branch could never be shut down; fixed, and a test added. M2 (b) still fails the partition test. (2) The random control's "wrong agent" was computed as "assigned there and paid"; it is now "assigned there", as fixed in advance (30.0% at 400,000 forks; "and paid": 29.6%). Both fit within one point. (3) R2′ is now reported as fixed in advance, equal to "copy everything", with the creditor's fallback as a separate row. None of the three changes the outcome.

## What this cannot tell you

How often real copies forget promises, are reset or are shut down (the author calls his model a toy); whether copies reaffirm with any probability on our grid; whether a copy's inheritance covers a debt. Only what each reading of our rule does with a duty that must be done once, in one published model.

You are the second, independent coder in a small content-analysis task. Work only inside the current directory (read-only). Do not use the network. Do not look for or read any file named codes_a.csv, reconciliation.csv, final_table.csv or verification.csv, or anything under the check's records in our working repository — your coding must be independent.

Read `PROTOCOL.md` (sections 1, 3, 4 and 5) first. Then read `coding/premises.csv`: 87 premises extracted verbatim from 20 texts on the question "does work on whole brain emulation speed up or raise the risk of dangerous AI, help AI safety, or not matter?". The texts are in `texts/<work_id>.txt` (some are long: for each premise read the passage around the quotation and as much of the text's argument as you need; you do not have to read long texts in full — search inside them).

Task A. For EVERY premise give:
- `type`: one of `established`, `argument`, `open`, `forecast` — definitions in PROTOCOL.md section 4 (use exactly those definitions).
- `checkable`: `yes` or `no` — definition in PROTOCOL.md section 4. A forecast is never checkable. If `yes` for only a part of the premise, name the part in a few words.

Task B. For each work, list up to three premises that the extraction MISSED and without which one of the work's arguments on the question is stated more weakly than in the original (most works will need none). Each must be a verbatim quotation (at most ~70 words) from `texts/<work_id>.txt`, with the side it serves (`risk`, `safety`, `moot`), a short argument label, the place in the text, and your `type` and `checkable` codes.

Output format — nothing else, no commentary before or after:

```
## A
premise_id|type|checkable|part
C01-1|...|...|...
(87 lines)
## B
work_id|side|argument|location|type|checkable|part|quote
(0 or more lines; the quote is last and may contain any characters except a newline)
```

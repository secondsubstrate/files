# Rule for task Q-111 (English edition)

The rule was committed to our repository on 13 December 2026, before any figure was extracted from the reports. Caveat: before writing it we had seen figures in the task description (Oregon 1998-2000, 2024-2025 and the cumulative share; 59% for 2019 from a secondary source) and in search-result excerpts (single rows of the Oregon reports for 2016, 2021, 2023, 2024 and 2025 and of the Washington report for 2024; parts of the 2026 trend paper). We had not compiled a table or read full texts. The rule fixes what is extracted and how; it does not depend on which way the slope turns out.

Correction in this English edition after the independent check: the committed rule's parenthesis "no one asked people who did not use the law" was inaccurate (Oregon's first report compared cases with controls); here it reads "these annual series contain no comparison group". Nothing else in the rule changed.

## Step 1. Prior work

Search again for work that applies these data to digital minds, emulations, uploads or copies (works citing Velleman 1992; OpenAlex and a web search). If such work exists, cite it in one sentence and build no table. (None found: `search_log.md`.)

## Step 2. Sources (closed list)

1. Oregon's annual reports on the Death with Dignity Act, 1998-2025.
2. Washington's annual reports on its Death with Dignity Act (in force from 2009), as many as were published by 13 December 2026.
3. The 2026 trend paper (Jones, Paton and Rutaquio, *Southern Medical Journal*) and the authors' blog summary, quoted only as the authors' conclusion.
4. Canada's annual reports on medical assistance in dying: a separate table, only if they contain a comparable item; never combined with the US figures and not used for the slopes.

Secondary retellings are not used for the table. If the primary report for a year cannot be read, the year stays empty with a note.

## Step 3. What is extracted (`table.csv`)

For each state and year: the report used (file and date), the number of people with known concerns (the denominator as the report gives it; if it is not given, the number of people who died under the law that year), the number and share for "Burden on family, friends/caregivers" and for "Financial implications of treatment", who reports the concerns (as the report says), the exact wording of the item and whether it changed.

- A year's value is taken from the **latest** report that gives that year in a separate column (late paperwork changes the numbers); if the year's own report gave a different value, it is kept in `first_report_*`.
- Shares are as published; where a report gives only a count, the share is computed and marked.
- Several concerns can be reported for one person; shares are not added up.

## Step 4. Arithmetic

`compute.py`: the sign and size of an ordinary least-squares slope of the yearly share on year, (a) over each state's whole series and (b) over its last six years. No new significance tests; significance is the conclusion of the 2026 paper's authors. Canada is not included.

Threshold (stop rule): if the item cannot be extracted on the same basis for at least 20 Oregon years, the essay gives only the cumulative share and the last year, with no statement about change over time. (Met: the item appears in the same form in all 28 Oregon years.)

## Step 5. Wording

- "a concern the attending clinician reported for people who died under the law"; not "the cause of death", not "pressure".
- No causal words ("the law caused"). The reading that the trend is consistent with an effect of the law on how people see themselves is the paper's authors' reading and is attributed to them.
- We take no position on the laws themselves.
- The text names the limits of the analogy: terminally ill people with a prognosis of six months or less, against a copy whose running someone pays for and which could pause; these annual series contain no comparison group, so the figures cannot settle Velleman's question of whether the mere availability of an exit puts pressure on people.
- If both a rise over the whole series and a fall over recent years are present, they are shown together.

## Step 6. Text

A paragraph of at most 150 words marked *Established* in Objection 1 of the essay "The right to leave", before the *Open* line, which stays; a line in the note at the head of the essay; a corrections-log entry; registry records; this bundle. The principles P1-P5 do not change.

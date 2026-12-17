You are the second, independent coder for a check of one revision of the English Wikipedia article "Mind uploading" against the sources it cites. Work only from files in this directory (read-only). Do not use the web. Do not look for another coder's codes; none are in this directory.

Read first, in full:
- `PROTOCOL.md` (the rules: §4 codes, and Deviations 1–7 at the end, which are part of the rules)
- `statements.csv` (60 statements: id, section, verbatim quote, attached reference markers `refs`, `refs_rule`, `focus` = which fact of the sentence this row is about)
- `plain/refs.csv` (what each marker r1..r101 is)
- `sources.csv` and `sources/<id>.txt` (saved texts of the cited sources: `sources/r7.txt` is the text of reference r7, and so on; `sources/L1.txt`..`L6.txt` are later primary sources collected so far; `sources/fetch_log.csv` shows what could not be fetched). A source with no file in `sources/` could not be read. `sources/r37.txt` is only a publisher preview, `sources/r49.txt` and `sources/r41.txt` only abstracts/records.
- `plain/article.txt` for context of each sentence if needed.
- `../../docs/registry/claims.json` (the project's registry of checked claims with primary sources; you may use its records as later primary sources for column B).

For each of the 60 statements decide, by PROTOCOL §4:
- A. `source_check`: `supported` | `differs` | `unsourced` | `uncheckable`; if `differs`, `differs_kind`: `contradicts` | `not_in_source` | `attribution` | `overstated`.
- B. `outdated`: `yes` | `no` | `na` (only where the sentence speaks about the present state, as §4.B defines; `yes` needs a later primary source: name it, as `L1`..`L6`, a registry id like `SS-0003`, or a full citation if you know one that is not in the files).
Actually open and read the relevant passage of the source for every row; do not code from memory of what a source probably says. Search the source text for the specific number, name or phrase. Quote the passage you relied on.

Output: ONLY a CSV (no prose before or after, no code fence), header exactly:
`id,source_check,differs_kind,outdated,later_source,evidence,notes`
- `evidence`: for `supported`/`differs`, a short verbatim quote (max 300 characters) from the source with its id in front, e.g. `r88: "..."`; for `unsourced`/`uncheckable`, what you looked at.
- `notes`: one sentence of reasoning where the code is not obvious; also record any internal inconsistency of the article you notice (two values for one quantity).
Use standard CSV quoting (double quotes around fields, doubled inner quotes). One row per statement, ids W01..W60 in order.

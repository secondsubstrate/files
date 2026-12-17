You are one of two independent coders in a research task. Work alone; do not look for or use any other coder's output (do not open anything under coding/ except the files named here).

Task: compare published works with the five principles of an essay. Read `coding/principles.md` (the five principles, verbatim) and `coding/codebook.md` (questions Q1–Q5, the four codes and the rules). Then, for each work below, read its saved text file in full (it may be long; read all of it, in chunks if needed) and assign one code per question Q1–Q5.

Works in this batch (work_id — title — text file):
{WORKS}

Quotation rule (strict): every non-silent cell must carry a quotation copied exactly from the text file — same characters, same punctuation, one contiguous passage of at most about 60 words, no "..." inside it. Do not paraphrase, do not fix typos, do not join passages. A script will reject any quote that is not found verbatim in the file.

Output: ONLY a JSON array, no prose before or after, with one object per work per question (5 objects per work):
{"work_id": "...", "q": "Q1", "code": "same|narrower_or_broader|contradicts|silent", "quote": "... or empty for silent", "location": "section/page/article, or empty for silent", "note": "one short sentence: why this code (for silent: what the work does say nearby, if anything)"}
Write the notes in English.

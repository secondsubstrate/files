# Q-034: US state laws on AI personhood read against a brain emulation

Seven texts (five enacted laws and two bills) that deny or restrict personhood for artificial intelligence, read word for
word against one hypothetical case: an emulation of a human brain, run as software. Page: https://secondsubstrate.org/articles/state-personhood-laws-and-emulation/

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/state-personhood-laws
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

## Run

Python 3.10 or later, standard library only.

```sh
python3 check_table.py                # validates data/texts.csv against the reading rules, prints the rows grouped by status and answer
python3 -m unittest test_check_table  # 11 tests
```

The checker prints five enacted texts, one pending bill and one that died. The page's "four states have laws in force"
is the enacted five minus California, whose law takes effect on 1 January 2027 (column `dates` of the table).

## Files

| Path | What |
|---|---|
| `texts.csv` (= `data/texts.csv`) | One row per text: exact words, the definition used, scope, dates, source links, the coded answer |
| `check_table.py`, `test_check_table.py` | The checker and its tests |
| `MANIFEST.sha256` | Every file of the bundle with its SHA-256 |

The page links to `texts.csv` at the top of the bundle; `check_table.py` reads the same file from `data/`.

The reading rules (the answers A, B1-B3, C, D and their order) are in the page's section "How we read them". The working
document `READING_RULES.md` that `check_table.py` mentions is not published. This table had one reader;
The independent check is described on the page.

## Note (12 December 2026)

In this folder, the names of the AI models that served as readers, coders, implementers or checkers were replaced with neutral labels (reader A and reader B, coder A and coder B, "the independent check"): in file names, column names, cells, scripts and logs. Old file addresses redirect to the new ones. The files of the independent checks (prompts, answers and our responses) are no longer published here; they are kept in our working repository. Numbers, codes and results are unchanged.

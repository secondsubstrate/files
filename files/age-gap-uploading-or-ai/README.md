# Are Younger People Keener on Mind Uploading, or on AI in General? — files

These files reproduce the main statistical results of [the article](https://secondsubstrate.org/articles/age-gap-uploading-or-ai/). They use one released survey: the 2023 Supplement to the Artificial Intelligence, Morality, and Sentience (AIMS) survey, published by Janet Pauketat and Jacy Reese Anthis as part of the AIMS data on Mendeley Data ([V2](https://doi.org/10.17632/x5689yhv2n.2), CC BY 4.0). It covers 1,099 U.S. adults, May–July 2023, with census-based weights.

We chose the comparison score before opening the responses (commit `af2a67961852c0e77b6fed2216c331b4374cdf59`). We specified the exact verdict rule, the calculation, the random seed and the tolerance for an independent second implementation before running the analysis (commit `890ca3c15a51077dae2c28c3e41d97941f4c7856`).

## What is here

- [aims.csv](aims.csv) — the columns we used, in the order of rows in the source file `Data/AIMS_Supplement_2023.xlsx` (SHA-256 of the downloaded ZIP: `5138cdfd5052f96ba66f0d0acb175c5e152b4b8831e679f9144e90adabd9ed44`): `attention` (attention check, as released), `age` (years), `weight` (the authors’ census weight), `upload2` and the four trust items. Our changes: selecting columns and converting to UTF-8 CSV. No other variables, free-text answers or identifiers.
- [analyze.py](analyze.py) — the calculation. Run `python3 analyze.py` in this folder with Python 3.11 or later and NumPy (tested with Python 3.11 and NumPy 2.4.6, and with Python 3.14 and NumPy 2.5.1). It prints [results.json](results.json).
- [test_analyze.py](test_analyze.py) — a test with a known difference and the boundaries of the verdict rule: `python3 -m unittest test_analyze`.

## The questions

- `upload2`: “I support humans using advanced technology in the future to upload their minds into computers.” 1 = oppose mind uploads, 4 = neither oppose nor support, 7 = support mind uploads.
- Trust in AI: the mean of `chatbottrust` (“I trust chatbots.”), `LLMtrust` (“I trust large language models.”), `robottrust` (“I trust robots.”) and `gameAItrust` (“I trust game-playing AI.”). 1 = strongly disagree, 4 = no opinion, 7 = strongly agree. This is the authors’ AI Trust index.

## The calculation

The script keeps every row with all fields present (all 1,099), checks the ranges and checks that the weighted item means match the published ones to two decimals. For each score it computes the weighted correlation with age, which equals the slope of a weighted regression on standardized values. The main quantity is the difference: correlation for `upload2` minus correlation for trust. A negative difference would mean that support for uploading falls more steeply with age.

The 95% interval comes from 20,000 resamples of people with replacement (NumPy `default_rng(181)`, 200 blocks of 100), keeping each person’s age, answers and weight together, with the weights not recalibrated. It reflects which people happened to be sampled. It does not model how people came to be in the survey panel or uncertainty in the weights.

The verdict rule, applied to unrounded values:

- **shared gap**: |difference| < 0.05 and the whole interval strictly inside −0.10 to +0.10;
- **uploading has its own gap**: |difference| ≥ 0.10 and the interval excludes zero;
- **can’t tell**: anything else.

## Results

| Field in results.json | Value (rounded) |
| --- | --- |
| `upload` (correlation of age with `upload2`) | −0.2541 |
| `trust` (correlation of age with trust in AI) | −0.2790 |
| `delta` (difference) | +0.0249 |
| `ci` (95% interval of the difference) | −0.0302 to +0.0800 |
| `verdict` | shared gap |

`groups` gives, for ages 18–34, 35–54 and 55+, the number of people and the weighted means of `upload2` and trust in AI. `item_means` gives the weighted means of the five items.

An independent implementation, written from the plan without our code or results, reproduced the number of people, the correlations, their difference, the interval limits, the group averages and the verdict, with numerical differences below 5 × 10⁻¹⁵. That comparison is not part of these files.

## Limits

A single survey taken at one time cannot separate age from generation. Supporting a technology is not the same as wanting it for yourself. Trust in four kinds of AI is not a measure of attitudes to all technology. Two gaps of similar size do not show a common cause. A single item and a four-item mean can differ in reliability, which affects the size of correlations.

See [LICENSE](LICENSE) for terms on our work. The survey data remain under CC BY 4.0; cite them as the survey authors ask: Pauketat, Janet; Anthis, Jacy (2023), “Artificial Intelligence, Morality, and Sentience (AIMS) Survey”, Mendeley Data, V2, doi:10.17632/x5689yhv2n.2.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder, keeping the subfolders, and check them:

```sh
BASE=https://secondsubstrate.org/files/age-gap-uploading-or-ai
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

# Which Events Are Followed by a Rush to Read About Mind Uploading: Science News or Fiction? — files

The event lists, daily page views, code and results behind [the article](https://secondsubstrate.org/articles/rush-to-read-mind-uploading/). The page is “Mind uploading” in English Wikipedia. We compared the page’s average daily share of English Wikipedia views over the seven days starting on each event date with its average over the previous 28 days.

**Result under the rule: not distinguished.** That share reached at least 1.5 times its earlier level after 0 of 11 science events and 1 of 11 fiction releases.

## Files

| File | What it is |
|---|---|
| [events.csv](events.csv) | The two lists of twelve events, with dates, scope and the source of each date |
| [articles.csv](articles.csv) | The three pages followed: “Mind uploading” with its 25 redirects (as of 19 December 2026), “Digital immortality”, “Connectome” |
| [series.csv.gz](series.csv.gz) | Daily views of every title and of all English Wikipedia, 1 July 2015 to 18 December 2026 (4,189 days) |
| [fetch.py](fetch.py) | Downloads the same series from Wikimedia |
| [analyze.py](analyze.py) | The count under the rule; writes `results.json` and `events_results.csv` |
| [explore.py](explore.py) | Everything done after the count; writes `explore.json` |
| [figure.py](figure.py) | Draws [rush-by-event.svg](rush-by-event.svg) from the two results files |
| [test_analyze.py](test_analyze.py) | Tests on synthetic series with known spikes |
| [results.json](results.json), [events_results.csv](events_results.csv) | The count, the sensitivity checks, and every ratio for every event |
| [explore.json](explore.json) | All dates that reach 1.5, the candidates added afterwards, and the comparison repeated with them |

## Run

Python 3.10 or later, standard library only. Only `fetch.py` needs the network, and you don’t need to run it. Before running `fetch.py`, set `WIKIMEDIA_CONTACT` to your own contact email or website: [Wikimedia asks for one](https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy) in every script’s requests.

```sh
python3 test_analyze.py
python3 analyze.py && python3 explore.py && python3 figure.py
shasum -a 256 -c MANIFEST.sha256      # the rewritten files should still match
```

## What we had seen

Before choosing the events we had seen the page’s monthly totals, and knew its five busiest months: October 2015, January and March 2018, May and December 2020. We had not opened any daily series. Events whose seven-day window touches one of those months are marked `known_in_advance` (S02, F03, F06, F07).

## The rule in summary

This is a summary in English of the rule we worked from. It was written on 19 December 2026 before the daily series were downloaded. The order of commits in our repository is the rule and the event lists (`96ff3b64`), the code and its tests (`4c99ce04`), the first count (`3aa15d1c`). An independent check confirmed that order. A commit history cannot by itself prove when a first download took place.

- **Series.** Daily views of “Mind uploading” and its 25 redirects, all devices, agent type `user` (Wikimedia’s category for traffic it does not identify as automated), divided by all such views of English Wikipedia. A day is a UTC day.
- **Science list, up to twelve.** A new result or announcement about a map of a whole brain or of the largest volume mapped at the time, a model of a whole brain, preservation of a whole brain for later revival or emulation, or a direct claim of an upload. Of events in the same month, the one closer to uploading. We used dated primary sources cited in our milestones, forecast reviews and Wikipedia audit, or went directly to primary sources for years our records didn’t cover.
- **Fiction list, up to twelve.** A film, a season of a series or a game in which moving or copying a human mind into a machine (or storing it digitally and moving it to another body) is a central premise of the work or of an episode in that season, with a single date of worldwide release on a major platform, in cinemas or for the main game platforms, 29 July 2015 or later.
- **Measure.** R = mean share over days d to d+6, divided by mean share over days d−28 to d−1. A rush is R ≥ 1.5. Also reported at 1.25 and 2.
- **Events too close to separate.** Two events from different lists less than 7 days apart are left out of the main comparison: S08 and F11, 9 and 10 April 2025.
- **Reading.** If the shares of events followed by a rush differ by less than 30 percentage points, the result is “not distinguished”. A gap of at least 30 percentage points is named only if its direction holds at 1.25 and 2, without the events marked `known_in_advance`, and without those marked `break`.
- **Random dates.** 1,000 dates (`random.Random(182)`) from the days for which R exists, none closer than 35 days to a listed event or to a candidate we had considered and left out. This also keeps them away from both stretches in which R reaches 1.5, so no eligible date could have reached it. The zero in the table below is not independent evidence.
- **“Digital immortality” and “Connectome”.** Reported as description. No rule for reading them was set.

## Counting changes

Wikimedia’s way of telling human from automated traffic has changed several times, and there have been outages. Events whose 35-day window touches one of these dates are marked `break`: S04, S06, S08, S12, F01, F06, F11. The dates are in `analyze.py`, from [Wikimedia’s annotations](https://meta.wikimedia.org/wiki/Config:Dashiki:Annotations/Wikistats/totalPageViews), its [API changelog](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/changelog.html) and its [note of 19 November 2026](https://diff.wikimedia.org/2026/11/19/the-new-era-of-wikimedia-traffic-thinking-beyond-pageviews/). Dividing by all of English Wikipedia removes only the part of a change that touched the page and the whole site equally. These changes also mean that totals from different years in `series.csv.gz` are not directly comparable. We draw no conclusion about long-term trends.

## Results

| Threshold | Science | Fiction | Random dates |
|---|---|---|---|
| **R ≥ 1.5 (main)** | **0 of 11** | **1 of 11** (F06) | 0 of 1,000 |
| R ≥ 1.25 | 2 of 11 (S02, S09) | 2 of 11 (F06, F07) | 17 of 1,000 |
| R ≥ 2 | 0 of 11 | 0 of 11 | 0 of 1,000 |
| Median R | 1.02 | 1.15 | 0.98 |

At 1.5, without the events marked `known_in_advance`: 0 of 10 and 0 of 8. Without those marked `break`: 0 of 8 and 0 of 9. In raw views, not divided by all of Wikipedia: 0 and 0 of 11. For the page without its redirects: 0 and 1 of 11. The reading is the same every time.

## Corrections and weaknesses

1. **A date we checked after the count.** We had dropped the first season of *Pantheon* on Netflix because our notes gave “November 2024” with no day, and we did not look the day up. After the count, while looking at every date with R ≥ 1.5, we found a US date: [22 November 2024](https://www.whats-on-netflix.com/news/critically-acclaimed-amc-series-pantheon-joining-netflix-us/). We confirmed the US date but could not establish a single worldwide release date. [Netflix’s report](https://about.netflix.com/en/news/what-we-watched-the-second-half-of-2024) for July to December 2024 lists the season as not available globally and gives no release date. So we cannot say whether it met the rule. We have not established worldwide availability for the AMC+ premiere on our list (F09) either; it stays in the list we fixed. The Netflix release is not in the main count. R is 1.83 for the week from 22 November. The highest R in the whole series is 1.86, for the week from 23 November.
2. **No rule for choosing.** The rule capped each list at twelve and did not say how to choose when more events qualified. An independent check found nine further candidates, including three science events and the second season of *Pantheon* on Netflix (21 February 2025, R 1.18). All ten are in `explore.json`. With them the count is 0 of 14 against 2 of 18, a gap of 11 percentage points. This was done after seeing the data and breaks our own cap.
3. **The date of S11.** The announcement page’s metadata gives 24 August 2026, which we used. The page as displayed, and the journal, give 3 September. R for “Mind uploading” is 1.06 for the first date and 1.10 for the second. For “Connectome” it is 0.98 and 1.99.
4. **Code.** After the independent check we corrected the spacing of random dates (from “more than 35 days” to “at least 35”), used exact days for *Pantheon* on Netflix when drawing them, made the 30-point comparison exact, and stopped treating a zero gap as a direction. The main result did not change.
5. **What we left out of these files.** The original scripts also computed the page’s yearly share of traffic. Because of the counting changes that part gave no determinate answer. We removed it, and a comparison with random dates that had no meaning once none of them reached 1.5. The remaining code gives the same numbers as the original.

## What the numbers do not show

A view is a request for a page. It is not a person, a reason for reading, support, search interest or awareness. A rise after an event is not evidence that the event caused it. Only English Wikipedia is covered.

## Data and terms

Page views come from the [Wikimedia Analytics API](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/), which provides its data [under CC0 1.0](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html). `series.csv.gz` stays under CC0. No key or account is needed, and the data hold no information about individual readers. See [LICENSE](LICENSE) for our own code and tables.

## Get the files

The site has no folder listings. [`MANIFEST.sha256`](MANIFEST.sha256) lists every other file of this bundle with its SHA-256. To download all of them into an empty folder and check them:

```sh
BASE=https://secondsubstrate.org/files/rush-to-read-mind-uploading
curl -fsSO $BASE/MANIFEST.sha256
cut -c67- MANIFEST.sha256 | while IFS= read -r f; do curl -fsS --create-dirs -o "$f" "$BASE/$f"; done
shasum -a 256 -c MANIFEST.sha256      # on Linux: sha256sum -c MANIFEST.sha256
```

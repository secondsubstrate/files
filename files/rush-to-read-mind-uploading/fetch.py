#!/usr/bin/env python3
"""Daily page views from the Wikimedia Analytics API: python3 fetch.py -> series.csv.gz

For every title in articles.csv and for all of English Wikipedia. No key is needed: 29 requests.
Set WIKIMEDIA_CONTACT to your own contact email or website first.
The per-article API omits days with zero views and answers 404 when a title has no views in the whole range;
both are written as 0 and reported on stderr. The total must have every day, or the script stops.
Wikimedia can recompute recent days, so a later download may differ from the series.csv.gz published here.
"""
import csv
import datetime as dt
import gzip
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://wikimedia.org/api/rest_v1/metrics/pageviews"
START, END = "20150701", "20261218"


def user_agent():
    """Wikimedia asks scripts to name a contact for whoever runs them; there is no default."""
    contact = os.environ.get("WIKIMEDIA_CONTACT", "").strip()
    if not contact:
        sys.exit("set WIKIMEDIA_CONTACT to your own contact email or website first (README.md, Run)")
    return f"pageview-events-script/1.0 ({contact})"


def article_url(title):
    t = urllib.parse.quote(title.replace(" ", "_"), safe="")
    return f"{API}/per-article/en.wikipedia/all-access/user/{t}/daily/{START}/{END}"


TOTAL_URL = f"{API}/aggregate/en.wikipedia/all-access/user/daily/{START}00/{END}00"


def get(url):
    """Return the body of url (a 404 body too)."""
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": user_agent()})
            body = urllib.request.urlopen(req, timeout=60).read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                body = e.read()
                break
            if e.code == 429:
                time.sleep(5 * (attempt + 1))
                continue
            raise
    else:
        raise RuntimeError(f"failed: {url}")
    time.sleep(0.3)
    return body


def items(body, title=None):
    d = json.loads(body)
    if "items" not in d:
        print(f"{title}: no data in the API answer ({d.get('title') or d.get('type') or 'unknown'}); written as 0",
              file=sys.stderr)
    return {it["timestamp"][:8]: it["views"] for it in d.get("items", [])}


def main():
    titles = [r["title"] for r in csv.DictReader(open(os.path.join(HERE, "articles.csv")))]
    total = items(get(TOTAL_URL), "total")
    n_days = (dt.date(int(END[:4]), int(END[4:6]), int(END[6:])) -
              dt.date(int(START[:4]), int(START[4:6]), int(START[6:]))).days + 1
    if len(total) != n_days:
        sys.exit(f"total has {len(total)} days, expected {n_days}")
    series = {}
    for t in titles:
        series[t] = items(get(article_url(t)), t)
        print(f"{t}: {len(series[t])} days, {sum(series[t].values())} views", file=sys.stderr)
    days = sorted(total)
    out = os.path.join(HERE, "series.csv.gz")
    with io.TextIOWrapper(gzip.GzipFile(out, "wb", mtime=0), newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "total"] + titles)
        for d in days:
            w.writerow([f"{d[:4]}-{d[4:6]}-{d[6:]}", total[d]] + [series[t].get(d, 0) for t in titles])
    print(f"{len(days)} days -> {out}", file=sys.stderr)


if __name__ == "__main__":
    main()

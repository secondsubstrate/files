"""Download the wikitext of the pinned revision of "Mind uploading" (English Wikipedia) and check its SHA-1.

Usage: python3 fetch.py   ->  raw/Mind_uploading-1389689900.wikitext
Text: Wikipedia contributors, CC BY-SA 4.0, https://en.wikipedia.org/w/index.php?title=Mind_uploading&oldid=1389689900
"""
import hashlib, json, os, urllib.request

REVID = 1389689900
SHA1 = "53dd7babc8806afd01b4d99048a74282d168f769"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "raw", f"Mind_uploading-{REVID}.wikitext")
API = ("https://en.wikipedia.org/w/api.php?action=query&prop=revisions&revids=%d"
       "&rvprop=ids|timestamp|sha1|content&rvslots=main&format=json&formatversion=2" % REVID)


def main():
    req = urllib.request.Request(API, headers={"User-Agent": "research-script/1.0"})
    data = json.load(urllib.request.urlopen(req, timeout=60))
    rev = data["query"]["pages"][0]["revisions"][0]
    text = rev["slots"]["main"]["content"]
    got = hashlib.sha1(text.encode("utf-8")).hexdigest()
    if got != SHA1 or rev["revid"] != REVID:
        raise SystemExit(f"revision or SHA-1 mismatch: {rev['revid']} {got}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(OUT, len(text.encode("utf-8")), "bytes", rev["timestamp"])


if __name__ == "__main__":
    main()

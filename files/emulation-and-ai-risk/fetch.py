"""Save a text for a work or a source: python3 fetch.py <kind> <id> <url>   (kind: texts | sources)

LessWrong / Alignment Forum / EA Forum posts are taken from the site's GraphQL API (post body only,
no comments); PDFs go through pdftotext; other pages are stripped of markup. Every save is logged in
search/fetch_log.csv. Pages that block curl are saved by hand from a Keenable fetch (method "keenable").
"""
import csv, html, json, os, re, subprocess, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
UA = "Mozilla/5.0 (Macintosh) research-fetch"
FORUMS = {"lesswrong.com": "https://www.lesswrong.com/graphql",
          "alignmentforum.org": "https://www.alignmentforum.org/graphql",
          "forum.effectivealtruism.org": "https://forum.effectivealtruism.org/graphql"}


def html_to_text(h):
    h = re.sub(r"(?is)<(script|style|noscript|svg|nav|footer)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)<(br|/p|/li|/h\d|/blockquote|/div|/tr)[^>]*>", "\n", h)
    h = re.sub(r"(?i)<li[^>]*>", "\n- ", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def forum_post(url):
    host = next((h for h in FORUMS if h in url), None)
    m = re.search(r"/posts/([A-Za-z0-9]{17})", url)
    if not host or not m:
        return None
    q = {"query": "query($id:String){post(input:{selector:{_id:$id}}){result{title postedAt user{displayName} "
                  "coauthors{displayName} contents{html}}}}", "variables": {"id": m.group(1)}}
    r = subprocess.run(["curl", "-sS", "--max-time", "60", "-A", UA, "-H", "Content-Type: application/json",
                        "-d", json.dumps(q), FORUMS[host]], capture_output=True, text=True)
    try:
        p = json.loads(r.stdout)["data"]["post"]["result"]
        authors = ", ".join([p["user"]["displayName"]] + [c["displayName"] for c in p.get("coauthors") or []])
        return f"{url}\n{p['title']}\n{authors}\n{p['postedAt']}\n\n" + html_to_text(p["contents"]["html"])
    except Exception:
        return None


def fetch(kind, cid, url):
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(os.path.join(HERE, kind), exist_ok=True)
    dest = os.path.join(HERE, kind, cid + ".txt")
    method, code = "forum-graphql", "200"
    txt = forum_post(url)
    if txt is None:
        method, out = "curl", os.path.join(RAW, cid)
        r = subprocess.run(["curl", "-sSL", "--max-time", "90", "-A", UA, "-o", out, "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        if code != "200" or not os.path.exists(out) or not os.path.getsize(out):
            txt = ""
        elif open(out, "rb").read(5) == b"%PDF-":
            method = "curl+pdftotext"
            tmp = out + ".txt"
            subprocess.run(["pdftotext", out, tmp])
            txt = url + "\n\n" + open(tmp, encoding="utf-8", errors="replace").read()
        else:
            txt = url + "\n\n" + html_to_text(open(out, encoding="utf-8", errors="replace").read())
    n = len(txt.split())
    if n:
        open(dest, "w").write(txt)
    with open(os.path.join(HERE, "search", "fetch_log.csv"), "a", newline="") as f:
        csv.writer(f, lineterminator="\n").writerow([kind, cid, url, date.today().isoformat(), method, code, n])
    print(kind, cid, method, code, n)


if __name__ == "__main__":
    fetch(*sys.argv[1:4])

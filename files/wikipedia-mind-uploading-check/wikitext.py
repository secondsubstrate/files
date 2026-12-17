"""Turn the saved wikitext of the pinned revision into plain text per section, with reference markers.

Usage: python3 wikitext.py  ->  plain/article.txt (sections, markers [r1], [r2] ...), plain/sections.json, plain/refs.csv
Deterministic: the same wikitext always gives the same files (tested in test_q061.py).

Rules: every <ref> becomes a marker " [rN]" (a named reference keeps one number wherever it is reused);
{{citation needed}} becomes "[citation needed]"; {{Update section}} becomes "[Update section: ...]";
{{blockquote|x}} keeps x; other templates outside references are dropped; [[a|b]] becomes b; a table row
becomes its cells joined by " | "; <sup>x</sup> becomes ^x; a file caption becomes "[Figure] caption".
"""
import csv, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
REVID = 1389689900
SRC = os.path.join(HERE, "raw", f"Mind_uploading-{REVID}.wikitext")
OUT = os.path.join(HERE, "plain")

REF_RE = re.compile(r"<ref\b([^>]*?)(/>|>(.*?)</ref>)", re.S | re.I)
NAME_RE = re.compile(r"name\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s/>]+)", re.I)
URL_RE = re.compile(r"https?://[^\s|\]}<]+")


def extract_refs(text):
    """Replace refs with markers; return (text, refs) where refs is a list of dicts in order of first use."""
    order, by_name, bodies = [], {}, {}

    def repl(m):
        attrs, body = m.group(1), m.group(3)
        nm = NAME_RE.search(attrs)
        name = nm.group(1).strip("\"'") if nm else None
        if name is not None:
            if name not in by_name:
                by_name[name] = len(order) + 1
                order.append(name)
            n = by_name[name]
        else:
            order.append(None)
            n = len(order)
        if body is not None and body.strip():
            bodies.setdefault(n, body.strip())
        return f" [r{n}]"

    out = REF_RE.sub(repl, text)
    refs = []
    for i, name in enumerate(order, 1):
        body = bodies.get(i, "")
        refs.append({"marker": f"r{i}", "name": name or "", "text": re.sub(r"\s+", " ", body),
                     "urls": " ".join(dict.fromkeys(u.rstrip(".,;") for u in URL_RE.findall(body))),
                     "doi": field(body, "doi"), "pmid": field(body, "pmid"), "pmc": field(body, "pmc"),
                     "arxiv": field(body, "arxiv"), "title": field(body, "title")})
    return out, refs


def field(body, key):
    m = re.search(r"\|\s*%s\s*=\s*([^|}]*)" % re.escape(key), body, re.I)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def split_top(s, sep="|"):
    """Split on sep outside [[ ]] and {{ }}."""
    parts, depth, cur, i = [], 0, [], 0
    while i < len(s):
        two = s[i:i + 2]
        if two in ("{{", "[["):
            depth += 1; cur.append(two); i += 2
        elif two in ("}}", "]]"):
            depth -= 1; cur.append(two); i += 2
        elif s[i] == sep and depth == 0:
            parts.append("".join(cur)); cur = []; i += 1
        else:
            cur.append(s[i]); i += 1
    parts.append("".join(cur))
    return parts


def strip_templates(s):
    """Resolve {{...}} from the inside out by the rules in the module docstring."""
    pat = re.compile(r"\{\{([^{}]*)\}\}", re.S)

    def repl(m):
        parts = split_top(m.group(1))
        name = parts[0].strip().lower()
        if name in ("citation needed", "cn"):
            return " [citation needed]"
        if name in ("update section", "update"):
            args = "; ".join(p.strip() for p in parts[1:] if p.strip())
            return f"[Update section: {args}]"
        if name == "blockquote":
            return next((p.split("=", 1)[-1] if re.match(r"\s*(text|1)\s*=", p) else p for p in parts[1:]), "")
        return ""

    prev = None
    while prev != s:
        prev, s = s, pat.sub(repl, s)
    return s


def strip_links(s):
    def file_repl(m):
        parts = split_top(m.group(1))
        return "[Figure] " + parts[-1].strip() if len(parts) > 1 else ""

    prev = None
    while prev != s:  # innermost links first, so captions with links survive
        prev = s
        s = re.sub(r"\[\[(?!(?:File|Image|Category):)([^\[\]|]*)\|([^\[\]]*)\]\]", r"\2", s)
        s = re.sub(r"\[\[(?!(?:File|Image|Category):)([^\[\]|]*)\]\]", r"\1", s)
    s = re.sub(r"\[\[(?:File|Image):((?:[^\[\]]|\[r\d+\])*)\]\]", file_repl, s)
    s = re.sub(r"\[\[Category:[^\]]*\]\]", "", s)
    s = re.sub(r"\[(https?://\S+)\s+([^\]]+)\]", r"\2", s)
    return s


def table_lines(s):
    out = []
    for line in s.split("\n"):
        st = line.strip()
        if st.startswith("{|") or st == "|}" or st == "|-":
            continue
        if st.startswith("|+"):
            out.append("[Table caption] " + split_top(st[2:])[-1].strip()); continue
        if st.startswith("!") or (st.startswith("|") and "||" in st):
            cells = [c.strip() for c in re.split(r"\|\||!!", st[1:])]
            out.append(" | ".join(cells)); continue
        out.append(line)
    return "\n".join(out)


def clean(s):
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = strip_templates(s)
    s = table_lines(s)
    s = strip_links(s)
    s = re.sub(r"<sup>(.*?)</sup>", r"^\1", s, flags=re.S)
    s = re.sub(r"<br\s*/?>", " ", s)
    s = re.sub(r"</?[a-zA-Z][^>]*>", "", s)
    s = re.sub(r"'{2,}", "", s)
    s = html.unescape(s).replace(" ", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" +([,.;:])", r"\1", s)  # space left by a removed template before punctuation
    s = re.sub(r" *\n *", "\n", s)
    return re.sub(r"\n{2,}", "\n\n", s).strip()


def sections(wikitext):
    """Return (list of {"section": path, "text": plain}, refs)."""
    text, refs = extract_refs(wikitext)
    out, path, buf = [], ["Lead"], []

    def flush():
        body = clean("\n".join(buf))
        if body:
            out.append({"section": " > ".join(path), "text": body})

    for line in text.split("\n"):
        m = re.match(r"^(={2,})\s*(.*?)\s*\1\s*$", line)
        if m:
            flush(); buf = []
            level, title = len(m.group(1)) - 1, clean(m.group(2))
            base = [] if path == ["Lead"] else path[:level - 1]
            path = base + [title]
        else:
            buf.append(line)
    flush()
    return out, refs


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    secs, refs = sections(open(SRC, encoding="utf-8").read())
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "sections.json"), "w", encoding="utf-8") as f:
        json.dump({"revid": REVID, "sections": secs}, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "article.txt"), "w", encoding="utf-8") as f:
        f.write(f'"Mind uploading", English Wikipedia, revision {REVID} (CC BY-SA 4.0). Plain text made by wikitext.py.\n')
        for s in secs:
            f.write(f"\n##### {s['section']}\n\n{s['text']}\n")
    with open(os.path.join(OUT, "refs.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(refs[0]))
        w.writeheader(); w.writerows(refs)
    print(len(secs), "sections,", len(refs), "references")


if __name__ == "__main__":
    main()

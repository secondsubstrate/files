#!/usr/bin/env python3
"""Draws rush-by-event.svg from events_results.csv and explore.json: python3 figure.py"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LABEL = {
    "S01": "Rabbit brain prize, Feb 2016", "S02": "Pig brain prize, Mar 2018", "S03": "Fly hemibrain map, Jan 2020",
    "S04": "Mouse cortex data, Jul 2021", "S05": "Larval fly brain map, Mar 2023", "S06": "Human cortex map, May 2024",
    "S07": "Adult fly brain map, Oct 2024", "S08": "Mouse cortex papers, Apr 2025*", "S09": "“Uploaded” fly claim, Mar 2026",
    "S10": "Female fly brain + cord, Jun 2026", "S11": "Male fly brain + cord, Aug 2026", "S12": "Nectome opening plan, Nov 2026",
    "F01": "SOMA, Sep 2015", "F02": "Black Mirror 3, Oct 2016", "F03": "Black Mirror 4, Dec 2017",
    "F04": "Altered Carbon 1, Feb 2018", "F05": "Altered Carbon 2, Feb 2020", "F06": "Upload 1, May 2020",
    "F07": "Cyberpunk 2077, Dec 2020", "F08": "Upload 2, Mar 2022", "F09": "Pantheon 1 on AMC+, Sep 2022",
    "F10": "Upload 3, Oct 2023", "F11": "Black Mirror 7, Apr 2025*", "F12": "Upload 4, Aug 2025",
    "X01": "Pantheon 1 on Netflix US, Nov 2024"}
VALUE = {"S02", "S09", "F06", "F07", "F09", "X01"}      # rows that carry their number
BLUE, ORANGE, INK, MUTED = "#2a78d6", "#eb6834", "#1f2937", "#5b6470"
HALO = 'stroke="#ffffff" stroke-width="4" paint-order="stroke" stroke-linejoin="round"'      # keeps text clear of the lines
W, X0, X1, LO, HI, ROW = 400, 214, 364, 0.88, 1.86, 20


def x(r):
    return X0 + (r - LO) / (HI - LO) * (X1 - X0)


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "events_results.csv"))))
    extra = json.load(open(os.path.join(HERE, "explore.json")))["extra_events"]
    late = [{"id": e["id"], "R": e["a1"], "cross_pair": "False"} for e in extra if e["id"] == "X01"]

    def group(name):
        return sorted((r for r in rows if r["list"] == name), key=lambda r: -float(r["R"]))

    blocks = [("After science news", BLUE, group("science")), ("After fiction releases", ORANGE, group("fiction")),
              ("A date we checked after the count", ORANGE, late)]
    body, y = [], 62
    top = y - 8
    for title, color, items in blocks:
        body.append(f'<text x="8" y="{y + 9}" font-weight="600" {HALO}>{title}</text>')
        y += 24
        for r in items:
            v, cx = float(r["R"]), x(float(r["R"]))
            out = r["cross_pair"] == "True"
            fill = f'fill="#ffffff" stroke="{color}" stroke-width="2"' if out else f'fill="{color}"'
            body.append(f'<text x="8" y="{y + 4}">{LABEL[r["id"]]}</text>'
                        f'<line x1="{x(1):.1f}" x2="{cx:.1f}" y1="{y}" y2="{y}" stroke="{color}" stroke-width="2" stroke-opacity=".45"/>'
                        f'<circle cx="{cx:.1f}" cy="{y}" r="5" {fill}><title>{LABEL[r["id"]]}: {v:.2f} times</title></circle>')
            if r["id"] in VALUE:
                body.append(f'<text x="{cx + 9:.1f}" y="{y + 4}" font-weight="600" {HALO}>{v:.2f}</text>')
            y += ROW
        y += 14
    bottom = y - 14
    h = bottom + 34
    grid = []
    for t in (1.0, 1.5):
        dash = ' stroke-dasharray="5 4"' if t == 1.5 else ""
        grid.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{top}" y2="{bottom}" stroke="{INK}" '
                    f'stroke-opacity=".55"{dash}/>'
                    f'<text x="{x(t):.1f}" y="{bottom + 17}" text-anchor="middle" fill="{MUTED}">×{t:g}</text>')
    head = (f'<text x="{x(1):.1f}" y="44" text-anchor="middle" fill="{MUTED}">usual</text>'
            f'<text x="{x(1.5):.1f}" y="44" text-anchor="middle" fill="{MUTED}">a rush</text>'
            f'<text x="8" y="20" font-size="14" font-weight="600">Share of views relative to the usual level</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
           f'aria-label="Mind uploading’s share of English Wikipedia views by event" font-family="system-ui, sans-serif" '
           f'font-size="13" fill="{INK}"><rect width="{W}" height="{h}" fill="#ffffff"/>'
           + head + "".join(grid) + "".join(body) + "</svg>\n")
    open(os.path.join(HERE, "rush-by-event.svg"), "w").write(svg)
    print(W, h)


if __name__ == "__main__":
    main()

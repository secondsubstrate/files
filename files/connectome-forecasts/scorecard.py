"""Q-058: score dated forecasts of connectome mapping against published maps.

Reads data/forecasts.csv, data/targets.csv, data/maps.csv (written by data/build_inputs.py) and, if present,
checks/second_verdicts.csv (the independent verdicts of a second model).
Writes results/scorecard.csv, sensitivity.csv, not_due.csv, tally.csv, agreement.csv, summary.txt, fig-timeline.svg.
Standard library only. Run: python3 scorecard.py

Rules: RULES.md (fixed before collection; applications changed after the checks are listed at its end). In short: a forecast is met when a map that delivers its target
(object, image volume or connectome, own team if the forecast is about one's own project, proofreading and
activity recording where required) is publicly reported strictly after the forecast and by the status date.
on time / late / not reached; not yet due if the main deadline is after the status date.
"""
from __future__ import annotations

import csv
import html
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA, RESULTS, CHECKS = HERE / "data", HERE / "results", HERE / "checks"
AS_OF = date(2026, 12, 7)
GRACE_DAYS = 365
VERDICTS = ("on time", "late", "not reached")
NOT_DUE = "not yet due"
KINDS = {"image": 0, "auto": 1, "connectome": 2}   # automated segmentation with synapses < neuron-level wiring diagram
ACTIVITY = {"": 0, "no": 0, "part": 1, "whole": 2, "every": 3}  # same-animal activity: none, part, across the brain, every neuron
EXISTED = "already existed"                         # rule 1.4, used for the readings other than the main one


def read(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def d(s: str) -> date:
    """ISO date; a year-month means the first day of that month."""
    return date.fromisoformat(s if len(s) == 10 else s + "-01")


def made_after(date_made: str) -> date:
    """Last day covered by the forecast's date (the day itself, or the end of the month for a year-month)."""
    if len(date_made) == 10:
        return date.fromisoformat(date_made)
    y, m = int(date_made[:4]), int(date_made[5:7])
    return date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)


@dataclass(frozen=True)
class Map:
    id: str
    when: date
    species: str
    covers: frozenset
    kind: str
    teams: frozenset
    proofread: str
    activity: str
    report: str = "paper"


@dataclass(frozen=True)
class Target:
    id: str
    reading: str
    species: str
    objects: tuple
    deliverable: str
    own_team: str = ""
    needs_proofread: bool = False
    needs_activity: str = ""


def load_maps(alt: bool = False) -> list[Map]:
    """alt=True: where a row has a second way of entering it (alt_covers, alt_proofread), use that one."""
    out = []
    for r in read(DATA / "maps.csv"):
        if alt:
            r = dict(r, covers=r.get("alt_covers") or r["covers"], proofread=r.get("alt_proofread") or r["proofread"])
        assert r["kind"] in KINDS and r["proofread"] in ("", "few", "part", "full"), r["id"]
        assert r["activity_same_animal"] in ACTIVITY and r["report"] in ("paper", "preprint", "release", "abstract"), r["id"]
        out.append(Map(r["id"], d(r["date"]), r["species"], frozenset(r["covers"].split(";")), r["kind"],
                       frozenset(r["team_keys"].split(";")), r["proofread"], r["activity_same_animal"], r["report"]))
    return sorted(out, key=lambda m: (m.when, m.id))


def load_targets() -> list[Target]:
    return [Target(r["id"], r["reading"], r["species"], tuple(r["objects"].split("+")), r["deliverable"], r["own_team"],
                   r["needs_proofread"] == "yes", r["needs_activity"]) for r in read(DATA / "targets.csv")]


def delivers(m: Map, t: Target, obj: str) -> bool:
    """True if map m delivers part `obj` of target t."""
    if obj not in m.covers:
        return False
    if KINDS[m.kind] < KINDS[t.deliverable]:
        return False
    if t.own_team and t.own_team not in m.teams:
        return False
    if t.needs_proofread and m.proofread != "full":
        return False
    if ACTIVITY[m.activity] < ACTIVITY[t.needs_activity]:
        return False
    return True


def first_meeting(t: Target, maps: list[Map], made: date) -> tuple[date, list[str]] | None:
    """Date on which every part of the target has been delivered, with the ids of the maps used (the earliest
    for each part). A part counts if a map reported strictly after `made` and by AS_OF delivers it; for a
    target of several parts, a part that was already delivered on or before `made` is credited as it stands
    (the forecast was then about the remaining parts). None if some part is missing or nothing was outstanding."""
    used, when = [], None
    for obj in t.objects:
        hit = next((m for m in maps if made < m.when <= AS_OF and delivers(m, t, obj)), None)
        old = next((m for m in maps if m.when <= made and delivers(m, t, obj)), None)
        if old is not None and len(t.objects) > 1:
            used.append(old.id + " (earlier)")
            continue
        if hit is None:
            return None
        used.append(hit.id)
        when = hit.when if when is None else max(when, hit.when)
    return (when, used) if when is not None else None


def existed_before(t: Target, maps: list[Map], made: date) -> bool:
    """Rule 1.4: every part of the target had already been delivered on or before the forecast date."""
    return all(any(m.when <= made and delivers(m, t, obj) for m in maps) for obj in t.objects)


def verdict(met: date | None, deadline: date, grace_days: int = 0) -> tuple[str, float | None]:
    """(verdict, delay in years; negative = early). Not-yet-due forecasts are handled by the caller."""
    if met is None:
        return "not reached", None
    days = (met - deadline).days
    return ("on time" if days <= grace_days else "late"), days / 365.25


def score() -> dict:
    forecasts = {f["id"]: f for f in read(DATA / "forecasts.csv")}
    maps, maps_alt, targets = load_maps(), load_maps(alt=True), load_targets()
    by_id: dict[str, dict[str, Target]] = {}
    for t in targets:
        by_id.setdefault(t.id, {})[t.reading] = t
    scored = [f for f in forecasts.values() if f["scored"] == "yes"]
    assert sorted(by_id) == sorted(f["id"] for f in scored), "every scored forecast needs targets, and only they"
    rows, sens, not_due = [], [], []
    for f in scored:
        made, deadline = made_after(f["date_made"]), d(f["deadline"])
        tm = by_id[f["id"]]["main"]
        assert not existed_before(tm, maps, made), f"{f['id']}: target already delivered before the forecast (rule 1.4)"
        hit = first_meeting(tm, maps, made)
        if deadline > AS_OF:    # not yet due: no verdict, but record whether it has already been met
            not_due.append({"id": f["id"], "author": f["author"], "made": f["date_made"], "deadline": f["deadline"],
                            "deadline_strict": f["deadline_strict"], "target": "+".join(tm.objects) + " " + tm.deliverable,
                            "verdict": NOT_DUE, "already_met_on": hit[0].isoformat() if hit else "",
                            "cost_text": f["cost_text"]})
            assert hit is None, f"{f['id']}: met before its deadline; move it to the scored rows"
            continue
        v, delay = verdict(hit[0] if hit else None, deadline)
        vg, _ = verdict(hit[0] if hit else None, deadline, GRACE_DAYS)
        va = verdict(hit[0] if hit else None, d(f["deadline_alt"]))[0] if f["deadline_alt"] else ""
        rows.append({"id": f["id"], "author": f["author"], "kind": f["kind"], "made": f["date_made"], "deadline": f["deadline"],
                     "target": "+".join(tm.objects) + " " + tm.deliverable + (" (own project)" if tm.own_team else ""),
                     "verdict": v, "met_by": "+".join(hit[1]) if hit else "", "met_on": hit[0].isoformat() if hit else "",
                     "delay_years": f"{delay:.2f}" if delay is not None else "", "verdict_grace_1y": vg,
                     "deadline_alt": f["deadline_alt"], "verdict_deadline_alt": va})
        for reading in ("strict", "loose", "permissive", "no_abstracts", "abstract_alt"):
            # no_abstracts: the main target, counting only papers, preprints and data releases as public reports
            # abstract_alt: the main target, with the maps that two coders entered differently taken the other way
            t = tm if reading in ("no_abstracts", "abstract_alt") else by_id[f["id"]].get(reading)
            if reading == "permissive" and tm.deliverable == "connectome":
                # rule 3 as first written: an automated segmentation with synapses counts; nothing else is relaxed
                t = Target(tm.id, reading, tm.species, tm.objects, "auto", tm.own_team, tm.needs_proofread, tm.needs_activity)
            pool = [m for m in maps if m.report != "abstract"] if reading == "no_abstracts" else maps
            if reading == "abstract_alt":
                pool = maps_alt
            if t is None:
                continue
            h = first_meeting(t, pool, made)
            vr, dr = verdict(h[0] if h else None, deadline)
            if existed_before(t, pool, made):
                vr, dr, h = EXISTED, None, None
            if reading in ("no_abstracts", "abstract_alt") and vr == v and (h[0] if h else None) == (hit[0] if hit else None):
                continue    # same as the main verdict: not repeated
            sens.append({"id": f["id"], "reading": reading, "deadline": f["deadline"], "verdict": vr,
                         "met_by": "+".join(h[1]) if h else "", "met_on": h[0].isoformat() if h else "",
                         "delay_years": f"{dr:.2f}" if dr is not None else ""})
    def tally(key):
        return {k: sum(key(r) == k for r in rows) for k in VERDICTS + (EXISTED,)}
    alt = {s["id"] + s["reading"]: s["verdict"] for s in sens}
    tallies = {"main": tally(lambda r: r["verdict"]), "grace_1y": tally(lambda r: r["verdict_grace_1y"]),
               "strict": tally(lambda r: alt.get(r["id"] + "strict", r["verdict"])),
               "loose": tally(lambda r: alt.get(r["id"] + "loose", r["verdict"])),
               "permissive": tally(lambda r: alt.get(r["id"] + "permissive", r["verdict"])),
               "no_abstracts": tally(lambda r: alt.get(r["id"] + "no_abstracts", r["verdict"])),
               "abstract_alt": tally(lambda r: alt.get(r["id"] + "abstract_alt", r["verdict"])),
               "alt_deadline": tally(lambda r: r["verdict_deadline_alt"] or r["verdict"])}
    return {"rows": rows, "sens": sens, "not_due": not_due, "tallies": tallies, "forecasts": forecasts, "maps": maps,
            "agreement": agreement(rows, not_due)}


def agreement(rows: list[dict], not_due: list[dict]) -> list[dict]:
    """Compare our main verdicts with the second model's (checks/second_verdicts.csv: id, deadline, verdict, note)."""
    path = CHECKS / "second_verdicts.csv"
    if not path.exists():
        return []
    second = {r["id"]: r for r in read(path)}
    out = []
    for r in rows + not_due:
        if r["id"] not in second:     # added after the second model's pass
            continue
        s = second[r["id"]]
        out.append({"id": r["id"], "ours_deadline": r["deadline"], "second_deadline": s.get("deadline", ""),
                    "ours": r["verdict"], "second": s.get("verdict", ""),
                    "same_verdict": "yes" if s.get("verdict", "") == r["verdict"] else "no",
                    "second_note": s.get("note", "")})
    return out


# ---------------------------------------------------------------------------
# Figure: each due forecast as a bar from the day it was made to its deadline, with the day it was met
# ---------------------------------------------------------------------------
INK, GREEN, AMBER, RED = "#1f2937", "#059669", "#d97706", "#dc2626"
COLOR = {"on time": GREEN, "late": AMBER, "not reached": RED}


def year_frac(x: date) -> float:
    return x.year + (x.timetuple().tm_yday - 0.5) / 366


def svg_timeline(res: dict, path: Path) -> None:
    rows = res["rows"]
    W, L, R, T, rowh = 760, 92, 20, 44, 30
    H = T + rowh * len(rows) + 62
    x0, x1 = 2012.0, 2027.5
    X = lambda yr: L + (yr - x0) / (x1 - x0) * (W - L - R)
    e = html.escape
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="t d" '
         'font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="12">',
         '<title id="t">Forecasts of connectome mapping whose deadline has passed: made, due, met</title>',
         '<desc id="d">One row per forecast. A grey bar runs from the day the forecast was made to its deadline; '
         'a coloured mark shows when the target was first publicly reported (green on time, amber late), which can be later than when the work was done; '
         'a red cross at the status date means not reached.</desc>',
         f'<style>.gr{{stroke:{INK};stroke-opacity:.12}}.ax{{stroke:{INK};stroke-opacity:.45}}text{{fill:{INK}}}</style>',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{L}" y="20" font-size="13" font-weight="600">Forecasts whose deadline has passed: made, due, met</text>']
    for yr in range(2012, 2028, 2):
        x = X(yr)
        s.append(f'<line class="gr" x1="{x:.1f}" x2="{x:.1f}" y1="{T - 6}" y2="{T + rowh * len(rows)}"/>')
        s.append(f'<text x="{x:.1f}" y="{T + rowh * len(rows) + 16}" text-anchor="middle">{yr}</text>')
    xa = X(year_frac(AS_OF))
    s.append(f'<line class="ax" x1="{xa:.1f}" x2="{xa:.1f}" y1="{T - 6}" y2="{T + rowh * len(rows)}" stroke-dasharray="2 3"/>')
    for i, r in enumerate(rows):
        y = T + rowh * i + rowh / 2
        a, b = X(year_frac(made_after(r["made"]))), X(year_frac(d(r["deadline"])))
        s.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end">{e(r["id"])}</text>')
        s.append(f'<rect x="{a:.1f}" y="{y - 5:.1f}" width="{max(b - a, 2):.1f}" height="10" fill="{INK}" fill-opacity=".28">'
                 f'<title>{e(r["id"])}: made {r["made"]}, due {r["deadline"]}</title></rect>')
        s.append(f'<line x1="{b:.1f}" x2="{b:.1f}" y1="{y - 9:.1f}" y2="{y + 9:.1f}" stroke="{INK}" stroke-width="2"/>')
        c = COLOR[r["verdict"]]
        if r["met_on"]:
            m = X(year_frac(d(r["met_on"])))
            s.append(f'<circle cx="{m:.1f}" cy="{y:.1f}" r="6" fill="{c}" stroke="#ffffff" stroke-width="2">'
                     f'<title>{e(r["id"])}: {r["verdict"]}, first public report {r["met_on"]} ({e(r["met_by"])})</title></circle>')
        else:
            s.append(f'<path d="M{xa - 5:.1f} {y - 5:.1f} L{xa + 5:.1f} {y + 5:.1f} M{xa - 5:.1f} {y + 5:.1f} L{xa + 5:.1f} {y - 5:.1f}" '
                     f'stroke="{c}" stroke-width="2.5"><title>{e(r["id"])}: not reached by {AS_OF.isoformat()}</title></path>')
    ly = H - 16
    s.append(f'<rect x="{L}" y="{ly - 9}" width="26" height="10" fill="{INK}" fill-opacity=".28"/>'
             f'<line x1="{L + 26}" x2="{L + 26}" y1="{ly - 13}" y2="{ly + 5}" stroke="{INK}" stroke-width="2"/>'
             f'<text x="{L + 34}" y="{ly}">made, to deadline</text>')
    lx = L + 170
    for lab, c in (("reported on time", GREEN), ("reported late", AMBER)):
        s.append(f'<circle cx="{lx}" cy="{ly - 4}" r="6" fill="{c}"/><text x="{lx + 12}" y="{ly}">{lab}</text>')
        lx += 135
    s.append(f'<path d="M{lx - 5} {ly - 9} L{lx + 5} {ly + 1} M{lx - 5} {ly + 1} L{lx + 5} {ly - 9}" stroke="{RED}" stroke-width="2.5"/>'
             f'<text x="{lx + 12}" y="{ly}">not reached by 7 Dec 2026</text>')
    s.append("</svg>")
    path.write_text("\n".join(s) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def summary(res: dict) -> str:
    out = [f"Q-058 connectome-mapping forecasts, status {AS_OF.isoformat()}", ""]
    for r in res["rows"]:
        extra = f" (met by {r['met_by']} on {r['met_on']}, {float(r['delay_years']):+.2f} y)" if r["met_on"] else ""
        out.append(f"{r['id']:8} due {r['deadline']}: {r['verdict']}{extra}")
    out += ["", "other readings:"]
    for r in res["sens"]:
        extra = f" (met by {r['met_by']} on {r['met_on']}, {float(r['delay_years']):+.2f} y)" if r["met_on"] else ""
        out.append(f"{r['id']:8} {r['reading']:12}: {r['verdict']}{extra}")
    for r in res["rows"]:
        if r["deadline_alt"]:
            out.append(f"{r['id']:8} alternative deadline {r['deadline_alt']}: {r['verdict_deadline_alt']}")
    out.append("")
    fmt = lambda t: ", ".join(f"{k} {t[k]}" for k in VERDICTS + (EXISTED,) if k in VERDICTS or t[k])
    names = {"main": f"main, {len(res['rows'])} forecasts", "grace_1y": "with one year of grace",
             "strict": "strict reading where defined", "loose": "loose reading where defined",
             "permissive": "rule 3 as first written: automated segmentations count, nothing else relaxed",
             "no_abstracts": "conference abstracts not counted",
             "abstract_alt": "the 2022 fly-brain abstract read as a whole-brain connectome, completion not stated for the optic lobes",
             "alt_deadline": "alternative deadline where defined"}
    for k, t in res["tallies"].items():
        out.append(f"tally ({names[k]}): {fmt(t)}")
    out += ["", "not yet due (no verdict):"]
    for r in res["not_due"]:
        out.append(f"{r['id']:8} due {r['deadline']}: {r['target']}")
    if res["agreement"]:
        same = sum(a["same_verdict"] == "yes" for a in res["agreement"])
        out += ["", f"second model: same verdict on {same} of {len(res['agreement'])} rows"]
        out += [f"  {a['id']:8} ours {a['ours']} / second {a['second'] or '(none)'}" for a in res["agreement"] if a["same_verdict"] != "yes"]
    return "\n".join(out) + "\n"


def main() -> None:
    res = score()
    RESULTS.mkdir(exist_ok=True)
    write_csv(RESULTS / "scorecard.csv", res["rows"])
    write_csv(RESULTS / "sensitivity.csv", res["sens"])
    write_csv(RESULTS / "not_due.csv", res["not_due"])
    write_csv(RESULTS / "tally.csv", [{"counting": k, **t} for k, t in res["tallies"].items()])
    write_csv(RESULTS / "agreement.csv", res["agreement"])
    svg_timeline(res, RESULTS / "fig-timeline.svg")
    text = summary(res)
    (RESULTS / "summary.txt").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()

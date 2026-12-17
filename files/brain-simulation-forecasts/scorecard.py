"""Q-033: score dated forecasts of brain simulation itself (Blue Brain, Markram, Modha, Diesmann, HBP).

Reads data/predictions.csv, data/targets.csv, data/simulations.csv, data/reference.csv.
Writes results/scorecard.csv, results/sensitivity.csv, results/tally.csv, results/progress.csv,
results/fig-scale.svg and results/summary.txt (also printed). Standard library only.
Run: python3 scorecard.py

Rule (fixed before scoring, README.md):
  * A forecast is met when a simulation that satisfies its target (species, extent, structure, level of
    detail, minimum neurons and synapses, maximum slowdown) is reported (paper, preprint or the team's own
    dated announcement) strictly after the forecast was made and no later than 7 December 2026.
  * on time: first such report on or before the deadline; late: after it; not reached: none yet.
  * Sensitivity: one year of grace; an alternative deadline where the text allows one; the 'loose'
    reading of the target where the text allows one.
"""
from __future__ import annotations

import csv
import html
import math
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA, RESULTS = HERE / "data", HERE / "results"
AS_OF = date(2026, 12, 7)
GRACE_DAYS = 365
# point = single-compartment; reduced = a few compartments, no reconstructed morphology; detailed = reconstructed morphology
# unstated = the report does not say which neuron model was used (counts only for targets with detail "any")
DETAIL_RANK = {"unstated": 0, "point": 1, "reduced": 2, "detailed": 3}
EXTENT_RANK = {"network": 0, "microcircuit": 1, "region": 2, "whole_cortex": 3, "whole_brain": 4}
ADMISSIBLE = {"peer-reviewed", "preprint", "announcement", "web page"}   # dated public reports by the team
VERDICTS = ("on time", "late", "not reached")
MAMMALS = {"human", "mouse", "rat", "macaque", "marmoset", "cat", "pig", "ferret"}   # species values that count as "mammal"


def read(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(x: str) -> float | None:
    return float(x) if x not in ("", None) else None


def d(s: str) -> date:
    """ISO date; a bare year-month means the first day of that month."""
    return date.fromisoformat(s if len(s) == 10 else s + "-01")


@dataclass(frozen=True)
class Sim:
    id: str
    when: date
    team: str
    species: str
    extent: str
    structure: str
    detail: str
    neurons: float
    synapses: float | None
    rtf: float | None
    status: str
    validated: bool = False


@dataclass(frozen=True)
class Target:
    pred: str
    reading: str
    species: str
    extent: str
    structure: str
    detail: str
    neurons_nominal: float
    neurons_min: float
    synapses_min: float | None
    rtf_max: float | None
    team: str = ""                  # named person whose team's own model the forecast is about (matched in the team field)
    needs_validation: bool = False  # the report must claim comparison with experimental data


def load_sims() -> list[Sim]:
    out = [Sim(r["id"], d(r["date"]), r["team"], r["species"], r["extent"], r["structure"], r["detail"],
               float(r["neurons"]), num(r["synapses"]), num(r["rtf"]), r["status"], r["validated"] == "yes")
           for r in read("simulations.csv")]
    for s in out:
        assert s.status in ADMISSIBLE, f"{s.id}: status {s.status!r} is not an admissible report"
    return sorted(out, key=lambda s: (s.when, s.id))


def load_targets() -> list[Target]:
    return [Target(r["id"], r["reading"], r["species"], r["extent"], r["structure"], r["detail"],
                   float(r["neurons_nominal"]), float(r["neurons_min"]), num(r["synapses_min"]), num(r["rtf_max"]),
                   r["team"], r["needs_validation"] == "yes")
            for r in read("targets.csv")]


def satisfies(s: Sim, t: Target) -> bool:
    """True if simulation s meets every requirement of target t. Unknown counts never satisfy a minimum."""
    if t.species == "mammal":
        if s.species not in MAMMALS:
            return False
    elif t.species != "any" and s.species != t.species:
        return False
    if t.team and t.team not in s.team:
        return False
    if t.needs_validation and not s.validated:
        return False
    if t.extent != "any" and EXTENT_RANK[s.extent] < EXTENT_RANK[t.extent]:
        return False
    if t.structure != "any" and s.structure != t.structure and s.extent != "whole_brain":
        return False
    if t.detail != "any" and DETAIL_RANK[s.detail] < DETAIL_RANK[t.detail]:
        return False
    if s.neurons < t.neurons_min:
        return False
    if t.synapses_min is not None and (s.synapses is None or s.synapses < t.synapses_min):
        return False
    if t.rtf_max is not None and (s.rtf is None or s.rtf > t.rtf_max):
        return False
    return True


def made_after(date_made: str) -> date:
    """Last day covered by the forecast's date: the day itself, or the end of the month for a year-month date."""
    if len(date_made) == 10:
        return date.fromisoformat(date_made)
    y, m = int(date_made[:4]), int(date_made[5:7])
    return date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)


def first_meeting(t: Target, sims: list[Sim], made: date) -> Sim | None:
    """Earliest simulation reported strictly after the forecast was made, and by AS_OF, that meets the target.
    A report dated the same day (or month, for month-precision dates) as the forecast does not count."""
    for s in sims:
        if made < s.when <= AS_OF and satisfies(s, t):
            return s
    return None


def verdict(first: Sim | None, deadline: date, grace_days: int = 0) -> tuple[str, float | None]:
    """Return (verdict, delay in years; negative = early)."""
    if first is None:
        return "not reached", None
    delay = (first.when - deadline).days / 365.25
    return ("on time" if (first.when - deadline).days <= grace_days else "late"), delay


def best_before(t: Target, sims: list[Sim], when: date) -> Sim | None:
    """Largest simulation in our list (by neurons) at the target's level of detail reported by `when`."""
    pool = [s for s in sims if s.when <= when and DETAIL_RANK[s.detail] >= DETAIL_RANK[t.detail]]
    return max(pool, key=lambda s: (s.neurons, -s.when.toordinal()), default=None)


def score() -> dict:
    preds = {p["id"]: p for p in read("predictions.csv")}
    sims, targets = load_sims(), load_targets()
    rows, sens, progress = [], [], []
    for t in targets:
        p = preds[t.pred]
        made, deadline = made_after(p["date_made"]), d(p["deadline"])
        first = first_meeting(t, sims, made)
        v, delay = verdict(first, deadline)
        vg, _ = verdict(first, deadline, GRACE_DAYS)
        va = verdict(first, d(p["deadline_alt"]))[0] if p["deadline_alt"] else ""
        rec = {"id": t.pred, "reading": t.reading, "author": p["author"], "made": p["date_made"],
               "deadline": p["deadline"], "target": f"{t.species} {t.extent} {t.structure} {t.detail} >= {t.neurons_min:.4g} neurons"
               + (f", >= {t.synapses_min:.3g} synapses" if t.synapses_min else "")
               + (f", <= {t.rtf_max:g}x slower than real time" if t.rtf_max else ""),
               "verdict": v, "verdict_grace_1y": vg, "deadline_alt": p["deadline_alt"], "verdict_deadline_alt": va,
               "first_met_by": first.id if first else "", "first_met_on": first.when.isoformat() if first else "",
               "delay_years": f"{delay:.2f}" if delay is not None else ""}
        (rows if t.reading == "main" else sens).append(rec)
        if t.reading != "main" or t.detail != "detailed" or first is not None or not t.neurons_nominal:
            continue    # neuron-count progress is only informative for unmet cellular-level targets with a size
        for label, when in (("deadline", min(deadline, AS_OF)), ("now", AS_OF)):
            b = best_before(t, sims, when)
            progress.append({"id": t.pred, "at": label, "date": when.isoformat(),
                             "best_sim": b.id if b else "", "best_neurons": f"{b.neurons:.4g}" if b else "",
                             "best_species": b.species if b else "", "best_extent": b.extent if b else "",
                             "fraction_of_target_neurons": f"{b.neurons / t.neurons_nominal:.3g}" if b else ""})
    mains = [r["id"] for r in rows]
    scored = [p["id"] for p in preds.values() if p["scored"] == "yes"]
    assert sorted(mains) == sorted(scored), "every scored forecast needs exactly one main target"
    tally = {k: sum(r["verdict"] == k for r in rows) for k in VERDICTS}
    tally_grace = {k: sum(r["verdict_grace_1y"] == k for r in rows) for k in VERDICTS}
    loose = {r["id"]: r for r in sens if r["reading"] == "loose"}
    tally_loose = {k: sum(loose.get(r["id"], r)["verdict"] == k for r in rows) for k in VERDICTS}
    human_whole = [x for x in sims if x.species == "human" and x.extent == "whole_brain" and x.when <= AS_OF]
    max_syn = max((x for x in human_whole if x.synapses), key=lambda x: x.synapses)
    fastest = min((x for x in sims if x.neurons >= 2e10 and x.rtf and x.when <= AS_OF), key=lambda x: x.rtf)
    gaps = {"max_synapses_human_whole_brain": max_syn, "fastest_human_scale": fastest}
    return {"gaps": gaps, "rows": rows, "sens": sens, "progress": progress, "tally": tally, "tally_grace": tally_grace,
            "tally_loose": tally_loose, "preds": preds, "sims": sims, "targets": targets}


# ---------------------------------------------------------------------------
# Figure: largest simulations by year (neurons, log scale) and the forecast targets
# ---------------------------------------------------------------------------
BLUE, GREEN, RED, INK = "#2563eb", "#059669", "#dc2626", "#1f2937"


def year_frac(x: date) -> float:
    return x.year + (x.timetuple().tm_yday - 0.5) / 366


def svg_scale(res: dict, path: Path) -> None:
    sims, preds = res["sims"], res["preds"]
    main = {t.pred: t for t in res["targets"] if t.reading == "main" and t.neurons_nominal}
    W, H, L, R, T, B = 760, 440, 70, 20, 40, 64
    pw, ph = W - L - R, H - T - B
    x0, x1, y0, y1 = 2004.5, 2027.5, 3, 12
    X = lambda yr: L + (yr - x0) / (x1 - x0) * pw
    Y = lambda n: T + ph - (math.log10(n) - y0) / (y1 - y0) * ph
    e = html.escape
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" '
         'aria-labelledby="t d" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="12">',
         '<title id="t">Brain simulations by neuron count, and the forecast targets</title>',
         '<desc id="d">Log scale of neurons from 1,000 to 1 trillion, years 2005 to 2027. Detailed (multi-compartment) '
         'simulations in filled blue circles, few-compartment in hollow blue circles, point-neuron simulations in green diamonds, a 2006 report that does not state its neuron model as a hollow grey diamond, forecast targets as red hollow squares '
         'at their deadlines.</desc>',
         f'<style>.ax{{stroke:{INK};stroke-opacity:.45}}.gr{{stroke:{INK};stroke-opacity:.12}}text{{fill:{INK}}}</style>',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    for k in range(y0, y1 + 1):
        y = Y(10 ** k)
        s.append(f'<line class="gr" x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}"/>')
        s.append(f'<text x="{L - 6}" y="{y + 4:.1f}" text-anchor="end">10<tspan dy="-6" font-size="9">{k}</tspan></text>')
    for yr in range(2005, 2028, 5):
        x = X(yr)
        s.append(f'<line class="gr" x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{T + ph}"/>')
        s.append(f'<text x="{x:.1f}" y="{T + ph + 16}" text-anchor="middle">{yr}</text>')
    for n, lab in ((86e9, "human brain, 86 billion"), (70e6, "mouse brain, ~70 million")):
        y = Y(n)
        s.append(f'<line class="ax" x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke-dasharray="6 4"/>')
        s.append(f'<text x="{X(2014.0):.1f}" y="{y - 4:.1f}" font-size="11">{lab}</text>')
    xa = X(year_frac(AS_OF))
    s.append(f'<line class="ax" x1="{xa:.1f}" x2="{xa:.1f}" y1="{T}" y2="{T + ph}" stroke-dasharray="2 3"/>')
    s.append(f'<text x="{xa - 3:.1f}" y="{T + 12}" text-anchor="end" font-size="11">7 Dec 2026</text>')
    for t_id, t in main.items():
        p = preds[t_id]
        cx, cy = X(year_frac(d(p["deadline"]))), Y(t.neurons_nominal)
        tip = f'{t_id}: {p["author"]}, due {p["deadline"]}; target {t.species} {t.extent}, {t.detail}'
        s.append(f'<rect x="{cx - 6:.1f}" y="{cy - 6:.1f}" width="12" height="12" fill="none" stroke="{RED}" '
                 f'stroke-width="2"><title>{e(tip)}</title></rect>')
    labels = {}
    for t_id, t in main.items():
        key = (d(preds[t_id]["deadline"]).year, round(math.log10(t.neurons_nominal), 1))
        labels.setdefault(key, []).append(t_id)
    for (yr, lg), ids in labels.items():
        cx = sum(X(year_frac(d(preds[i]["deadline"]))) for i in ids) / len(ids)
        cy = Y(10 ** lg)
        crowded = any(abs(X(year_frac(d(preds[o]["deadline"]))) - cx) < 30 and 0 < cy - Y(main[o].neurons_nominal) < 40
                      for o in main if o not in ids)
        beside = any(abs(X(year_frac(d(preds[o]["deadline"]))) - cx) < 45 and abs(cy - Y(main[o].neurons_nominal)) < 5
                     and X(year_frac(d(preds[o]["deadline"]))) < cx for o in main if o not in ids)
        if crowded:     # another target just above: label to the right instead
            s.append(f'<text x="{cx + 10:.1f}" y="{cy + 4:.1f}" font-size="10">{e(", ".join(ids))}</text>')
        elif beside:    # another target just to the left at the same height (labelled above): label to the right
            s.append(f'<text x="{cx + 10:.1f}" y="{cy + 4:.1f}" font-size="10">{e(", ".join(ids))}</text>')
        else:
            s.append(f'<text x="{cx:.1f}" y="{cy - 10:.1f}" text-anchor="middle" font-size="10">{e(", ".join(ids))}</text>')
    for sm in sims:
        cx, cy = X(year_frac(sm.when)), Y(sm.neurons)
        tip = f'{sm.id} {sm.when.isoformat()}: {sm.team}; {sm.species}, {sm.extent}, {sm.detail}; {sm.neurons:.3g} neurons'
        if sm.detail == "detailed":
            s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{BLUE}" stroke="#ffffff" stroke-width="2">'
                     f'<title>{e(tip)}</title></circle>')
        elif sm.detail == "unstated":
            s.append(f'<path d="M{cx:.1f} {cy - 6:.1f} L{cx + 6:.1f} {cy:.1f} L{cx:.1f} {cy + 6:.1f} L{cx - 6:.1f} {cy:.1f} Z" '
                     f'fill="#ffffff" stroke="{INK}" stroke-width="1.5"><title>{e(tip)}</title></path>')
        elif sm.detail == "reduced":
            s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="#ffffff" stroke="{BLUE}" stroke-width="2">'
                     f'<title>{e(tip)}</title></circle>')
        else:
            s.append(f'<path d="M{cx:.1f} {cy - 6:.1f} L{cx + 6:.1f} {cy:.1f} L{cx:.1f} {cy + 6:.1f} L{cx - 6:.1f} {cy:.1f} Z" '
                     f'fill="{GREEN}" stroke="#ffffff" stroke-width="2"><title>{e(tip)}</title></path>')
        s.append(f'<text x="{cx:.1f}" y="{cy + 18:.1f}" text-anchor="middle" font-size="10">{sm.id}</text>')
    s.append(f'<rect class="ax" x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none"/>')
    s.append(f'<text x="{L}" y="{T - 22}" font-size="13" font-weight="600">Brain simulations in our list (neurons, log scale) and forecast targets</text>')
    lx, ly = L, H - 18
    s.append(f'<circle cx="{lx + 6}" cy="{ly - 4}" r="5" fill="{BLUE}"/><text x="{lx + 16}" y="{ly}">detailed neurons</text>')
    lx += 120
    s.append(f'<circle cx="{lx + 6}" cy="{ly - 4}" r="4.5" fill="#ffffff" stroke="{BLUE}" stroke-width="2"/><text x="{lx + 16}" y="{ly}">few-compartment</text>')
    lx += 130
    s.append(f'<path d="M{lx + 6} {ly - 10} L{lx + 12} {ly - 4} L{lx + 6} {ly + 2} L{lx} {ly - 4} Z" fill="{GREEN}"/><text x="{lx + 18}" y="{ly}">point neurons</text>')
    lx += 130
    s.append(f'<rect x="{lx}" y="{ly - 10}" width="12" height="12" fill="none" stroke="{RED}" stroke-width="2"/><text x="{lx + 18}" y="{ly}">forecast target, at its deadline</text>')
    s.append('</svg>')
    path.write_text("\n".join(s) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def summary(res: dict) -> str:
    lines = [f"Q-033 brain-simulation forecasts, status {AS_OF.isoformat()}", ""]
    for r in res["rows"]:
        extra = f" (first met by {r['first_met_by']} on {r['first_met_on']}, {float(r['delay_years']):+.2f} y)" if r["first_met_by"] else ""
        lines.append(f"{r['id']:6} due {r['deadline']}: {r['verdict']}{extra}")
    lines.append("")
    lines.append("other readings:")
    for r in res["sens"]:
        extra = f" (first met by {r['first_met_by']} on {r['first_met_on']}, {float(r['delay_years']):+.2f} y)" if r["first_met_by"] else ""
        lines.append(f"{r['id']:6} {r['reading']:6} due {r['deadline']}: {r['verdict']}{extra}")
    for r in res["rows"]:
        if r["deadline_alt"]:
            lines.append(f"{r['id']:6} alt deadline {r['deadline_alt']}: {r['verdict_deadline_alt']}")
    lines.append("")
    fmt = lambda t: ", ".join(f"{k} {t[k]}" for k in VERDICTS)
    lines.append(f"tally (main, {len(res['rows'])} forecasts): {fmt(res['tally'])}")
    lines.append(f"tally with one year of grace: {fmt(res['tally_grace'])}")
    lines.append(f"tally with loose readings where defined: {fmt(res['tally_loose'])}")
    lines.append("")
    lines.append("largest simulation in our list at the target's level of detail (any species or extent), neurons as a fraction of the target:")
    for p in res["progress"]:
        if True:
            lines.append(f"  {p['id']:6} {p['at']:8} {p['date']}: {p['best_sim']} {p['best_neurons']} ({p['best_species']}, "
                         f"{p['best_extent']}) = {p['fraction_of_target_neurons']}")
    g = res["gaps"]
    ms, fs = g["max_synapses_human_whole_brain"], g["fastest_human_scale"]
    lines.append("")
    lines.append(f"most synapses in a whole-human-brain simulation: {ms.id} {ms.synapses:.3g} "
                 f"= {ms.synapses / 1.04e15:.3g} of Diesmann's 1.04e15 and {ms.synapses / 2e14:.3g} of Modha's 2e14")
    lines.append(f"fastest simulation with >= 2e10 neurons and a reported speed: {fs.id}, {fs.rtf:g}x slower than real time "
                 f"({fs.synapses:.3g} synapses = {fs.synapses / 2e14:.3g} of Modha's 2e14)")
    return "\n".join(lines) + "\n"


def main() -> None:
    res = score()
    RESULTS.mkdir(exist_ok=True)
    write_csv(RESULTS / "scorecard.csv", res["rows"])
    write_csv(RESULTS / "sensitivity.csv", res["sens"])
    write_csv(RESULTS / "progress.csv", res["progress"])
    write_csv(RESULTS / "tally.csv", [{"counting": name, **t} for name, t in
                                      (("main", res["tally"]), ("grace_1y", res["tally_grace"]),
                                       ("loose", res["tally_loose"]))])
    svg_scale(res, RESULTS / "fig-scale.svg")
    text = summary(res)
    (RESULTS / "summary.txt").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()

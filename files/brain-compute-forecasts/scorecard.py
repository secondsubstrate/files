"""Q-029: score dated forecasts of brain-equivalent computing hardware (Moravec, Bostrom, Kurzweil).

Reads data/*.csv, writes results/*.csv and results/*.svg, prints a summary (copy in results/summary.txt).
Standard library only. Run: python3 scorecard.py
"""

from __future__ import annotations

import csv
import html
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA, RESULTS = HERE / "data", HERE / "results"
AS_OF_DATE = "2026-12-07"   # status date; observations after it are ignored everywhere
LENIENT_YEARS = 2           # sensitivity: a forecast counts as on time if met within 2 years of its date
PC_REST_USD_2010 = 400      # Kurzweil (2010): motherboard ($100 or less) + "everything else ($300)", in 2010 dollars
MORAVEC_PDP10_MIPS = 0.655  # DEC PDP-10 (1968) in Moravec's 1998 table
ASCI_RED_RMAX = 1.338e12    # TOP500 Nov 1997 No. 1, the machine Moravec's 1998 "today's very biggest supercomputers" refers to
GIB = 2 ** 30


@dataclass(frozen=True)
class Point:
    t: float
    value: float
    label: str
    date: str


def decimal_date(s: str) -> float:
    """'YYYY', 'YYYY-MM' (mid-month) or 'YYYY-MM-DD' -> decimal year."""
    parts = [int(x) for x in s.split("-")]
    y = parts[0]
    m = parts[1] if len(parts) > 1 else 7
    d = parts[2] if len(parts) > 2 else (15 if len(parts) > 1 else 1)
    start = date(y, 1, 1).toordinal()
    length = date(y + 1, 1, 1).toordinal() - start
    return y + (date(y, m, d).toordinal() - start) / length


AS_OF = decimal_date(AS_OF_DATE)


def end_of(year: int) -> float:
    return year + 1 - 1e-9


# ---------------------------------------------------------------------------
# Loading and units
# ---------------------------------------------------------------------------

def load_csv(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cpi_table() -> dict[int, float]:
    return {int(r["year"]): float(r["cpi_u"]) for r in load_csv("cpi_u.csv")}


def deflate(amount: float, from_year: int, to_year: int, cpi: dict[int, float]) -> float:
    """Express `amount` dollars of `from_year` in dollars of `to_year` (CPI-U)."""
    return amount * cpi[to_year] / cpi[from_year]


def cut(points: list[Point]) -> list[Point]:
    """Sorted, and nothing after the status date."""
    return sorted((p for p in points if p.t <= AS_OF), key=lambda p: p.t)


# ---------------------------------------------------------------------------
# Series
# ---------------------------------------------------------------------------

def top500_points(column: str) -> list[Point]:
    """TOP500 rank 1 (ranked by Rmax). For 'rpeak_flops' this is the peak of the Linpack leader,
    not necessarily the highest peak on the list."""
    return cut([Point(decimal_date(r["list"]), float(r[column]), f'{r["system"]} (TOP500 {r["list"]})', r["list"])
                for r in load_csv("top500_no1.csv")])


def moravec_points(cpi: dict[int, float]) -> list[Point]:
    """MIPS per thousand 1997 dollars: Moravec's 1998 table (yearly) plus his own December 1999 observation."""
    pts = [Point(int(r["year"]) + 0.5, float(r["mips_per_1997kusd"]), f'{r["machine"]} ({r["year"]})', r["year"])
           for r in load_csv("moravec_1998_appendix.csv")]
    for r in load_csv("moravec_1999_observation.csv"):
        y = int(r["date"][:4])
        k1997 = deflate(float(r["cost_usd"]), y, 1997, cpi) / 1000
        pts.append(Point(decimal_date(r["date"]), float(r["mips"]) / k1997,
                         f'{r["machine"]} (${float(r["cost_usd"]):,.0f}, {r["mips"]} MIPS, Moravec Dec 1999)', r["date"][:7]))
    return cut(pts)


GPU_COLUMNS = {"fp32": "fp32_flops", "fp16m": "fp16_matrix_dense_flops", "lowfp": "lowfp_sparse_flops"}
GPU_NAMES = {"fp32": "peak FP32", "fp16m": "peak 16-bit matrix (dense)",
             "lowfp": "peak lowest-precision floating-point matrix rate with sparsity (FP4 or FP8)"}


def gpu_points(precision: str, dollar_year: int | None, cpi: dict[int, float], single_pc: bool = False) -> list[Point]:
    """Peak FLOP/s per $1,000 (dollar_year dollars; None = nominal) for each consumer card, at launch price.

    single_pc: instead of scaling per dollar, the FLOP/s of one PC costing at most $1,000:
    the card plus Kurzweil's 2010 allowance for the rest of the machine, both in dollar_year dollars."""
    col = GPU_COLUMNS[precision]
    pts = []
    for r in load_csv("consumer_gpus.csv"):
        if not r[col]:
            continue
        flops, price = float(r[col]), float(r["launch_price_usd"])
        y = int(r["release_date"][:4])
        basis = dollar_year or y
        price_b = deflate(price, y, basis, cpi)
        if single_pc:
            if price_b + deflate(PC_REST_USD_2010, 2010, basis, cpi) > 1000:
                continue
            value = flops
        else:
            value = flops / price_b * 1000
        fmt = f' {r["lowfp_format"]}' if precision == "lowfp" else ""
        pts.append(Point(decimal_date(r["release_date"]), value,
                         f'{r["name"]} (${price:g}, {r["release_date"]}{fmt})', r["release_date"]))
    return cut(pts)


def memory_points(dollar_year: int | None, cpi: dict[int, float]) -> list[Point]:
    """GiB of DRAM per $1,000: dated retail observations (McCallum to mid-2024, then Keepa's monthly
    cheapest listing, both via Stanford DAM) and three December 2026 quotes. Module capacities are
    binary gigabytes, so price per GiB = item price / labelled capacity."""
    pts = []
    for r in load_csv("dram_prices_stanford_dam.csv"):
        y = int(r["date"][:4])
        per_gib = float(r["unit_price_usd"]) / float(r["capacity_gb"])
        if dollar_year:
            per_gib = deflate(per_gib, y, dollar_year, cpi)
        src = "McCallum" if r["source"] == "mccallum" else "Keepa cheapest listing"
        pts.append(Point(decimal_date(r["date"]), 1000 / per_gib,
                         f'{r["representative"][:60]} ({src}, {r["date"]})', r["date"]))
    for r in load_csv("dram_2026.csv"):
        per_gib = float(r["usd_per_gb"])
        if dollar_year:
            per_gib = deflate(per_gib, 2026, dollar_year, cpi)
        pts.append(Point(decimal_date(r["date"]), 1000 / per_gib, f'{r["item"]}, {r["date"]}', r["date"]))
    return cut(pts)


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

def best_by(points: list[Point], t: float) -> Point | None:
    best = None
    for p in points:
        if p.t <= t and (best is None or p.value > best.value):
            best = p
    return best


def latest(points: list[Point]) -> Point | None:
    return points[-1] if points else None


def first_reaching(points: list[Point], required: float) -> Point | None:
    for p in points:
        if p.value >= required:
            return p
    return None


def evaluate(required: float, deadline: int, points: list[Point], grace: float = 0.0,
             gap: tuple[float, float] | None = None, window_start: int | None = None) -> dict:
    """'Value >= required by the end of `deadline` (+ grace years)'. Forecasts not yet due get a status only.
    If the series has no observation before the deadline, the verdict is 'no data at deadline'.
    `gap`: (last observation below the target, first above): the crossing date is only known to lie in it,
    so the delay is reported as an upper bound.
    `window_start`: for forecasts given as a window ('between 2004 and 2008'), a first crossing before the
    window is 'met early' rather than 'met'."""
    points = cut(points)
    cutoff = end_of(deadline) + grace
    due = end_of(deadline) <= AS_OF
    at = best_by(points, min(cutoff, AS_OF)) if due else None
    now = best_by(points, AS_OF)
    first = first_reaching(points, required)
    late = None
    if first is not None and first.t > end_of(deadline):
        late = f"{first.t - end_of(deadline):.1f}"
        if gap and gap[0] <= first.t <= gap[1]:
            late = f"at most {late}"
    if not due:
        verdict = "not yet due"
    elif at is None:
        verdict = "no data at deadline"
    elif at.value >= required:
        verdict = "met early" if (window_start is not None and first is not None and first.t < window_start) else "met"
    elif first is not None:
        verdict = "met late"
    else:
        verdict = "not met"
    in_window = ""
    if window_start is not None and first is not None and verdict in ("met", "met early"):
        in_window = "yes" if first.t >= window_start else "early"
    last = latest(points)
    return {
        "verdict": verdict,
        "best_at_deadline": at.value if at else None,
        "best_at_deadline_label": at.label if at else "",
        "ratio_at_deadline": at.value / required if at else None,
        "first_reached": first.date if first else "",
        "first_reached_label": first.label if first else "",
        "years_late": late if verdict == "met late" else None,
        "gap_note": (f"last observation below the target {gap[0]:.1f}; the crossing lies between that and the first observation above it"
                     if gap and first and gap[0] <= first.t <= gap[1] else ""),
        "first_crossing_in_window": in_window,
        "best_to_date": now.value if now else None,
        "best_to_date_label": now.label if now else "",
        "ratio_best_to_date": now.value / required if now else None,
        "latest_observation": last.value if last else None,
        "latest_observation_label": last.label if last else "",
        "ratio_latest_observation": last.value / required if last else None,
    }


def variants(pred: dict, cpi: dict[int, float]) -> list[tuple[str, float, list[Point], dict]]:
    """(reading, required value, series, extra evaluate() args) for one forecast; the first is the main reading."""
    metric, thr = pred["metric"], float(pred["threshold"])
    dy = int(pred["dollar_year"]) if pred["dollar_year"] else None
    win = {"window_start": int(pred["window_start"])} if pred.get("window_start") else {}
    if metric == "top500_rmax":
        rmax, rpeak = top500_points("rmax_flops"), top500_points("rpeak_flops")
        out = [("TOP500 No. 1, Rmax (Linpack)", thr, rmax, win), ("TOP500 No. 1 (by Rmax), its Rpeak", thr, rpeak, win)]
        if pred["id"] == "M98a":
            # Moravec's "a few million MIPS" for 1998's biggest supercomputers = ASCI Red (1.338e12 FLOP/s):
            # 1 MIPS = 0.45-0.67 MFLOP/s, so 10^8 MIPS = 4.5e13-6.7e13 FLOP/s; 1 MIPS = 1 MFLOP/s gives 1e14.
            out += [("1e8 MIPS at 1 MIPS = 1 MFLOP/s", 1e14, rmax, {}),
                    ("1e8 MIPS at 'a few million MIPS' = ASCI Red (3 million)", 1e8 * ASCI_RED_RMAX / 3e6, rmax, {})]
        return out
    if metric == "moravec_mips":
        k1997 = deflate(float(pred["budget_usd"]), dy, 1997, cpi) / 1000
        k1997_10m = deflate(10e6, dy, 1997, cpi) / 1000
        pts = moravec_points(cpi)
        below = [q for q in pts if q.value < thr / k1997 and q.t < 2000]
        gap = {"gap": (below[-1].t if below else 0.0, 2000.0)}
        unit = "MIPS per $1,000 of 1997"
        return [(f"${float(pred['budget_usd']):,.0f} ({dy} $) buys {thr:.3g} MIPS; {unit}; Moravec's table and his Dec 1999 iBook figure", thr / k1997, pts, gap),
                ("same, deadline 1986 (ten years from the 1976 manuscript)", thr / k1997, pts, {**gap, "deadline": 1986}),
                ("same, half the MIPS (LSI-11-class machines instead of the PDP-10)", thr / 2 / k1997, pts, gap),
                (f"$10,000,000 ({dy} $), 'large computers'", thr / k1997_10m, pts, gap)]
    if metric == "gpu_fp32":
        return [(f"peak FP32 per $1,000 ({dy} $), card at launch price", thr, gpu_points("fp32", dy, cpi), {}),
                ("peak FP32 per $1,000 (nominal $)", thr, gpu_points("fp32", None, cpi), {}),
                (f"peak 16-bit matrix (dense) per $1,000 ({dy} $)", thr, gpu_points("fp16m", dy, cpi), {}),
                (f"lowest-precision float with sparsity (FP4/FP8) per $1,000 ({dy} $)", thr, gpu_points("lowfp", dy, cpi), {}),
                (f"one PC <= $1,000 ({dy} $): card + $400 of 2010, peak FP32", thr, gpu_points("fp32", dy, cpi, single_pc=True), {})]
    if metric == "memory_tb":
        return [(f"GiB of DRAM per $1,000 ({dy} $), lowest retail observation", thr, memory_points(dy, cpi), {}),
                ("GiB of DRAM per $1,000 (nominal $)", thr, memory_points(None, cpi), {})]
    raise ValueError(metric)


def score_all(cpi: dict[int, float]) -> tuple[list[dict], list[dict]]:
    main, sens = [], []
    for p in load_csv("predictions.csv"):
        if not p["metric"]:
            main.append({"id": p["id"], "author": p["author"], "scored": p["scored"], "verdict": "not scored",
                         "reading": "", "required": None, "deadline": p["deadline"], "note": p["note"]})
            continue
        for i, (name, req, pts, extra) in enumerate(variants(p, cpi)):
            extra = dict(extra)
            deadline = extra.pop("deadline", int(p["deadline"]))
            e = evaluate(req, deadline, pts, **extra)
            lenient = evaluate(req, deadline, pts, grace=LENIENT_YEARS, **extra)["verdict"]
            unit = "MIPS per $1,000 of 1997" if p["metric"] == "moravec_mips" else p["unit"]
            row = {"id": p["id"], "author": p["author"], "scored": p["scored"], "reading": name,
                   "required": req, "unit": unit, "deadline": deadline, **e,
                   "verdict_with_2y_grace": lenient}
            if i == 0:
                main.append(row)
            sens.append(dict(row))
    return main, sens


def tally(main: list[dict], include: tuple[str, ...] = ("yes",)) -> dict:
    """Count main-reading verdicts; include=("yes", "variant") counts every due passage separately."""
    counts = {"met": 0, "met early": 0, "met late": 0, "not met": 0}
    for r in main:
        if r["scored"] in include and r["verdict"] in counts:
            counts[r["verdict"]] += 1
    return counts


# ---------------------------------------------------------------------------
# Trends
# ---------------------------------------------------------------------------

def running_best(points: list[Point]) -> list[Point]:
    out, best = [], None
    for p in points:
        if best is None or p.value > best.value:
            best = p
            out.append(p)
    return out


def year_end_best(points: list[Point], y0: int, y1: int) -> list[Point]:
    """One point per year: the best value available at the end of that year."""
    out = []
    for y in range(y0, y1 + 1):
        b = best_by(points, end_of(y))
        if b:
            out.append(Point(end_of(y), b.value, b.label, str(y)))
    return out


def fit_decade_time(points: list[Point]) -> float:
    """Least-squares slope of log10(value) on time; years per factor of ten."""
    n = len(points)
    mt = sum(p.t for p in points) / n
    mv = sum(math.log10(p.value) for p in points) / n
    num = sum((p.t - mt) * (math.log10(p.value) - mv) for p in points)
    den = sum((p.t - mt) ** 2 for p in points)
    return den / num


def endpoint_decade_time(a: Point, b: Point) -> float:
    return (b.t - a.t) / math.log10(b.value / a.value)


def trends(cpi: dict[int, float]) -> list[dict]:
    rows = []

    def add(name, value, basis, note=""):
        rows.append({"series": name, "years_per_10x": round(value, 2), "basis": basis, "note": note})

    fp32 = gpu_points("fp32", 2025, cpi)
    ye = year_end_best(fp32, 2008, 2025)
    add("Consumer graphics cards, peak FP32 per $ (2025 $), best at each year end 2008-2025", fit_decade_time(ye),
        f"least squares over {len(ye)} year-end values",
        "sample not exhaustive: a missing card could move the frontier either way")
    rb = running_best(fp32)
    add("Consumer graphics cards, peak FP32 per $ (2025 $), record-setting cards", fit_decade_time(rb),
        f"least squares over {len(rb)} record-setting cards, {rb[0].date} to {rb[-1].date}")
    start, end = best_by(fp32, end_of(2008)), best_by(fp32, end_of(2025))
    add("Consumer graphics cards, peak FP32 per $ (2025 $), best of 2008 to best of 2025",
        endpoint_decade_time(start, end), f"{start.label} -> {end.label}")
    top = top500_points("rmax_flops")
    add("TOP500 No. 1, Rmax, every list", fit_decade_time(top), f"least squares, {len(top)} lists, {top[0].date} to {top[-1].date}")
    mor = [p for p in running_best(moravec_points(cpi)) if 1990 <= p.t < 1998]
    add("Moravec's own table, MIPS per 1997 $, record-setting machines 1990-1997", fit_decade_time(mor),
        f"{len(mor)} machines", "the 1998 paper: 'computer performance in the late 1990s seems to be doubling every 12 months'")
    # Kurzweil's 2009 waypoint (1999 dollars) and 2023 date (2001 dollars), both put into 2001 dollars
    w2009 = 1e12 * cpi[1999] / cpi[2001]   # $1,000 of 2001 is worth less than $1,000 of 1999 in 1999 dollars
    add("Needed by Kurzweil's $1,000 dates: 1e12 by 2009 (K99a) to 2e16 by 2023 (K01b), in 2001 $",
        (2023 - 2009) / math.log10(2e16 / w2009), "both thresholds per $1,000 of 2001", "what the forecasts needed")
    add("Assumed by Moravec 1998: doubling every 12 months", math.log(10, 2), "'doubling every 12 months'", "what the forecast assumed")
    return rows


# ---------------------------------------------------------------------------
# Figures (hand-written SVG, log-scale y)
# ---------------------------------------------------------------------------

def svg_chart(path: Path, title: str, ylabel: str, ymin: float, ymax: float, x0: float, x1: float,
              lines: list[tuple[str, list[Point], str, str]], marks: list[tuple[str, list[Point], str, str]],
              hlines: tuple[tuple[float, str], ...] = ()) -> None:
    W, H, L, R, T, B = 760, 480, 78, 20, 40, 110
    pw, ph = W - L - R, H - T - B
    lo, hi = math.log10(ymin), math.log10(ymax)

    def X(t):
        return L + (t - x0) / (x1 - x0) * pw

    def Y(v):
        return T + (hi - math.log10(v)) / (hi - lo) * ph

    e = html.escape
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="{e(title)}" font-family="system-ui, sans-serif" font-size="12">',
         '<style>.ax{stroke:#1f2937;stroke-opacity:.45}.gr{stroke:#1f2937;stroke-opacity:.12}text{fill:#1f2937}</style>',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{L}" y="22" font-size="14" font-weight="600">{e(title)}</text>']
    for k in range(math.ceil(lo), math.floor(hi) + 1):
        y = Y(10 ** k)
        s.append(f'<line class="gr" x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}"/>')
        s.append(f'<text x="{L - 6}" y="{y + 4:.1f}" text-anchor="end">10<tspan dy="-6" font-size="9">{k}</tspan></text>')
    step = 5 if x1 - x0 <= 45 else 10
    for yr in range(math.ceil(x0 / step) * step, int(x1) + 1, step):
        x = X(yr)
        s.append(f'<line class="gr" x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{T + ph}"/>')
        s.append(f'<text x="{x:.1f}" y="{T + ph + 16}" text-anchor="middle">{yr}</text>')
    if x0 <= AS_OF <= x1:
        s.append(f'<line class="ax" x1="{X(AS_OF):.1f}" x2="{X(AS_OF):.1f}" y1="{T}" y2="{T + ph}" stroke-dasharray="2 3"/>')
        s.append(f'<text x="{X(AS_OF) - 3:.1f}" y="{T + 12}" font-size="10" text-anchor="end">Dec 2026</text>')
    s.append(f'<text transform="translate(16,{T + ph / 2}) rotate(-90)" text-anchor="middle">{e(ylabel)}</text>')
    for v, label in hlines:
        y = Y(v)
        s.append(f'<line class="ax" x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke-dasharray="6 4"/>')
        s.append(f'<text x="{L + 4}" y="{y - 4:.1f}" font-size="11">{e(label)}</text>')
    legend = []
    for name, pts, color, dash in lines:
        xy = [p for p in pts if x0 <= p.t <= x1 and ymin <= p.value <= ymax]
        if not xy:
            continue
        if len(xy) > 1:
            d = " ".join(f"{'M' if i == 0 else 'L'}{X(p.t):.1f},{Y(p.value):.1f}" for i, p in enumerate(xy))
            s.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="{dash}"/>')
        for p in xy:
            s.append(f'<circle cx="{X(p.t):.1f}" cy="{Y(p.value):.1f}" r="3" fill="{color}"><title>{e(p.label)}</title></circle>')
        legend.append((name, color, "line", dash))
    for name, pts, color, shape in marks:
        placed: list[tuple[float, float]] = []
        shown = [p for p in pts if x0 <= p.t <= x1 and ymin <= p.value <= ymax]
        for p in shown:
            cx, cy = X(p.t), Y(p.value)
            # label to the left if another marker sits just to the right at about the same height
            left = any(0 < X(q.t) - cx < 45 and abs(Y(q.value) - cy) < 12 for q in shown)
            ty = cy + 4
            while any(abs(px - cx) < 40 and abs(py - ty) < 11 for px, py in placed):
                ty += 12  # keep labels of nearby forecasts apart
            placed.append((cx, ty))
            s.append(f'<rect x="{cx - 5:.1f}" y="{cy - 5:.1f}" width="10" height="10" fill="none" stroke="{color}" stroke-width="2"><title>{e(p.label)}</title></rect>')
            tx, anchor = (cx - 8, "end") if left else (cx + 8, "start")
            s.append(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="10" text-anchor="{anchor}">{e(p.label.split(":")[0])}</text>')
        legend.append((name, color, shape, ""))
    s.append(f'<rect class="ax" x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none"/>')
    lx, ly = L, T + ph + 38
    for i, (name, color, kind, dash) in enumerate(legend):
        x = lx + (i % 2) * (pw / 2)
        y = ly + (i // 2) * 17
        if kind == "line":
            s.append(f'<line x1="{x:.1f}" x2="{x + 22:.1f}" y1="{y - 4}" y2="{y - 4}" stroke="{color}" stroke-width="2" stroke-dasharray="{dash}"/>')
        else:
            s.append(f'<rect x="{x + 6:.1f}" y="{y - 9}" width="10" height="10" fill="none" stroke="{color}" stroke-width="2"/>')
        s.append(f'<text x="{x + 28:.1f}" y="{y}">{e(name)}</text>')
    s.append("</svg>")
    path.write_text("\n".join(s) + "\n", encoding="utf-8")


def figures(cpi: dict[int, float]) -> None:
    preds = {p["id"]: p for p in load_csv("predictions.csv")}
    basis = 2005

    def mark(ids, rebase=True):
        """Forecast thresholds at their dates; per-$1,000 thresholds re-expressed in `basis` dollars."""
        out = []
        for i in ids:
            p = preds[i]
            v = float(p["threshold"])
            if rebase and p["dollar_year"]:
                v *= cpi[int(p["dollar_year"])] / cpi[basis]
            out.append(Point(int(p["deadline"]) + 0.5, v, f'{i}: {p["quote"][:60]}', p["deadline"]))
        return out

    svg_chart(RESULTS / "fig-per-1000-dollars.svg",
              "What $1,000 of graphics card buys, against the '$1,000 brain' forecasts",
              f"peak FLOP/s per $1,000 ({basis} dollars)", 1e11, 1e18, 2006, 2036,
              [("best card to date, FP32", running_best(gpu_points("fp32", basis, cpi)), "#2563eb", ""),
               ("best card to date, 16-bit matrix", running_best(gpu_points("fp16m", basis, cpi)), "#059669", "5 3"),
               ("best card to date, FP4/FP8 with sparsity", running_best(gpu_points("lowfp", basis, cpi)), "#9333ea", "2 3")],
              [("forecast (threshold at its date)", mark(["K99a", "K99c", "K00", "K01b", "K05d", "M98b", "K05e"]), "#dc2626", "square")])
    svg_chart(RESULTS / "fig-top-machine.svg",
              "The world's fastest computer against the supercomputer forecasts",
              "FLOP/s (TOP500 No. 1)", 1e12, 1e19, 1996, 2028,
              [("TOP500 No. 1, Rmax (Linpack)", top500_points("rmax_flops"), "#2563eb", ""),
               ("TOP500 No. 1, its Rpeak", top500_points("rpeak_flops"), "#64748b", "5 3")],
              [("forecast (threshold at its date)", mark(["M98a", "B98a", "B98b", "K99b", "K01a", "K05a"], rebase=False), "#dc2626", "square")])
    pred = preds["M78a"]
    need = float(pred["threshold"]) / (deflate(float(pred["budget_usd"]), int(pred["dollar_year"]), 1997, cpi) / 1000)
    mor = [p for p in moravec_points(cpi) if p.t >= 1960]
    svg_chart(RESULTS / "fig-moravec-1978.svg",
              "Moravec's 1979 forecast in his own price-performance figures",
              "MIPS per $1,000 (1997 dollars)", 1e-5, 1e4, 1960, 2001,
              [("best to date (Moravec's 1998 table, his 1999 iBook)", running_best(mor), "#2563eb", "")],
              [("forecast M78a (by 1989)", [Point(int(pred["deadline"]) + 0.5, need, "M78a: $1 million buys a million PDP-10s", pred["deadline"])], "#dc2626", "square")],
              ((need, f"needed: {need:.0f} MIPS per $1,000"),))


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def fmt(v):
    if isinstance(v, float):
        return f"{v:.4g}"
    return "" if v is None else v


def write_csv(path: Path, rows: list[dict]) -> None:
    keys: list[str] = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: fmt(r.get(k)) for k in keys})


def frontier_table(cpi: dict[int, float]) -> list[dict]:
    """Best card per $1,000 (2005 dollars, launch prices) available at fixed dates."""
    rows = []
    for year in (2009, 2019, 2020, 2023, 2025):
        row = {"as_of": f"end of {year}"}
        for prec in GPU_COLUMNS:
            b = best_by(gpu_points(prec, 2005, cpi), end_of(year))
            row[f"{prec}_per_1000_usd2005"] = b.value if b else None
            row[f"{prec}_card"] = b.label if b else ""
        rows.append(row)
    return rows


def summary_lines(main: list[dict], counts: dict, trend_rows: list[dict]) -> list[str]:
    out = [f"Q-029 scorecard, status as of {AS_OF_DATE}", ""]
    for r in main:
        if r["verdict"] == "not scored":
            out.append(f'{r["id"]:6s} not scored: {r["note"]}')
            continue
        extra = ""
        if r["verdict"] == "met late":
            extra = f', first reached {r["first_reached"]} ({r["years_late"]} y late) by {r["first_reached_label"]}'
            if r["gap_note"]:
                extra += f' [{r["gap_note"]}]'
        if r["verdict"] == "met" and r["first_crossing_in_window"]:
            extra += f', first crossing in window: {r["first_crossing_in_window"]} ({r["first_reached"]})'
        if r["ratio_at_deadline"] is not None:
            extra += f', at deadline {r["ratio_at_deadline"]:.3g} x required ({r["best_at_deadline_label"]})'
        extra += f', best to date {r["ratio_best_to_date"]:.3g} x ({r["best_to_date_label"]})'
        if r["latest_observation_label"] != r["best_to_date_label"]:
            extra += f', latest observation {r["ratio_latest_observation"]:.3g} x ({r["latest_observation_label"]})'
        if r["verdict"] == "not yet due" and r["first_reached"]:
            extra += f', already reached {r["first_reached"]} ({r["first_reached_label"]})'
        tag = "" if r["scored"] == "yes" else f' ({r["scored"]})'
        out.append(f'{r["id"]:6s} {r["verdict"]:12s}{tag} [{r["reading"]}] need {r["required"]:.4g} by {r["deadline"]}{extra}; with 2-year grace: {r["verdict_with_2y_grace"]}')
    out += ["", f"Tally of scored forecasts (main reading): {counts}",
            f"Every due passage counted separately (scored + variants): {tally(main, ('yes', 'variant'))}", ""]
    for t in trend_rows:
        out.append(f'{t["series"]}: {t["years_per_10x"]} years per 10x ({t["basis"]})')
    return out


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    cpi = cpi_table()
    main_rows, sens_rows = score_all(cpi)
    counts = tally(main_rows)
    trend_rows = trends(cpi)
    write_csv(RESULTS / "scorecard.csv", main_rows)
    write_csv(RESULTS / "sensitivity.csv", sens_rows)
    every = tally(main_rows, ("yes", "variant"))
    write_csv(RESULTS / "tally.csv", [{"verdict": k, "count": v, "count_every_due_passage_including_variants": every[k]}
                                      for k, v in counts.items()])
    write_csv(RESULTS / "trends.csv", trend_rows)
    write_csv(RESULTS / "frontier-per-1000-dollars.csv", frontier_table(cpi))
    figures(cpi)
    lines = summary_lines(main_rows, counts, trend_rows)
    (RESULTS / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

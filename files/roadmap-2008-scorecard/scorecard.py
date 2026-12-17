"""Q-027: score the dated hardware forecasts of the 2008 Whole Brain Emulation Roadmap.

Sandberg & Bostrom (2008), Tables 8-9 and Appendix B, against what happened 2008-2026.

Usage:  python3 scorecard.py            # writes results/*.csv, results/*.svg, prints a summary
Tests:  python3 -m unittest test_scorecard

Standard library only. All inputs are in data/ (see data/README_sources.md).
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RESULTS = HERE / "results"

AS_OF = 2026.99  # December 2026

# ---------------------------------------------------------------------------
# 1. The roadmap's own arithmetic (Appendix B, pp. 94-95; Tables 8-9, pp. 79-80)
# ---------------------------------------------------------------------------

COMMODITY_A = 2.33        # MFLOPS/$ in 2007 (p. 94)
COMMODITY_EXP = 0.88      # FLOPS ~ MIPS^0.88 (p. 94 formula)
COMMODITY_D_MIPS = 5.6    # decade time of MIPS/$ (p. 94)
SUPER_D = 3.7             # decade time of supercomputer FLOPS/$ (p. 95)
SUPER_BASE_APPENDIX = 10.26   # MFLOPS/$ in 2008: "1.026 petaflops / $100 million" (p. 95)
SUPER_BASE_TABLE = 1026.0     # MFLOPS/$ in 2008 that reproduces Table 9 (our finding)
MEM_A, MEM_B = -421.007761, 0.210427   # Figure 32: MB/$ = 10^(A + B*year) (p. 95)
NO500_A, NO500_D = 8.996e6, 3.92       # [FLOPS] = 8.996e6 * 10^((t-2008)/3.92) (p. 95); numerically MFLOPS
MANHATTAN_SHIFT = {"memory": 14.4, "commodity": 19.1, "super": 11.1}

# Table 9 (p. 80): CPU demand -> (commodity year, supercomputer year)
TABLE9 = [
    (1e15, 2023, 2008), (1e18, 2042, 2019), (1e22, 2068, 2033), (1e25, 2087, 2044),
    (1e26, 2093, 2048), (1e27, 2100, 2052), (1e30, 2119, 2063), (1e43, 2201, 2111),
]
# Table 8 (p. 79-80): memory demand in TB ("Tb" in the table header) -> year ("Present" = 2008)
TABLE8 = [(3e-5, 2008), (50, 2008), (8000, 2019), (1e4, 2019), (1e6, 2029), (1e7, 2034),
          (1e8, 2038), (1e9, 2043), (3.1e14, 2069)]


def commodity_year(flops: float, budget: float = 1e6) -> float:
    """Year when `budget` 2007 dollars buy `flops` FLOP/s on the commodity trend (p. 94 formula)."""
    mflops_per_dollar = flops / budget / 1e6
    return 2007 + (COMMODITY_D_MIPS / COMMODITY_EXP) * math.log10(mflops_per_dollar / COMMODITY_A)


def super_year(flops: float, budget: float = 1e6, base: float = SUPER_BASE_APPENDIX) -> float:
    """Year when `budget` dollars buy `flops` on the supercomputer price-performance trend (p. 95)."""
    mflops_per_dollar = flops / budget / 1e6
    return 2008 + SUPER_D * math.log10(mflops_per_dollar / base)


def memory_year(tb: float, budget: float = 1e6) -> float:
    """Year when `budget` dollars buy `tb` terabytes of RAM on the Figure 32 fit (MB/$)."""
    mb_per_dollar = tb * 1e6 / budget
    return (math.log10(mb_per_dollar) - MEM_A) / MEM_B


def table_year(y: float) -> int:
    """The tables report the calendar year in which the threshold is crossed (floor); 'Present' = 2008."""
    return max(2008, math.floor(y))


def reproduce_tables() -> list[dict]:
    rows = []
    for flops, com, sup in TABLE9:
        rows.append({
            "table": "9", "demand": f"{flops:g} FLOP/s",
            "printed_commodity": com, "recomputed_commodity": table_year(commodity_year(flops)),
            "recomputed_commodity_decimal": commodity_year(flops),
            "printed_super": sup,
            "recomputed_super_appendix_base_10.26": table_year(super_year(flops, base=SUPER_BASE_APPENDIX)),
            "recomputed_super_base_1026": table_year(super_year(flops, base=SUPER_BASE_TABLE)),
            "recomputed_super_base_1026_decimal": super_year(flops, base=SUPER_BASE_TABLE),
            "absolute_no1_reading_decimal": 2008 + SUPER_D * math.log10(flops / 1.026e15),
        })
    for tb, yr in TABLE8:
        rows.append({
            "table": "8", "demand": f"{tb:g} TB", "printed_memory": yr,
            "recomputed_memory": table_year(memory_year(tb)),
            "recomputed_memory_decimal": memory_year(tb),
        })
    return rows


# ---------------------------------------------------------------------------
# 2. Data loading and deflation
# ---------------------------------------------------------------------------

def load_csv(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cpi_table() -> dict[int, float]:
    return {int(r["year"]): float(r["cpi_u"]) for r in load_csv("cpi_u.csv")}


def to_dollars_of(amount: float, year: int, target_year: int, cpi: dict[int, float]) -> float:
    """Convert `amount` dollars of `year` into dollars of `target_year` with CPI-U."""
    return amount * cpi[target_year] / cpi[year]


def when(t: float) -> str:
    """Decimal year -> 'YYYY-MM'."""
    year = math.floor(t)
    return f"{year}-{min(12, math.floor((t - year) * 12) + 1):02d}"


def decimal_date(s: str) -> float:
    """'2019-06' or '2019-06-20' -> 2019.458 (middle of the month)."""
    parts = s.split("-")
    year, month = int(parts[0]), int(parts[1]) if len(parts) > 1 else 7
    return year + (month - 0.5) / 12


@dataclass
class Point:
    t: float          # decimal year
    value: float      # quantity per 1 USD of the stated basis, or absolute
    label: str


def supercomputer_points(basis_year: int | None, cpi: dict[int, float]) -> list[Point]:
    """FP64 HPL FLOP/s per dollar of whole priced systems. basis_year None = nominal dollars."""
    pts = []
    for r in load_csv("observations.csv"):
        if r["series"] != "supercomputer_priced":
            continue
        cost = float(r["cost_usd"])
        if basis_year is not None:
            cost = to_dollars_of(cost, int(r["cost_year"]), basis_year, cpi)
        pts.append(Point(decimal_date(r["date"]), float(r["value"]) / cost, r["system"]))
    return sorted(pts, key=lambda p: p.t)


def top500_points(series: str) -> list[Point]:
    return sorted((Point(decimal_date(r["date"]), float(r["value"]), r["system"] or "#500")
                   for r in load_csv("observations.csv") if r["series"] == series), key=lambda p: p.t)


def gpu_running_best(column: str, basis_year: int | None, cpi: dict[int, float]) -> list[Point]:
    """Best FLOP/s per dollar (chip price only) among chips released up to each release date.

    Sample: Epoch AI's priced rows plus two cards the independent check found missing
    (data/supplementary_gpus.csv). It is a sample, not a census: 'best' means best in this sample.
    Rows of type TPU are excluded for price comparability: there is no public list price per chip,
    and Epoch's prices for them are cost estimates. All other rows with a price and a value are used
    as given (some Epoch prices are themselves estimates or reported ranges).
    """
    pts, best = [], 0.0
    rows = sorted(load_csv("epoch_ml_hardware_priced.csv") + load_csv("supplementary_gpus.csv"),
                  key=lambda r: r["release_date"])
    for r in rows:
        if not r[column] or r["type"] == "TPU":
            continue
        price = float(r["release_price_usd"])
        year = int(r["release_date"][:4])
        if basis_year is not None:
            price = to_dollars_of(price, min(year, max(cpi)), basis_year, cpi)
        v = float(r[column]) / price
        if v > best:
            best = v
            pts.append(Point(decimal_date(r["release_date"]), v, r["name"]))
    return pts


def memory_points(basis_year: int, cpi: dict[int, float], column: str = "memory_usd2020_per_tb") -> list[Point]:
    """TB per dollar (basis_year dollars). OWID series is the cheapest price recorded up to each year."""
    pts = []
    for r in load_csv("owid_memory_storage_2000_2023.csv"):
        if not r[column]:
            continue
        usd_per_tb = to_dollars_of(float(r[column]), 2020, basis_year, cpi)
        pts.append(Point(int(r["year"]) + 0.5, 1 / usd_per_tb, r["year"]))
    return pts


def dram_2026_points(basis_year: int, cpi: dict[int, float]) -> list[Point]:
    pts = []
    for r in load_csv("observations.csv"):
        if r["series"] != "dram_price":
            continue
        usd_per_tb = to_dollars_of(float(r["value"]) * 1000, int(r["cost_year"]), basis_year, cpi)
        pts.append(Point(decimal_date(r["date"]), 1 / usd_per_tb, r["system"]))
    return pts


# ---------------------------------------------------------------------------
# 3. Scoring
# ---------------------------------------------------------------------------

def fit_decade_time(points: list[Point], t0: float = -math.inf, t1: float = math.inf) -> float:
    """Least-squares slope of log10(value) on time; returns years per factor of ten."""
    xs = [p.t for p in points if t0 <= p.t <= t1]
    ys = [math.log10(p.value) for p in points if t0 <= p.t <= t1]
    n = len(xs)
    if n < 2:
        raise ValueError("need at least two points")
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return 1 / slope


def endpoint_decade_time(a: Point, b: Point) -> float:
    return (b.t - a.t) / math.log10(b.value / a.value)


def best_by(points: list[Point], t: float) -> Point | None:
    """Best value among points dated at or before t (running maximum)."""
    cands = [p for p in points if p.t <= t]
    return max(cands, key=lambda p: p.value) if cands else None


def first_reaching(points: list[Point], required: float) -> Point | None:
    for p in sorted(points, key=lambda p: p.t):
        if p.value >= required:
            return p
    return None


def deadline_cutoff(deadline: float) -> float:
    """A printed table year Y means 'during Y': cutoff is the end of Y. A derived decimal date
    (table year minus the $1 billion shift, e.g. 2033 - 11.1 = 2021.9) is used as stated."""
    return deadline + 0.999 if float(deadline).is_integer() else deadline


def evaluate(required_per_dollar: float, deadline: float, points: list[Point]) -> dict:
    """Score one dated forecast 'per-dollar quantity >= required by deadline' against a series."""
    at_deadline = best_by(points, deadline_cutoff(deadline)) if deadline <= AS_OF else None
    now = best_by(points, AS_OF)
    first = first_reaching(points, required_per_dollar)
    if deadline > AS_OF:
        verdict = "not yet due"
    elif at_deadline is not None and at_deadline.value >= required_per_dollar:
        verdict = "met"
    elif first is not None:
        verdict = "met late"
    else:
        verdict = "not met"
    return {
        "verdict": verdict,
        "best_at_deadline": at_deadline.value if at_deadline else None,
        "best_at_deadline_label": at_deadline.label if at_deadline else "",
        "ratio_at_deadline": (at_deadline.value / required_per_dollar) if at_deadline else None,
        "first_reached": when(first.t) if first else None,
        "first_reached_label": first.label if first else "",
        "best_now": now.value if now else None,
        "best_now_label": now.label if now else "",
        "ratio_now": (now.value / required_per_dollar) if now else None,
    }


def nominal_memory_points(cpi: dict[int, float]) -> list[Point]:
    """TB per nominal dollar of each year (OWID constant-2020 prices converted to that year's dollars)."""
    return [Point(p.t, p.value * cpi[2020] / cpi[int(p.t)], p.label) for p in memory_points(2020, cpi) if int(p.t) in cpi]


def is_super_column(pred: dict) -> bool:
    return "supercomputer" in pred["source_location"] or pred["id"] == "P10"


def series_for(pred: dict, cpi: dict[int, float], nominal: bool = False) -> list[tuple[str, list[Point]]]:
    """Which observed series score which forecast. The first series is the primary one."""
    if pred["quantity"] == "memory":
        if nominal:
            return [("RAM, cheapest price recorded (OWID/McCallum), nominal USD", nominal_memory_points(cpi))]
        return [
            ("RAM, cheapest price recorded (OWID/McCallum), 2007 USD", memory_points(2007, cpi)),
            ("RAM, Dec 2026 market prices, 2007 USD", dram_2026_points(2007, cpi)),
        ]
    basis = None if nominal else (2008 if is_super_column(pred) else 2007)
    label = "nominal USD" if nominal else f"{basis} USD"
    out = [
        (f"Whole supercomputers, FP64 HPL per contract price, {label}", supercomputer_points(basis, cpi)),
        (f"GPU chips only, FP64 peak per price (sample; optimistic), {label}",
         gpu_running_best("fp64_flops", basis, cpi)),
    ]
    if is_super_column(pred) and not nominal and float(pred["budget_usd"]) == 1e6:
        # Alternative reading (p. 94: 'use top supercomputer performance directly'): the column
        # tracks the No. 1 machine, whatever it cost. Expressed per dollar of the stated budget.
        # Not applied to the $1 billion rows: a reading without a budget has no budget shift.
        budget = float(pred["budget_usd"])
        out.append(("Alternative reading: TOP500 No. 1 machine at any price (HPL)",
                    [Point(p.t, p.value / budget, p.label) for p in top500_points("top500_no1")]))
    return out


def score_predictions(cpi: dict[int, float], nominal: bool = False) -> list[dict]:
    out = []
    for p in load_csv("predictions.csv"):
        if p["kind"] != "dated":
            continue
        required = float(p["threshold"]) / float(p["budget_usd"])  # FLOP/s or TB per dollar
        deadline = float(p["predicted_year"])
        for name, pts in series_for(p, cpi, nominal):
            if not pts:
                continue
            if name.startswith("RAM, Dec 2026") and deadline < 2026:
                # the 2026 spot/retail prices only speak to the 2026 state, not to the deadline
                e = evaluate(required, deadline, pts)
                e.update(verdict="2026 snapshot", best_at_deadline=None, ratio_at_deadline=None,
                         best_at_deadline_label="", first_reached=None, first_reached_label="")
            else:
                e = evaluate(required, deadline, pts)
            unit = "TB per USD" if p["quantity"] == "memory" else "FLOP/s per USD"
            out.append({"id": p["id"], "forecast": describe(p), "deadline": p["predicted_year"],
                        "series": name, "required_per_dollar": required, "unit": unit, **e})
    return out


def tally(scores: list[dict]) -> dict:
    """Verdicts on the primary series (first series listed for each forecast) for forecasts due by now."""
    seen, counts = set(), {"met": 0, "met late": 0, "not met": 0}
    for s in scores:
        if s["id"] in seen:
            continue
        seen.add(s["id"])
        if s["verdict"] in counts:
            counts[s["verdict"]] += 1
    return counts


def describe(p: dict) -> str:
    budget = "$1 million" if float(p["budget_usd"]) == 1e6 else "$1 billion"
    thr = float(p["threshold"])
    if p["quantity"] == "compute":
        what = f"{thr:.0e} FLOP/s".replace("e+", "e")
    else:
        what = f"{thr:,.0f} TB of RAM" if thr >= 1 else f"{thr:g} TB of RAM"
    return f"{budget} buys {what} by {p['predicted_year']}"


def trends(cpi: dict[int, float]) -> list[dict]:
    """Observed decade times next to the roadmap's."""
    rows = []

    def add(name, predicted, pts, t0=2008, t1=AS_OF, note=""):
        sel = [p for p in pts if t0 <= p.t <= t1]
        rows.append({
            "quantity": name, "roadmap_decade_time": predicted,
            "observed_decade_time_fit": round(fit_decade_time(sel), 2),
            "observed_decade_time_endpoints": round(endpoint_decade_time(sel[0], sel[-1]), 2),
            "first": f"{sel[0].label} ({sel[0].t:.1f})", "last": f"{sel[-1].label} ({sel[-1].t:.1f})",
            "n_points": len(sel), "note": note,
        })

    def first_runs(pts):  # one point per system: drop later re-measurements of the same machine
        return [p for p in pts if "(" not in p.label]

    add("Supercomputer FLOP/s per dollar (whole systems, 2008 USD)", 3.7, first_runs(supercomputer_points(2008, cpi)),
        note="4 priced flagship systems, first priced observation of each in the sample; contract prices deflated by CPI-U from the contract year")
    add("Supercomputer FLOP/s per dollar (whole systems, nominal USD)", 3.7, first_runs(supercomputer_points(None, cpi)),
        note="4 systems")
    add("TOP500 No. 1, HPL FLOP/s", 3.7, top500_points("top500_no1"), note="roadmap: full TOP500 dataset 1993-2008")
    add("TOP500 No. 500, HPL FLOP/s", 3.92, top500_points("top500_no500"))
    add("GPU chips, best FP64 FLOP/s per launch-price dollar (2007 USD)", 6.36,
        gpu_running_best("fp64_flops", 2007, cpi), note="chip only; roadmap figure is for whole commodity computers")
    add("GPU chips, best FP32 FLOP/s per launch-price dollar (2007 USD)", 6.36,
        gpu_running_best("fp32_flops", 2007, cpi), note="chip only")
    add("RAM per dollar (2007 USD, cheapest recorded)", 4.8, memory_points(2007, cpi), t1=2023.9,
        note="OWID/McCallum to 2023; prices rose again in 2025-26 and are not in this series")
    add("Disk storage per dollar (2007 USD, cheapest recorded)", 3.5,
        memory_points(2007, cpi, "disk_usd2020_per_tb"), t1=2023.9, note="OWID/McCallum to 2023")
    return rows


def roadmap_equivalent_year(cpi: dict[int, float]) -> list[dict]:
    """In which year did the roadmap expect today's (best observed) value? Backward-looking lag."""
    rows = []
    sup = best_by(supercomputer_points(2008, cpi), AS_OF)
    assert sup is not None
    mflops = sup.value / 1e6
    rows.append({"measure": f"FP64 FLOP/s per 2008 dollar, whole system ({sup.label})",
                 "observed": f"{sup.value * 1e6:.3g} FLOP/s per $1M",
                 "roadmap_year_table9_super_column": round(2008 + SUPER_D * math.log10(mflops / SUPER_BASE_TABLE), 1),
                 "roadmap_year_appendix_formula": round(2008 + SUPER_D * math.log10(mflops / SUPER_BASE_APPENDIX), 1),
                 "observed_at": when(sup.t)})
    gpu = best_by(gpu_running_best("fp64_flops", 2007, cpi), AS_OF)
    assert gpu is not None
    rows.append({"measure": f"FP64 FLOP/s per 2007 dollar, chip only ({gpu.label})",
                 "observed": f"{gpu.value * 1e6:.3g} FLOP/s per $1M",
                 "roadmap_year_commodity_formula": round(commodity_year(gpu.value * 1e6), 1),
                 "observed_at": when(gpu.t)})
    for col, name in [("tensor_fp16_flops", "16-bit tensor"), ("fp8_flops", "8-bit")]:
        lp = best_by(gpu_running_best(col, None, cpi), AS_OF)
        assert lp is not None
        rows.append({"measure": f"{name} FLOP/s per nominal dollar, chip only ({lp.label}); context, not FP64",
                     "observed": f"{lp.value * 1e6:.3g} FLOP/s per $1M", "observed_at": when(lp.t)})
    mem23 = best_by(memory_points(2007, cpi), AS_OF)
    assert mem23 is not None
    rows.append({"measure": "RAM TB per 2007 dollar, cheapest recorded (2023)",
                 "observed": f"{mem23.value * 1e6:.3g} TB per $1M",
                 "roadmap_year_figure32_fit": round(memory_year(mem23.value * 1e6), 1),
                 "observed_at": str(int(mem23.t))})
    for p in dram_2026_points(2007, cpi):
        rows.append({"measure": f"RAM TB per 2007 dollar, {p.label}", "observed": f"{p.value * 1e6:.3g} TB per $1M",
                     "roadmap_year_figure32_fit": round(memory_year(p.value * 1e6), 1),
                     "observed_at": when(p.t)})
    return rows


def rerun_with_observed_rate(cpi: dict[int, float]) -> list[dict]:
    """The roadmap's own arithmetic, re-run with measured 2008-2024 inputs. Arithmetic, not a forecast."""
    pts = [p for p in supercomputer_points(2008, cpi) if "(" not in p.label]
    d = fit_decade_time(pts)
    last = pts[-1]
    out = []
    for flops, printed in [(1e18, 2019), (1e22, 2033)]:
        need = flops / 1e6
        out.append({"threshold": f"{flops:.0e} FLOP/s for $1M (2008 USD)", "printed_year": printed,
                    "observed_decade_time": round(d, 2), "anchor": f"{last.label} {last.t:.1f}",
                    "year_if_rate_continued": round(last.t + d * math.log10(need / last.value), 1)})
    return out


def versus_roadmap_lines(cpi: dict[int, float]) -> list[dict]:
    """Each observed system against the roadmap's lines at the same date (observed / expected)."""
    # Both formulas are calibrated on the June 2008 TOP500 list (Roadrunner; No. 500 = 9.0 TFLOP/s),
    # so their t = 2008 is taken to be the June 2008 list. Calendar-year origin shifts ratios by ~1.3x.
    origin = decimal_date("2008-06")
    out = []
    for pt in supercomputer_points(2008, cpi):
        mflops = pt.value / 1e6
        dt = pt.t - origin
        out.append({"observed": f"{pt.label} ({when(pt.t)}), FP64 HPL per 2008 dollar",
                    "observed_MFLOPS_per_dollar": mflops,
                    "vs_table9_super_column": mflops / (SUPER_BASE_TABLE * 10 ** (dt / SUPER_D)),
                    "vs_appendix_formula": mflops / (SUPER_BASE_APPENDIX * 10 ** (dt / SUPER_D)),
                    "vs_appendix_formula_calendar_origin": mflops / (SUPER_BASE_APPENDIX * 10 ** ((pt.t - 2008) / SUPER_D))})
    for pt in top500_points("top500_no500"):
        expected = NO500_A * 1e6 * 10 ** ((pt.t - origin) / NO500_D)  # formula read as MFLOPS
        out.append({"observed": f"TOP500 No. 500 ({when(pt.t)}), HPL FLOP/s", "observed_FLOPs": pt.value,
                    "vs_no500_formula": pt.value / expected})
    return out


def sensitivity_2019(cpi: dict[int, float]) -> list[dict]:
    """How far '$1M buys 1e18 FLOP/s by 2019' was missed under different readings of FLOP/s and dollars."""
    need = 1e18 / 1e6
    cases = [
        ("FP64 HPL, whole system, 2008 USD", supercomputer_points(2008, cpi)),
        ("FP64 HPL, whole system, nominal USD", supercomputer_points(None, cpi)),
        ("FP64 peak, GPU chip only, 2008 USD", gpu_running_best("fp64_flops", 2008, cpi)),
        ("FP32 peak, GPU chip only, 2008 USD", gpu_running_best("fp32_flops", 2008, cpi)),
        ("16-bit tensor peak, GPU chip only, 2008 USD", gpu_running_best("tensor_fp16_flops", 2008, cpi)),
        ("8-bit peak, chip only, 2008 USD", gpu_running_best("fp8_flops", 2008, cpi)),
    ]
    out = []
    for name, pts in cases:
        b19, now = best_by(pts, 2019.999), best_by(pts, AS_OF)
        out.append({
            "reading": name,
            "per_1M_end_2019": b19.value * 1e6 if b19 else None, "system_2019": b19.label if b19 else "none",
            "shortfall_factor_2019": need / b19.value if b19 else None,
            "per_1M_dec_2026": now.value * 1e6 if now else None, "system_2026": now.label if now else "none",
            "shortfall_factor_2026": need / now.value if now else None,
        })
    return out


# ---------------------------------------------------------------------------
# 4. Figures (hand-written SVG, log-scale y)
# ---------------------------------------------------------------------------

def svg_chart(path: Path, title: str, ylabel: str, ymin: float, ymax: float, x0: float, x1: float,
              lines: list[tuple[str, list[tuple[float, float]], str, str]],
              points: list[tuple[str, list[Point], str, str]], hlines: list[tuple[float, str]]) -> None:
    W, H, L, R, T, B = 760, 470, 78, 20, 40, 96
    pw, ph = W - L - R, H - T - B
    lo, hi = math.log10(ymin), math.log10(ymax)

    def X(t):
        return L + (t - x0) / (x1 - x0) * pw

    def Y(v):
        return T + (hi - math.log10(v)) / (hi - lo) * ph

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="{title}" font-family="system-ui, sans-serif" font-size="12">',
         '<style>.ax{stroke:#1f2937;stroke-opacity:.45}.gr{stroke:#1f2937;stroke-opacity:.12}'
         'text{fill:#1f2937}</style>',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{L}" y="22" font-size="14" font-weight="600">{title}</text>']
    for e in range(math.ceil(lo), math.floor(hi) + 1):
        y = Y(10 ** e)
        s.append(f'<line class="gr" x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}"/>')
        s.append(f'<text x="{L - 6}" y="{y + 4:.1f}" text-anchor="end">10<tspan dy="-6" font-size="9">{e}</tspan></text>')
    for yr in range(math.ceil(x0 / 5) * 5, int(x1) + 1, 5):
        x = X(yr)
        s.append(f'<line class="gr" x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{T + ph}"/>')
        s.append(f'<text x="{x:.1f}" y="{T + ph + 16}" text-anchor="middle">{yr}</text>')
    s.append(f'<line class="ax" x1="{X(AS_OF):.1f}" x2="{X(AS_OF):.1f}" y1="{T}" y2="{T + ph}" stroke-dasharray="2 3"/>')
    s.append(f'<text x="{X(AS_OF) + 3:.1f}" y="{T + 12}" font-size="10">Dec 2026</text>')
    s.append(f'<text transform="translate(16,{T + ph / 2}) rotate(-90)" text-anchor="middle">{ylabel}</text>')
    for v, label in hlines:
        y = Y(v)
        s.append(f'<line class="ax" x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke-dasharray="6 4"/>')
        s.append(f'<text x="{W - R - 4}" y="{y - 4:.1f}" text-anchor="end" font-size="11">{label}</text>')
    legend = []
    for name, xy, color, dash in lines:
        xy = [(t, v) for t, v in xy if x0 <= t <= x1 and ymin <= v <= ymax]
        if len(xy) < 2:
            continue
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(t):.1f},{Y(v):.1f}" for i, (t, v) in enumerate(xy))
        s.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="{dash}"/>')
        legend.append((name, color, "line", dash))
    for name, pts, color, shape in points:
        for p in pts:
            if not (x0 <= p.t <= x1 and ymin <= p.value <= ymax):
                continue
            cx, cy = X(p.t), Y(p.value)
            if shape == "square":
                s.append(f'<rect x="{cx - 4:.1f}" y="{cy - 4:.1f}" width="8" height="8" fill="{color}"><title>{p.label}</title></rect>')
            else:
                s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.5" fill="{color}"><title>{p.label}</title></circle>')
        legend.append((name, color, shape, ""))
    s.append(f'<rect class="ax" x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none"/>')
    lx, ly = L, T + ph + 36
    for i, (name, color, kind, dash) in enumerate(legend):
        x = lx + (i % 2) * (pw / 2)
        y = ly + (i // 2) * 17
        if kind == "line":
            s.append(f'<line x1="{x:.1f}" x2="{x + 22:.1f}" y1="{y - 4}" y2="{y - 4}" stroke="{color}" stroke-width="2" stroke-dasharray="{dash}"/>')
        elif kind == "square":
            s.append(f'<rect x="{x + 7:.1f}" y="{y - 8}" width="8" height="8" fill="{color}"/>')
        else:
            s.append(f'<circle cx="{x + 11:.1f}" cy="{y - 4}" r="3.5" fill="{color}"/>')
        s.append(f'<text x="{x + 28:.1f}" y="{y}">{name}</text>')
    s.append("</svg>")
    path.write_text("\n".join(s) + "\n", encoding="utf-8")


def figures(cpi: dict[int, float]) -> None:
    years = [2006 + i * 0.5 for i in range(0, 81)]
    per_m = 1e6
    svg_chart(
        RESULTS / "fig-compute-per-million.svg",
        "FP64 FLOP/s that $1 million buys: 2008 roadmap vs observed",
        "FLOP/s per $1 million (2007-08 dollars)", 1e12, 1e20, 2006, 2046,
        lines=[
            ("Roadmap Table 9, supercomputer column", [(t, SUPER_BASE_TABLE * 1e6 * 10 ** ((t - 2008) / SUPER_D) * per_m) for t in years], "#c2410c", ""),
            ("Roadmap Appendix B formula (10.26 MFLOPS/$)", [(t, SUPER_BASE_APPENDIX * 1e6 * 10 ** ((t - 2008) / SUPER_D) * per_m) for t in years], "#c2410c", "5 4"),
            ("Roadmap Table 9, commodity column", [(t, COMMODITY_A * 1e6 * 10 ** (COMMODITY_EXP * (t - 2007) / COMMODITY_D_MIPS) * per_m) for t in years], "#2563eb", "2 3"),
        ],
        points=[
            ("Whole supercomputers (HPL, contract price)", [Point(p.t, p.value * per_m, p.label) for p in supercomputer_points(2008, cpi)], "#c2410c", "square"),
            ("GPU chips, FP64, launch price (chip only)", [Point(p.t, p.value * per_m, p.label) for p in gpu_running_best("fp64_flops", 2007, cpi)], "#2563eb", "circle"),
        ],
        hlines=[(1e18, "10¹⁸ FLOP/s (spiking network, Table 9)")],
    )
    svg_chart(
        RESULTS / "fig-memory-per-million.svg",
        "Terabytes of RAM that $1 million buys: 2008 roadmap vs observed",
        "TB of RAM per $1 million (2007 dollars)", 10, 1e6, 2006, 2036,
        lines=[("Roadmap Figure 32 fit (Table 8 dates)", [(t, 10 ** (MEM_A + MEM_B * t)) for t in years], "#c2410c", "")],
        points=[
            ("Cheapest recorded RAM price (OWID/McCallum)", [Point(p.t, p.value * per_m, p.label) for p in memory_points(2007, cpi) if p.t >= 2006], "#2563eb", "circle"),
            ("December 2026 market prices", [Point(p.t, p.value * per_m, p.label) for p in dram_2026_points(2007, cpi)], "#7c3aed", "square"),
        ],
        hlines=[(8000, "8,000 TB (spiking network, Table 8)")],
    )


# ---------------------------------------------------------------------------

def fmt(k: str, v):
    if isinstance(v, float):
        if "decimal" in k:
            return f"{v:.3f}"
        return f"{v:.1f}" if ("year" in k or "decade" in k) else f"{v:.3g}"
    return v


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
            w.writerow({k: fmt(k, v) for k, v in r.items()})


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    cpi = cpi_table()
    repro = reproduce_tables()
    scores = score_predictions(cpi)
    tr = trends(cpi)
    eq = roadmap_equivalent_year(cpi)
    rerun = rerun_with_observed_rate(cpi)
    sens = sensitivity_2019(cpi)
    vs = versus_roadmap_lines(cpi)
    write_csv(RESULTS / "table-reproduction.csv", repro)
    write_csv(RESULTS / "scorecard.csv", scores)
    nominal_scores = score_predictions(cpi, nominal=True)
    write_csv(RESULTS / "scorecard-nominal-dollars.csv", nominal_scores)
    tallies = [{"dollars": "2007/2008 USD (primary)", **tally(scores)},
               {"dollars": "nominal USD", **tally(nominal_scores)}]
    write_csv(RESULTS / "tally.csv", tallies)
    write_csv(RESULTS / "trends.csv", tr)
    write_csv(RESULTS / "roadmap-equivalent-year.csv", eq)
    write_csv(RESULTS / "rerun-with-observed-rate.csv", rerun)
    write_csv(RESULTS / "sensitivity-2019.csv", sens)
    write_csv(RESULTS / "versus-roadmap-lines.csv", vs)
    figures(cpi)
    for title, rows in [("Table reproduction", repro), ("Scorecard", scores), ("Tally", tallies), ("Trends", tr),
                        ("Roadmap-equivalent year", eq), ("Re-run with observed rate", rerun), ("Sensitivity of the 2019 forecast", sens),
                        ("Observed versus the roadmap's lines", vs)]:
        print(f"\n== {title} ==")
        for r in rows:
            print({k: fmt(k, v) for k, v in r.items()})


if __name__ == "__main__":
    main()

"""Q-094: published estimates of the machine cost of tracing a whole mouse brain, in one table.

Reads estimates.csv (each source's numbers as given, with page and quote), writes
mouse-tracing-compute.csv (the same rows plus converted columns) and prints the checks
in results_estimates.txt. Python 3.10+, standard library only.

Conversions follow RULE.md:
  W1  GPU-years or dollars only by each source's own assumptions (its GPU count, its rate);
      GPU generations are named, never converted. A common rate is a separate column,
      marked as our assumption, and is not used for the orders-of-magnitude wording.
  W3  The preprint's 21,000 and 4,400 are recomputed from the inputs printed in the
      preprint (crop size, voxel size, Table 1 times, 500 mm3, 365.25-day year); they
      "follow from published material" only if both agree within 10%.
"""

import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOURS_PER_YEAR = 365.25 * 24          # the preprint's year (Methods p. 17)
SECONDS_PER_YEAR = HOURS_PER_YEAR * 3600
COMMON_USD_PER_GPU_HOUR = 1.10        # OUR ASSUMPTION: the only per-GPU-hour rate any source names (R, A100, 2023)

# --- Inputs printed in the preprint (P) -------------------------------------------
P_CROP_VOXELS = 500                   # 500^3-voxel crops (Fig. 1, Methods)
P_VOXEL_NM = (18, 18, 24)             # effective voxel at tissue scale (p. 3)
P_BRAIN_MM3 = 500                     # "a mouse brain is taken as 500 mm3 (Wellcome, 2023)"
P_TABLE1_TEN_CROP_SECONDS = {         # Table 1, p. 9: total over ten test crops, one B200
    'full FFN, float32, 1 at a time': 12984,
    'fast FFN': 2688,
    'fine-tuned SegNeuron': 2281,
    '4-block student': 971,
}
P_PRINTED = {'per_mm3': {'full FFN, float32, 1 at a time': 42, 'fast FFN': 9,
                         'fine-tuned SegNeuron': 7, '4-block student': 3},
             'brain': {'full FFN, float32, 1 at a time': 21000, 'fast FFN': 4400}}

# --- Inputs printed in Sheridan et al. (S), Supplementary Table 5(A) ----------------
S_FFN_UM3_PER_GPU_SECOND = 0.07       # FFN, 1,000 (P100) workers
S_GPUS = 1000
S_PRINTED_YEARS = 226
S_BRAIN_MM3_ASSUMED = 500             # OUR ASSUMPTION: S does not state the volume it used

# --- Inputs printed by Rodriques (R) and Schubert et al. (C1) ------------------------
R_VOLUME_CM3 = 0.5
R_VOXEL_NM = 50
R_ROUNDS = 100
R_PRINTED_VOXELS = 4e17
C1_GIGAVOXELS_PER_GPU_HOUR = 4.4
R_USD_PER_A100_HOUR = 1.10
R_PRINTED_USD = 2e6


def crop_um3():
  x, y, z = (P_CROP_VOXELS * v / 1000 for v in P_VOXEL_NM)
  return x * y * z


def preprint_derivation():
  """GPU-years per mm3 and per brain from the preprint's own inputs."""
  crops_per_mm3 = 1e9 / crop_um3()
  out = {}
  for method, ten in P_TABLE1_TEN_CROP_SECONDS.items():
    per_crop = ten / 10
    per_mm3 = crops_per_mm3 * per_crop / SECONDS_PER_YEAR
    out[method] = {'s_per_crop': per_crop, 'gpu_years_per_mm3': per_mm3,
                   'gpu_years_brain': per_mm3 * P_BRAIN_MM3}
  return crops_per_mm3, out


def sheridan_reproduction():
  um3 = S_BRAIN_MM3_ASSUMED * 1e9
  gpu_years = um3 / S_FFN_UM3_PER_GPU_SECOND / SECONDS_PER_YEAR
  return gpu_years, gpu_years / S_GPUS


def rodriques_reproduction():
  one_pass = R_VOLUME_CM3 * 1e21 / R_VOXEL_NM ** 3     # 1 cm3 = 1e21 nm3
  out = {}
  for label, vox in (('one imaging pass', one_pass), ('all ~100 rounds', one_pass * R_ROUNDS)):
    hours = vox / (C1_GIGAVOXELS_PER_GPU_HOUR * 1e9)
    out[label] = {'voxels': vox, 'a100_hours': hours, 'usd': hours * R_USD_PER_A100_HOUR}
  return out


def within(x, target, tol=0.10):
  return abs(x - target) <= tol * target


def load():
  with open(HERE / 'estimates.csv', newline='') as f:
    return list(csv.DictReader(f))


def convert(rows):
  """Adds own-assumption GPU-years and dollars, and the common-rate columns (ours)."""
  by_id = {r['id']: r for r in rows}
  out = []
  for r in rows:
    lo, hi, unit = float(r['given_low']), float(r['given_high']), r['given_unit']
    gy = usd = None
    if unit == 'gpu_years':
      gy = (lo, hi)
    elif unit == 'gpu_count_x_years':
      g = float(r['gpus'])
      gy = (lo * g, hi * g)
    elif unit == 'usd':
      usd = (lo, hi)
      if r['own_usd_per_gpu_hour']:
        rate = float(r['own_usd_per_gpu_hour'])
        gy = (lo / rate / HOURS_PER_YEAR, hi / rate / HOURS_PER_YEAR)
    elif unit == 'factor_vs_W':
      w = by_id['W']
      usd = (float(w['given_low']) / hi, float(w['given_high']) / lo)
    elif unit == 'gpu_days_for_dataset':
      g = float(r['gpus'])
      gy = (lo * g / 365.25, hi * g / 365.25)
    row = dict(r)
    fmt = lambda v: '' if v is None else f'{v:.6g}'
    row['gpu_years_own_low'], row['gpu_years_own_high'] = (fmt(gy[0]), fmt(gy[1])) if gy else ('', '')
    row['usd_own_low'], row['usd_own_high'] = (fmt(usd[0]), fmt(usd[1])) if usd else ('', '')
    # OUR ASSUMPTION columns: one rate for every GPU generation.
    if gy and not usd:
      row['usd_at_common_rate_OUR_ASSUMPTION'] = f'{fmt(gy[0] * HOURS_PER_YEAR * COMMON_USD_PER_GPU_HOUR)}-{fmt(gy[1] * HOURS_PER_YEAR * COMMON_USD_PER_GPU_HOUR)}'
    else:
      row['usd_at_common_rate_OUR_ASSUMPTION'] = ''
    if usd and not gy:
      row['gpu_years_at_common_rate_OUR_ASSUMPTION'] = f'{fmt(usd[0] / COMMON_USD_PER_GPU_HOUR / HOURS_PER_YEAR)}-{fmt(usd[1] / COMMON_USD_PER_GPU_HOUR / HOURS_PER_YEAR)}'
    else:
      row['gpu_years_at_common_rate_OUR_ASSUMPTION'] = ''
    out.append(row)
  return out


def spread(rows, group):
  """Max/min over whole-brain rows whose in_N lists `group` (W1)."""
  col_lo, col_hi = {'gpu_years': ('gpu_years_own_low', 'gpu_years_own_high'),
                    'usd': ('usd_own_low', 'usd_own_high')}[group]
  vals = []
  for r in rows:
    if r['whole_brain'] == 'yes' and group in r['in_N'].split(';') and r[col_lo]:
      vals += [(float(r[col_lo]), r['id']), (float(r[col_hi]), r['id'])]
  lo, hi = min(vals), max(vals)
  ratio = hi[0] / lo[0]
  return lo, hi, ratio, math.floor(math.log10(ratio))


def write_csv(rows):
  cols = list(rows[0].keys())
  with open(HERE / 'mouse-tracing-compute.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)


def main():
  lines = []
  p = lines.append
  crops, d = preprint_derivation()
  p(f'P (preprint): crop = {crop_um3():.0f} um3; crops per mm3 = {crops:,.0f}; brain = {P_BRAIN_MM3} mm3; year = 365.25 d')
  for m, v in d.items():
    printed_mm3 = P_PRINTED['per_mm3'][m]
    line = (f'  {m:32s} {v["s_per_crop"]:7.1f} s/crop  {v["gpu_years_per_mm3"]:6.2f} GPU-y/mm3 (printed ~{printed_mm3})'
            f'  {v["gpu_years_brain"]:8,.0f} GPU-y/brain')
    if m in P_PRINTED['brain']:
      t = P_PRINTED['brain'][m]
      line += f' (printed ~{t:,}; {100 * (v["gpu_years_brain"] / t - 1):+.1f}%; within 10%: {within(v["gpu_years_brain"], t)})'
    p(line)
  fast = d['fast FFN']['gpu_years_brain']
  p(f'  fast FFN on 1,000 B200s: {fast / 1000:.2f} years (printed "about four years")')
  ok = all(within(d[m]['gpu_years_brain'], t) for m, t in P_PRINTED['brain'].items())
  p(f'  W3 verdict: {"follows from published material" if ok else "does not follow"}')
  gy, yrs = sheridan_reproduction()
  p(f'S: 500 mm3 (our assumption) / 0.07 um3 per GPU-s = {gy:,.0f} GPU-years = {yrs:.1f} years on 1,000 GPUs (printed ~226; {100 * (yrs / S_PRINTED_YEARS - 1):+.1f}%)')
  for label, v in rodriques_reproduction().items():
    p(f'R: {label}: {v["voxels"]:.1e} voxels / 4.4e9 per GPU-hour = {v["a100_hours"]:,.0f} A100-hours = ${v["usd"] / 1e6:,.1f}M at $1.10 (printed ~$2M; within 10%: {within(v["usd"], R_PRINTED_USD)})')
  rows = convert(load())
  write_csv(rows)
  p('Table (own assumptions; GPU generation as named):')
  for r in rows:
    p(f'  {r["id"]:8s} {r["gpu"][:34]:34s} GPU-years {r["gpu_years_own_low"] or "-":>9s}..{r["gpu_years_own_high"] or "-":<9s}'
      f' USD {r["usd_own_low"] or "-":>9s}..{r["usd_own_high"] or "-":<9s} whole brain: {r["whole_brain"]}')
  for g in ('gpu_years', 'usd'):
    lo, hi, ratio, n = spread(rows, g)
    p(f'Spread ({g}, whole brain, own assumptions): {lo[0]:,.4g} ({lo[1]}) .. {hi[0]:,.4g} ({hi[1]}); ratio {ratio:,.0f}; more than {n} orders of magnitude')
  p(f'Common-rate columns use ${COMMON_USD_PER_GPU_HOUR}/GPU-hour for every GPU generation: OUR ASSUMPTION, not used for the wording.')
  text = '\n'.join(lines) + '\n'
  print(text, end='')
  return text


if __name__ == '__main__':
  (HERE / 'results_estimates.txt').write_text(main())

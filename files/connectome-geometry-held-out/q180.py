#!/usr/bin/env python3
"""Out-of-sample checks of the connectome-versus-geometry comparison
(Torres-Hugas, Pessoa, Arenas, bioRxiv 10.64898/2026.12.16.774499) on the
authors' public files, using the authors' own fitting code (commit cf211d0).

The authors' repository is located through Q180_AUTHORS (default
meg-transient-dynamics). Their code is imported unchanged; this file adds only
splits, group means, coefficients at the fitted tau, forecasts and summaries
(the plan is summarised in README.md).

  python q180.py check-reproduction RERUN_SPECTRUM.csv   # step 1 of the plan
  python q180.py run-a  --workers 8 --out out/a.npz       # check A
  python q180.py run-b  --workers 8 --out out/b.npz       # check B
  python q180.py summarize out/a.npz out/b.npz            # results.json
"""
import argparse
import json
import os
import sys
import time as clock
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

AUTHORS = Path(os.environ.get("Q180_AUTHORS", "meg-transient-dynamics")).resolve()
sys.path.insert(0, str(AUTHORS / "src"))
import data  # noqa: E402  (authors)
from model import graph_modes, temporal_basis, coefficient_modes  # noqa: E402
from fit import fit_wide  # noqa: E402

ROI = 100
BANDS = ((2, 4), (4, 6), (6, 9), (9, 13))
CONDITIONS = ("LH", "RH", "LF", "RF")
GRAPHS = ("Structural", "EDR", "Geometric")  # Geometric = the paper's Local graph
TAU_MIN, TAU_MAX = 0.001, 10.0
WINDOW = (-0.1, 0.9)
SPLIT_AT = 0.4  # check B: fit on [-0.1, 0.4], forecast (0.4, 0.9]
N_SPLITS, SPLIT_SEED = 100, 180
BOOT_N, BOOT_SEED_A, BOOT_SEED_B = 10_000, 1800, 1801
MARGIN = 0.01
GATE_A, GATE_B = 0.10, 0.05
FIT_TOL = 1e-6
# Table S3 of the preprint, 100*mean dR2, bands 2-4, 4-6, 6-9, 9-13 Hz.
TABLE_S3 = {"EDR": (0.96, 4.60, 4.87, 1.00), "Geometric": (1.34, 5.03, 6.24, 2.99)}


# ----------------------------------------------------------------- core math
def graphs(labels=None):
    """Eigenvalues and eigenvectors of the three Laplacians (authors' code)."""
    labels = np.arange(1, ROI + 1) if labels is None else labels
    out = {}
    for name, laplacian in data.operators(ROI, labels).items():
        out[name] = graph_modes(laplacian)
    return out


def r2(observed, predicted):
    """Eq. (25): parcel-space R2 with each parcel's temporal mean."""
    sst = np.sum((observed - observed.mean(axis=1, keepdims=True)) ** 2)
    return float(1 - np.sum((observed - predicted) ** 2) / sst)


def coefficients(signal, eigenvalues, mixing, functions):
    """Least-squares modal coefficients for a fixed temporal basis.

    functions: time x columns, one column per entry of coefficient_modes.
    Returns only the coefficient vector beta (one entry per column); the latent
    modal time courses are built from it by `latent`.
    """
    modes = coefficient_modes(eigenvalues)
    design = (mixing[:, modes][:, None, :] * functions[None, :, :]).reshape(-1, len(modes))
    beta, *_ = np.linalg.lstsq(design, signal.ravel(), rcond=None)
    return beta


def latent(beta, eigenvalues, functions):
    modes = coefficient_modes(eigenvalues)
    z = np.zeros((len(eigenvalues), functions.shape[0]))
    np.add.at(z, modes, (functions * beta[None, :]).T)
    return z


def fit_full(signal, t, eigenvalues, vectors, resolution):
    """Authors' tau search, then coefficients at tau*; latent X' = V Z(t)."""
    mixing = resolution @ vectors
    r2_authors, tau = fit_wide(signal, t, eigenvalues, mixing, TAU_MIN, TAU_MAX)
    functions = temporal_basis(t, eigenvalues, tau)
    beta = coefficients(signal, eigenvalues, mixing, functions)
    z = latent(beta, eigenvalues, functions)
    r2_ours = r2(signal, mixing @ z)
    return dict(tau=tau, r2_authors=r2_authors, r2_ours=r2_ours,
                latent=vectors @ z)


def gained(observed, predicted):
    """One least-squares gain shared by all parcels and samples.

    The gain is fitted on the target itself: in check A a separate signed g is
    estimated for every direction x held-out participant x condition x band x
    predictor over the whole target window (shared only across parcels and
    time). It can flip the sign and can shrink the prediction almost to zero.
    So A scores transfer of a training-half mean to one person after fitting
    g on that person's data, not the agreement of two group means
    (independent review, required correction 1).
    """
    power = np.sum(predicted ** 2)
    gain = float(np.sum(predicted * observed) / power) if power > 0 else 0.0
    return r2(observed, gain * predicted), r2(observed, predicted), gain


def forecast(train, t_train, t_test, eigenvalues, vectors, resolution):
    """Check B: fit on the training segment, continue the modal functions."""
    mixing = resolution @ vectors
    r2_authors, tau = fit_wide(train, t_train, eigenvalues, mixing, TAU_MIN, TAU_MAX)
    # Deviation from the plan (check B), kept so that results.json stays as run:
    # the basis time is shifted by the first training sample (-0.0988 s), not
    # by -0.1 s. Same linear span and same in-sample R2 (to 1e-13). At fixed
    # tau, replacing only this origin by -0.1 s changes the forecast R2 by at
    # most 4.7e-14 per recording, 3.2e-15 per participant, ~1.4e-16 on D_B
    # (independent review, required correction 4). The
    # larger gaps between the two reviews' reimplementations and this run (up
    # to 3.8e-6 per recording, 2.4e-7 per participant, 9e-10 on D_B) come from
    # tau: fit_wide finds a slightly different tau when the same input numbers
    # are stored in another memory order (C vs F),
    # i.e. before the basis origin plays any role. Earlier versions of this
    # comment attributed those gaps to the origin; that was wrong.
    origin = t_train[0]
    allt = np.concatenate([t_train, t_test]) - origin
    functions = temporal_basis(allt, eigenvalues, tau, normalize=False)
    functions = functions / np.linalg.norm(functions[:len(t_train)], axis=0)
    beta = coefficients(train, eigenvalues, mixing, functions[:len(t_train)])
    z = latent(beta, eigenvalues, functions)
    prediction = mixing @ z
    return dict(tau=tau, r2_authors=r2_authors,
                r2_ours=r2(train, prediction[:, :len(t_train)]),
                prediction=prediction[:, len(t_train):])


def splits(n, count=N_SPLITS, seed=SPLIT_SEED):
    """Directions (train, test) over participant indices; 2*count of them."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(count):
        perm = rng.permutation(n)
        h1, h2 = sorted(perm[: n // 2].tolist()), sorted(perm[n // 2:].tolist())
        out.extend([(h1, h2), (h2, h1)])
    return out


def check_a_job(train_signals, train_res, test_signals, test_res, t, modal):
    """One direction x condition x band. Returns fit rows and test scores.

    scores[p, j] for predictors p = (Structural, EDR, Geometric, ceiling) and
    test participant j: (R2 with gain, R2 without gain, gain).
    What is transferred from the training half: tau and the latent trajectory
    (198 coefficients). What comes from the test participant: the resolution
    matrix R_j and the gain g, fitted on the target (see `gained`).
    """
    mean_signal = np.mean(train_signals, axis=0)
    mean_res = np.mean(train_res, axis=0)
    fits, scores = [], np.empty((len(GRAPHS) + 1, len(test_signals), 3))
    for g, name in enumerate(GRAPHS):
        eig, vec = modal[name]
        result = fit_full(mean_signal, t, eig, vec, mean_res)
        fits.append((result["tau"], result["r2_authors"], result["r2_ours"]))
        for j, (x, res) in enumerate(zip(test_signals, test_res)):
            scores[g, j] = gained(x, res @ result["latent"])
    for j, x in enumerate(test_signals):
        scores[len(GRAPHS), j] = gained(x, mean_signal)
    return np.array(fits), scores


def summarize_delta(per_participant, seed):
    """per_participant: participants x graphs (Structural, EDR, Geometric).

    D = min over controls of the mean paired difference; bootstrap CI with
    rng.integers(0, n, size=(BOOT_N, n)).
    """
    delta = per_participant[:, [0]] - per_participant[:, 1:]
    means = delta.mean(axis=0)
    n = len(delta)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(BOOT_N, n))
    boot = delta[idx].mean(axis=1)  # BOOT_N x 2
    d_boot = boot.min(axis=1)
    lo, hi = np.quantile(d_boot, [0.025, 0.975])
    control = GRAPHS[1 + int(np.argmin(means))]
    per_control = {GRAPHS[1 + k]: dict(mean=float(means[k]),
                                       ci=[float(x) for x in np.quantile(boot[:, k], [0.025, 0.975])])
                   for k in range(2)}
    return dict(D=float(means.min()), ci=[float(lo), float(hi)], best_control=control,
                per_control=per_control)


def verdict(summary):
    lo, hi = summary["ci"]
    if lo > 0:
        return "holds"
    if hi < 0:
        return "reverses"
    if hi < MARGIN:
        return "disappears"
    return "undecided"


# ------------------------------------------------------------- data loading
_DATA = {}


def load_all():
    """Filtered, cropped signals for both checks; one call per process."""
    if _DATA:
        return _DATA
    first = data.load_parcels(data.SUBJECTS[0], CONDITIONS[0], ROI)
    time, fs = first["time"], float(first["fs"])
    window = (time >= WINDOW[0]) & (time <= WINDOW[1])
    head = time <= SPLIT_AT
    train = (time[head] >= WINDOW[0])
    test = (time > SPLIT_AT) & (time <= WINDOW[1])
    n, c, b = len(data.SUBJECTS), len(CONDITIONS), len(BANDS)
    full = np.empty((n, c, b, ROI, window.sum()))
    target = np.empty((n, c, b, ROI, test.sum()))
    trainsig = np.empty((n, c, b, ROI, train.sum()))
    res = np.empty((n, c, ROI, ROI))
    soses = [butter(4, band, btype="band", fs=fs, output="sos") for band in BANDS]
    # Check B cuts the archived parcel signal at SPLIT_AT before filtering, so
    # no later column of this array reaches the training signal. Upstream of
    # the archive, the preprint's chain (centering, detrending, filtering and
    # the beamformer covariance, src/beamform_runs.m) used the whole epoch, so
    # the signal and R already depend on the future; and the target, filtered
    # both ways over the whole epoch, depends on early samples (weight of the
    # last training sample in the first test sample 0.008-0.016). B is thus a
    # held-out segment of an already reconstructed recording with different
    # filtering of input and target, not a forecast from the raw MEG past
    # (independent review, required correction 3).
    for i, subject in enumerate(data.SUBJECTS):
        for k, condition in enumerate(CONDITIONS):
            raw = data.load_parcels(subject, condition, ROI)
            if (not np.array_equal(raw["time"], time) or float(raw["fs"]) != fs
                    or not np.array_equal(raw["labels"], np.arange(1, ROI + 1))):
                raise ValueError(f"Unaligned input: {subject}/{condition}")
            res[i, k] = raw["resolution"]
            for m, sos in enumerate(soses):
                filtered = sosfiltfilt(sos, raw["signal"], axis=1)
                full[i, k, m] = filtered[:, window]
                target[i, k, m] = filtered[:, test]
                trainsig[i, k, m] = sosfiltfilt(sos, raw["signal"][:, head], axis=1)[:, train]
    _DATA.update(full=full, target=target, train=trainsig, res=res,
                 t=time[window], t_train=time[head][train], t_test=time[test],
                 modal=graphs())
    return _DATA


def _a_worker(job):
    direction, (train_idx, test_idx), k, m = job
    d = load_all()
    fits, scores = check_a_job(d["full"][train_idx, k, m], d["res"][train_idx, k],
                               d["full"][test_idx, k, m], d["res"][test_idx, k],
                               d["t"], d["modal"])
    return direction, k, m, test_idx, fits, scores


def _b_worker(job):
    i, k, m = job
    d = load_all()
    rows = []
    for name in GRAPHS:
        eig, vec = d["modal"][name]
        res = d["res"][i, k]
        f = forecast(d["train"][i, k, m], d["t_train"], d["t_test"], eig, vec, res)
        target = d["target"][i, k, m]
        # Descriptive in-sample fit on 0.4-0.9 s with unshifted time, kept as
        # run. For tau <= ~0.00104 s the authors' normalized basis has zero-norm
        # columns at these times and fit_wide scores such tau as -inf, so the
        # search effectively starts near 0.00107 s, not 0.001 s. No effect on
        # the numbers: the smallest tau found here is 0.032 s (review, sec. 2).
        insample, tau_in = fit_wide(target, d["t_test"], eig, res @ vec, TAU_MIN, TAU_MAX)
        rows.append((f["tau"], f["r2_authors"], f["r2_ours"], r2(target, f["prediction"]),
                     insample, tau_in))
    return i, k, m, np.array(rows)


def _pool(workers):
    env = dict(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               MKL_NUM_THREADS="1")
    os.environ.update(env)
    return ProcessPoolExecutor(max_workers=workers, mp_context=get_context("spawn"),
                               initializer=load_all)


def run_a(workers, out):
    n = len(data.SUBJECTS)
    directions = splits(n)
    jobs = [(d, directions[d], k, m) for d in range(len(directions))
            for k in range(len(CONDITIONS)) for m in range(len(BANDS))]
    # scores[direction, condition, band, predictor, participant, (gain, nogain, g)]
    scores = np.full((len(directions), len(CONDITIONS), len(BANDS), len(GRAPHS) + 1, n, 3), np.nan)
    fits = np.empty((len(directions), len(CONDITIONS), len(BANDS), len(GRAPHS), 3))
    started = clock.monotonic()
    with _pool(workers) as pool:
        for done, (d, k, m, test_idx, f, s) in enumerate(pool.map(_a_worker, jobs, chunksize=4), 1):
            fits[d, k, m] = f
            scores[d, k, m][:, test_idx] = s
            if done % 200 == 0:
                print(f"A: {done}/{len(jobs)} {clock.monotonic() - started:.0f}s", flush=True)
    np.savez_compressed(out, scores=scores, fits=fits,
                        directions=np.array([[1 if j in tr else 0 for j in range(n)]
                                             for tr, _ in directions]))
    print(f"A: saved {out} in {clock.monotonic() - started:.0f}s", flush=True)


def run_b(workers, out):
    n = len(data.SUBJECTS)
    jobs = [(i, k, m) for i in range(n) for k in range(len(CONDITIONS)) for m in range(len(BANDS))]
    rows = np.empty((n, len(CONDITIONS), len(BANDS), len(GRAPHS), 6))
    started = clock.monotonic()
    with _pool(workers) as pool:
        for done, (i, k, m, r) in enumerate(pool.map(_b_worker, jobs, chunksize=2), 1):
            rows[i, k, m] = r
            if done % 100 == 0:
                print(f"B: {done}/{len(jobs)} {clock.monotonic() - started:.0f}s", flush=True)
    np.savez_compressed(out, rows=rows)
    print(f"B: saved {out} in {clock.monotonic() - started:.0f}s", flush=True)


# ---------------------------------------------------------------- summaries
def summarize_a(path):
    z = np.load(path)
    scores, fits = z["scores"], z["fits"]
    if not np.isfinite(fits).all():
        raise ValueError("Non-finite A fits")
    fit_gap = float(np.max(np.abs(fits[..., 1] - fits[..., 2])))
    if fit_gap > FIT_TOL:
        raise ValueError(f"A: lstsq R2 differs from fit_wide by {fit_gap}")
    # Each participant is held out in exactly half of the directions, and the
    # same held-out mask holds in every condition, band, predictor and column
    # (nanmean below would otherwise hide a missing or non-finite score).
    mask = np.isfinite(scores[:, 0, 0, 0, :, 0])  # direction x participant
    if not np.array_equal(np.isfinite(scores),
                          np.broadcast_to(mask[:, None, None, None, :, None], scores.shape)):
        raise ValueError("A: missing or non-finite held-out scores")
    if "directions" in z.files and not np.array_equal(mask, z["directions"] == 0):
        raise ValueError("A: held-out mask differs from the saved splits")
    held = mask.sum(axis=0)
    if not np.all(held == scores.shape[0] // 2):
        raise ValueError("A: unbalanced held-out counts")
    with np.errstate(invalid="ignore"):
        per_band = np.nanmean(scores, axis=(0, 1))  # band x predictor x participant x 3
    gain = per_band[..., 0].mean(axis=0).T  # participant x predictor
    nogain = per_band[..., 1].mean(axis=0).T
    main = summarize_delta(gain[:, :3], BOOT_SEED_A)
    ceiling = float(gain[:, 3].mean())
    bands = {f"{lo}-{hi}": summarize_delta(per_band[m, :3, :, 0].T, BOOT_SEED_A)
             for m, (lo, hi) in enumerate(BANDS)}
    return dict(
        ceiling=ceiling, gate_open=ceiling >= GATE_A,
        mean_r2={GRAPHS[g]: float(gain[:, g].mean()) for g in range(3)},
        main=main, verdict_if_primary=verdict(main), bands=bands,
        nogain=dict(mean_r2={GRAPHS[g]: float(nogain[:, g].mean()) for g in range(3)},
                    ceiling=float(nogain[:, 3].mean()),
                    main=summarize_delta(nogain[:, :3], BOOT_SEED_A)),
        insample_group_r2={GRAPHS[g]: float(fits[..., g, 1].mean()) for g in range(3)},
        tau_median={GRAPHS[g]: float(np.median(fits[..., g, 0])) for g in range(3)},
        fit_gap=fit_gap, gain_median=float(np.nanmedian(scores[..., :3, :, 2])),
    ), gain


def summarize_b(path):
    rows = np.load(path)["rows"]  # n x cond x band x graph x 6
    if not np.isfinite(rows).all():  # a NaN would also pass the gap test below
        raise ValueError("Non-finite B rows")
    fit_gap = float(np.max(np.abs(rows[..., 1] - rows[..., 2])))
    if fit_gap > FIT_TOL:
        raise ValueError(f"B: lstsq R2 differs from fit_wide by {fit_gap}")
    forecast_r2 = rows[..., 3].mean(axis=(1, 2))  # participant x graph
    insample = rows[..., 4].mean(axis=(1, 2))
    best = float(forecast_r2.mean(axis=0).max())
    main = summarize_delta(forecast_r2, BOOT_SEED_B)
    bands = {f"{lo}-{hi}": summarize_delta(rows[:, :, m, :, 3].mean(axis=1), BOOT_SEED_B)
             for m, (lo, hi) in enumerate(BANDS)}
    return dict(
        best_mean_forecast_r2=best, gate_open=best >= GATE_B,
        mean_r2={GRAPHS[g]: float(forecast_r2[:, g].mean()) for g in range(3)},
        main=main, verdict_if_primary=verdict(main), bands=bands,
        insample_test_segment=dict(
            mean_r2={GRAPHS[g]: float(insample[:, g].mean()) for g in range(3)},
            main=summarize_delta(insample, BOOT_SEED_B)),
        insample_train_segment_r2={GRAPHS[g]: float(rows[..., g, 1].mean()) for g in range(3)},
        tau_median={GRAPHS[g]: float(np.median(rows[..., g, 0])) for g in range(3)},
        fit_gap=fit_gap,
    ), forecast_r2


def summarize(a_path, b_path, out):
    a, a_scores = summarize_a(a_path)
    b, b_scores = summarize_b(b_path)
    if a["gate_open"]:
        primary, outcome = "A", a["verdict_if_primary"]
    elif b["gate_open"]:
        primary, outcome = "B", b["verdict_if_primary"]
    else:
        primary, outcome = None, "undecided: no out-of-sample check is possible on the public files"
    result = dict(primary=primary, outcome=outcome, A=a, B=b,
                  settings=dict(roi=ROI, bands=BANDS, splits=N_SPLITS, split_seed=SPLIT_SEED,
                                boot=BOOT_N, margin=MARGIN, gate_a=GATE_A, gate_b=GATE_B,
                                authors_commit="cf211d0fd47e1f252b59707622218d464726a30d"))
    Path(out).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    # Participant-level scores under ordinal indices only. They are individual-level
    # data derived from HCP data: the HCP Data Use Terms apply (README.md). The
    # table is not part of the published files.
    lines = ["participant,check,Structural,EDR,Local,ceiling"]
    for j in range(len(a_scores)):
        lines.append(f"{j + 1},A," + ",".join(f"{x:.10f}" for x in a_scores[j]))
    for j in range(len(b_scores)):
        lines.append(f"{j + 1},B," + ",".join(f"{x:.10f}" for x in b_scores[j]) + ",")
    Path(out).with_name("participant_scores.csv").write_text("\n".join(lines) + "\n")
    print(json.dumps(dict(primary=primary, outcome=outcome,
                          A=dict(ceiling=a["ceiling"], main=a["main"]),
                          B=dict(best=b["best_mean_forecast_r2"], main=b["main"])), indent=2,
                     ensure_ascii=False))


def check_reproduction(rerun_csv, out):
    import pandas as pd
    original = pd.read_csv(AUTHORS / "data/results/spectrum.csv", dtype={"subject": str})
    rerun = pd.read_csv(rerun_csv, dtype={"subject": str})
    keys = ["subject", "condition", "model", "fmin", "fmax"]
    merged = original.merge(rerun, on=keys, suffixes=("_orig", "_rerun"), validate="one_to_one")
    if len(merged) != len(original) or len(rerun) != len(original) or len(original) != 7344:
        raise ValueError(f"Row mismatch: {len(original)} vs {len(rerun)} -> {len(merged)}")
    dr2 = (merged.r2_orig - merged.r2_rerun).abs()
    dtau = ((merged.tau_orig - merged.tau_rerun).abs() / merged.tau_orig)
    table = {}
    for control, published in TABLE_S3.items():
        for (lo, hi), value in zip(BANDS, published):
            sel = rerun[(rerun.fmin == lo) & (rerun.fmax == hi)]
            wide = sel.pivot_table(index=["subject", "condition"], columns="model", values="r2")
            per_subject = (wide["Structural"] - wide[control]).groupby(level="subject").mean()
            ours = 100 * float(per_subject.mean())
            table[f"{lo}-{hi} {control}"] = dict(ours=ours, published=value,
                                                  ok=abs(ours - value) <= 0.01)
    result = dict(rows=len(merged), max_abs_dr2=float(dr2.max()), rows_ok=bool((dr2 <= 1e-6).all()),
                  max_rel_dtau=float(dtau.max()), table_s3=table,
                  table_ok=all(v["ok"] for v in table.values()))
    Path(out).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check-reproduction")
    p.add_argument("rerun_csv")
    p.add_argument("--out", default="reproduction.json")
    for name in ("run-a", "run-b"):
        p = sub.add_parser(name)
        p.add_argument("--workers", type=int, default=8)
        p.add_argument("--out", required=True)
    p = sub.add_parser("summarize")
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--out", default="results.json")
    args = parser.parse_args()
    if args.cmd == "check-reproduction":
        check_reproduction(args.rerun_csv, args.out)
    elif args.cmd == "run-a":
        run_a(args.workers, args.out)
    elif args.cmd == "run-b":
        run_b(args.workers, args.out)
    else:
        summarize(args.a, args.b, args.out)


if __name__ == "__main__":
    main()

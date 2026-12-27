#!/usr/bin/env python3
"""Synthetic data with a known answer.

Uses the real graphs and the real resolution_100 matrices of the first 20
participants (LH); participants' signals are not read. After the independent
review two tests were added (no future in B's training signal, on synthetic
signals; summary axes and the choice of the primary check, on constructed
arrays). After the second review the guards of
the summaries are tested in B as well as in A (fit gap, NaN, a missing
held-out score) and the outcome rule at its borders lo = 0 and hi = m. Run:
  Q180_AUTHORS=/path/to/meg-transient-dynamics python test_q180.py
"""
import contextlib
import io
import json
import tempfile
from pathlib import Path

import numpy as np

import q180
from model import temporal_basis

TAU_TRUE = 0.08


def resolutions(count=20):
    out = []
    for subject in q180.data.SUBJECTS[:count]:
        with np.load(q180.data.SIGNALS / f"{subject}_LH.npz") as pack:
            out.append(pack["resolution_100"])
            time = pack["time"]
    return np.array(out), time


def latent_from(graph, t, rng):
    eig, vec = q180.graphs()[graph]
    functions = temporal_basis(t, eig, TAU_TRUE)
    beta = rng.standard_normal(functions.shape[1])
    return vec @ q180.latent(beta, eig, functions)


def test_noise_free(res, t):
    rng = np.random.default_rng(1)
    eig, vec = q180.graphs()["Structural"]
    x = res[0] @ latent_from("Structural", t, rng)
    fitted = q180.fit_full(x, t, eig, vec, res[0])
    assert fitted["r2_ours"] > 0.999, fitted["r2_ours"]
    assert abs(fitted["r2_ours"] - fitted["r2_authors"]) <= q180.FIT_TOL
    assert abs(fitted["tau"] - TAU_TRUE) < 1e-3, fitted["tau"]
    train, test = t <= q180.SPLIT_AT, t > q180.SPLIT_AT
    f = q180.forecast(x[:, train], t[train], t[test], eig, vec, res[0])
    assert abs(f["r2_ours"] - f["r2_authors"]) <= q180.FIT_TOL
    score = q180.r2(x[:, test], f["prediction"])
    assert score > 0.99, score
    # The geometric graphs must forecast this Structural-generated response worse.
    for name in ("EDR", "Geometric"):
        e, v = q180.graphs()[name]
        other = q180.r2(x[:, test], q180.forecast(x[:, train], t[train], t[test], e, v, res[0])["prediction"])
        assert other < score, (name, other, score)
    print(f"noise-free: in-sample {fitted['r2_ours']:.6f}, tau {fitted['tau']:.5f}, forecast {score:.6f}")


def run_a(res, t, graph, signs=False, seed=2):
    rng = np.random.default_rng(seed)
    n = len(res)
    truth = latent_from(graph, t, rng)
    signals = []
    for j in range(n):
        lat = truth * rng.choice([-1.0, 1.0], size=(len(truth), 1)) if signs else truth
        clean = res[j] @ lat
        signals.append(clean + rng.standard_normal(clean.shape) * clean.std())
    signals = np.array(signals)
    modal = q180.graphs()
    directions = q180.splits(n, count=10, seed=7)
    total = np.zeros((n, 4))
    for train, test in directions:
        fits, scores = q180.check_a_job(signals[train], res[train], signals[test], res[test], t, modal)
        assert np.max(np.abs(fits[:, 1] - fits[:, 2])) <= q180.FIT_TOL
        total[test] += scores[:, :, 0].T
    per = total / (len(directions) / 2)
    summary = q180.summarize_delta(per[:, :3], 3)
    ceiling = float(per[:, 3].mean())
    print(f"A {graph}{' signs' if signs else ''}: ceiling {ceiling:.3f}, mean R2 "
          f"{np.round(per[:, :3].mean(axis=0), 3)}, D {summary['D']:.4f} {np.round(summary['ci'], 4)}")
    return summary, ceiling


def test_summaries():
    rng = np.random.default_rng(4)
    base = rng.normal(0.3, 0.05, size=(51, 1)) + np.zeros((51, 3))
    plus = base + np.array([0.02, 0, 0]) + rng.normal(0, 0.002, (51, 3))
    assert q180.verdict(q180.summarize_delta(plus, 1)) == "holds"
    minus = base + np.array([-0.02, 0, 0]) + rng.normal(0, 0.002, (51, 3))
    assert q180.verdict(q180.summarize_delta(minus, 1)) == "reverses"
    same = base + rng.normal(0, 0.002, (51, 3))
    assert q180.verdict(q180.summarize_delta(same, 1)) == "disappears"
    noise = rng.normal(0, 0.05, 51)
    wide = base.copy()
    wide[:, 0] += 0.005 + noise - noise.mean()  # mean +0.5 pp, CI about +-1.4 pp
    assert q180.verdict(q180.summarize_delta(wide, 1)) == "undecided"
    # The minimum picks the stronger control.
    mixed = base + np.array([0.0, -0.03, 0.0]) + rng.normal(0, 0.002, (51, 3))
    s = q180.summarize_delta(mixed, 1)
    assert s["best_control"] == "Geometric" and abs(s["D"]) < 0.002, s
    # Borders of the rule (the outcome rule in README.md): strict inequalities.
    m = q180.MARGIN
    assert q180.verdict(dict(ci=[0.0, 0.005])) == "disappears"       # lo = 0 is not "holds"
    assert q180.verdict(dict(ci=[1e-12, 0.005])) == "holds"
    assert q180.verdict(dict(ci=[-0.005, 0.0])) == "disappears"      # hi = 0 is not "reverses"
    assert q180.verdict(dict(ci=[-0.005, -1e-12])) == "reverses"
    assert q180.verdict(dict(ci=[-0.005, m])) == "undecided"    # hi = m is not "disappears"
    assert q180.verdict(dict(ci=[-0.005, m - 1e-12])) == "disappears"
    print("summaries: ok")


def test_no_future_in_b(time, fs):
    """load_all: changing the raw signal after SPLIT_AT must not change B's training signal.

    Added after the independent review (first review).
    data.SUBJECTS and data.load_parcels are replaced by two synthetic participants.
    """
    rng = np.random.default_rng(5)
    base = rng.standard_normal((2, q180.ROI, len(time)))
    later = time > q180.SPLIT_AT
    saved = q180.data.SUBJECTS, q180.data.load_parcels
    loaded = []
    try:
        for change in (0.0, 5.0):
            signal = base.copy()
            signal[:, :, later] += change * rng.standard_normal((2, q180.ROI, later.sum()))
            q180.data.SUBJECTS = ("s0", "s1")
            q180.data.load_parcels = lambda subject, condition, roi, s=signal: dict(
                time=time, fs=fs, labels=np.arange(1, q180.ROI + 1),
                resolution=np.eye(q180.ROI), signal=s[int(subject[1])])
            q180._DATA.clear()
            d = q180.load_all()
            loaded.append({key: d[key].copy() for key in ("train", "target", "full", "t_train", "t_test", "t")})
    finally:
        q180.data.SUBJECTS, q180.data.load_parcels = saved
        q180._DATA.clear()
    same, changed = loaded
    assert same["t_train"][0] >= q180.WINDOW[0] and same["t_train"][-1] <= q180.SPLIT_AT
    assert same["t_test"][0] > q180.SPLIT_AT and same["t_test"][-1] <= q180.WINDOW[1]
    assert np.array_equal(same["train"], changed["train"]), "B training signal sees t > SPLIT_AT"
    assert not np.allclose(same["target"], changed["target"])
    assert not np.allclose(same["full"], changed["full"])
    print("B training signal: no samples after "
          f"{q180.SPLIT_AT} s (max |change| {np.max(np.abs(same['train'] - changed['train'])):.1e})")


def _close(x, y, tol=1e-12):
    """Summaries equal up to rounding: same keys and strings, numbers within tol."""
    if isinstance(x, dict):
        return x.keys() == y.keys() and all(_close(x[k], y[k], tol) for k in x)
    if isinstance(x, (list, tuple)):
        return len(x) == len(y) and all(_close(a, b, tol) for a, b in zip(x, y))
    if isinstance(x, str):
        return x == y
    return abs(x - y) <= tol


def _held_out_scores(n, directions, rng):
    """scores array as run_a saves it: NaN where the participant is in the training half."""
    shape = (len(directions), len(q180.CONDITIONS), len(q180.BANDS), len(q180.GRAPHS) + 1, n, 3)
    scores = np.full(shape, np.nan)
    for d, (_, test) in enumerate(directions):
        scores[d][..., test, :] = rng.uniform(0.0, 0.2, size=shape[1:4] + (len(test), 3))
    return scores


def _rejects(summary, path, what, **arrays):
    np.savez(path, **arrays)
    try:
        summary(path)
    except ValueError:
        return
    raise AssertionError(f"{what} not caught")


def test_summary_axes(tmp):
    """summarize_a, summarize_b and summarize on constructed arrays with known answers.

    Added after the independent review (first review): every value differs,
    so a wrong axis in the averaging gives a different number.
    """
    rng = np.random.default_rng(6)
    n = 8
    directions = q180.splits(n, count=2, seed=11)
    scores = _held_out_scores(n, directions, rng)
    fits = rng.uniform(0.01, 0.9, size=(len(directions), len(q180.CONDITIONS), len(q180.BANDS),
                                        len(q180.GRAPHS), 3))
    fits[..., 2] = fits[..., 1]
    np.savez(tmp / "a.npz", scores=scores, fits=fits)
    a, gain = q180.summarize_a(tmp / "a.npz")
    # Expected values by explicit loops: participant j, predictor p, band m.
    per_band = np.empty((len(q180.BANDS), 4, n))
    for m in range(len(q180.BANDS)):
        for p in range(4):
            for j in range(n):
                held = [d for d, (_, test) in enumerate(directions) if j in test]
                per_band[m, p, j] = np.mean([scores[d, k, m, p, j, 0] for d in held
                                             for k in range(len(q180.CONDITIONS))])
    expected = per_band.mean(axis=0).T
    assert np.allclose(gain, expected, rtol=0, atol=1e-15)
    assert abs(a["ceiling"] - expected[:, 3].mean()) < 1e-15
    for g, name in enumerate(q180.GRAPHS):
        assert abs(a["mean_r2"][name] - expected[:, g].mean()) < 1e-15
        assert abs(a["insample_group_r2"][name] - fits[..., g, 1].mean()) < 1e-15
        assert a["tau_median"][name] == np.median(fits[..., g, 0])
    assert _close(a["main"], q180.summarize_delta(expected[:, :3], q180.BOOT_SEED_A))
    for m, (lo, hi) in enumerate(q180.BANDS):
        assert _close(a["bands"][f"{lo}-{hi}"], q180.summarize_delta(per_band[m, :3].T, q180.BOOT_SEED_A))
    assert a["gain_median"] == np.nanmedian(scores[..., :3, :, 2])
    # Sanity guards of summarize_a.
    bad = fits.copy()
    bad[0, 0, 0, 0, 2] += 1e-3
    _rejects(q180.summarize_a, tmp / "bad.npz", "A fit gap", scores=scores, fits=bad)
    for where in ((0, 0, 0, 0), (1, 3, 2, 3), (2, 1, 3, 1)):  # direction, condition, band, predictor
        held_out = directions[where[0]][1][0]
        bad = scores.copy()
        bad[where + (held_out, 0)] = np.nan  # an unexpected gap in one cell only
        _rejects(q180.summarize_a, tmp / "bad.npz", f"A missing score {where}", scores=bad, fits=fits)
    bad = scores.copy()
    bad[0, 0, 0, 0, directions[0][0][0], 0] = 0.1  # a score for a training participant
    _rejects(q180.summarize_a, tmp / "bad.npz", "A score in training half", scores=bad, fits=fits)
    train_mask = np.array([[1 if j in tr else 0 for j in range(n)] for tr, _ in directions])
    np.savez(tmp / "ok.npz", scores=scores, fits=fits, directions=train_mask)
    assert _close(q180.summarize_a(tmp / "ok.npz")[0], a)
    _rejects(q180.summarize_a, tmp / "bad.npz", "A mask vs splits",
             scores=scores, fits=fits, directions=train_mask[::-1])

    rows = rng.uniform(-0.2, 0.2, size=(n, len(q180.CONDITIONS), len(q180.BANDS), len(q180.GRAPHS), 6))
    rows[..., 2] = rows[..., 1]
    np.savez(tmp / "b.npz", rows=rows)
    b, forecast_r2 = q180.summarize_b(tmp / "b.npz")
    expected_b = np.array([[rows[j, :, :, g, 3].mean() for g in range(3)] for j in range(n)])
    assert np.allclose(forecast_r2, expected_b, rtol=0, atol=1e-15)
    assert abs(b["best_mean_forecast_r2"] - expected_b.mean(axis=0).max()) < 1e-15
    assert _close(b["main"], q180.summarize_delta(expected_b, q180.BOOT_SEED_B))
    for m, (lo, hi) in enumerate(q180.BANDS):
        band = np.array([[rows[j, :, m, g, 3].mean() for g in range(3)] for j in range(n)])
        assert _close(b["bands"][f"{lo}-{hi}"], q180.summarize_delta(band, q180.BOOT_SEED_B))
    # Sanity guards of summarize_b.
    bad = rows.copy()
    bad[1, 2, 3, 1, 2] += 1e-3
    _rejects(q180.summarize_b, tmp / "bad.npz", "B fit gap", rows=bad)
    for column in (1, 3, 4):
        bad = rows.copy()
        bad[2, 1, 0, 2, column] = np.nan
        _rejects(q180.summarize_b, tmp / "bad.npz", f"B NaN in column {column}", rows=bad)

    # Choice of the primary check: A if its gate is open, else B, else none.
    def run(a_level, b_level):
        s = scores.copy()
        s[..., 3, :, 0] = np.where(np.isnan(s[..., 3, :, 0]), np.nan, a_level)
        r = rows.copy()
        r[..., 3] = np.minimum(r[..., 3], 0.0)  # only Structural can open gate B
        r[..., 0, 3] = b_level
        np.savez(tmp / "a.npz", scores=s, fits=fits)
        np.savez(tmp / "b.npz", rows=r)
        with contextlib.redirect_stdout(io.StringIO()):
            q180.summarize(tmp / "a.npz", tmp / "b.npz", tmp / "results.json")
        result = json.loads((tmp / "results.json").read_text())
        csv = (tmp / "participant_scores.csv").read_text().splitlines()
        assert len(csv) == 1 + 2 * n and csv[1].startswith("1,A,") and csv[n + 1].startswith("1,B,")
        return result["primary"], result["outcome"]
    assert run(q180.GATE_A + 1e-3, q180.GATE_B + 1e-3)[0] == "A"
    assert run(q180.GATE_A - 1e-3, q180.GATE_B + 1e-3)[0] == "B"
    primary, outcome = run(q180.GATE_A - 1e-3, q180.GATE_B - 1e-3)
    assert primary is None and outcome.startswith("undecided"), (primary, outcome)
    print("summary axes and primary check: ok")


def main():
    res, time = resolutions()
    t = time[(time >= q180.WINDOW[0]) & (time <= q180.WINDOW[1])]
    with np.load(q180.data.SIGNALS / f"{q180.data.SUBJECTS[0]}_LH.npz") as pack:
        fs = float(pack["fs"])
    test_no_future_in_b(time, fs)
    with tempfile.TemporaryDirectory() as tmp:
        test_summary_axes(Path(tmp))
    test_summaries()
    test_noise_free(res, t)
    s, c = run_a(res, t, "Structural")
    assert c > q180.GATE_A and s["ci"][0] > 0, (s, c)
    s, c = run_a(res, t, "EDR")
    assert c > q180.GATE_A and s["ci"][1] < 0, (s, c)
    s, c = run_a(res, t, "Structural", signs=True)
    assert c < q180.GATE_A, c
    print("all synthetic tests passed")


if __name__ == "__main__":
    main()

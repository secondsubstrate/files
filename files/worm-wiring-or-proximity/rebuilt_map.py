"""Later check, outside the protocol: rebuild the measured response maps from the public recordings and score them.

Usage: python3 rebuilt_map.py   (after inputs.py; downloads about 160 MB more, needs about 2 GB of disk).
Writes results/rebuilt_map.csv (the columns of by_distance.csv) and results/rebuilt_map.json.

The recordings are prepared and split with the authors' own functions. Their example parameter file names 10 held-out
recordings; the other 20 come from their loader with our settings (80 training recordings, held-out block starting at
0). The authors' files do not list the recordings behind the released models or maps, so this is our split.
The scores, the bootstrap (2,000 resamples, seed 20261207) and the verdict rule are those of analysis.py and stats.py,
unchanged. First the published map is scored again and has to give the numbers of results/by_distance.csv.
"""
import csv
import io
import json
import os
import pickle
import sys
import urllib.request
import warnings
import zipfile
from concurrent.futures import ProcessPoolExecutor

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")  # one thread per process: the recordings are prepared in parallel

import numpy as np  # noqa: E402

import analysis  # noqa: E402
import inputs  # noqa: E402
import stats as st  # noqa: E402

OSF_URL = "https://osf.io/download/2hdqk/"  # 2025_creamer_lds.zip in the authors' OSF project qxhjd
OSF_SHA256 = "7a80fd4c241ba0023dfba17960dbe8d8411dfc6379d0b3cbac227b343e688f7d"
OSF_ZIP = inputs.INPUTS / "2025_creamer_lds.zip"
RECORDINGS = inputs.INPUTS / "recordings"
HELD_OUT = ["pumpprobe_20210825_150349", "pumpprobe_20210827_115857", "pumpprobe_20211206_165435",
            "pumpprobe_20220124_163157", "pumpprobe_20220331_114306", "pumpprobe_20220405_110704",
            "pumpprobe_20220929_151408", "pumpprobe_20230222_165630", "pumpprobe_20230304_112842",
            "pumpprobe_20230317_174524"]  # submission_params/exp_test.yml in the authors' repository
N_TRAIN = 80
TOLERANCE = 1e-4
WINDOW = (15, 30)  # seconds before and after a stimulation, as in the authors' example script


def download():
    if not OSF_ZIP.exists():
        part = OSF_ZIP.with_suffix(".part")
        urllib.request.urlretrieve(OSF_URL, part)
        part.rename(OSF_ZIP)
    if inputs.sha256(OSF_ZIP) != OSF_SHA256:
        sys.exit("hash mismatch: " + OSF_ZIP.name)


def convert(folder):
    """One recording to the format the authors' loader reads (the commented-out block of create_data_set.py)."""
    out = RECORDINGS / folder.rstrip("/").split("/")[-1] / "funcon_preprocessed_data.pkl"
    if out.exists():
        return
    analysis._import_authors_code()
    import loading_utilities as lu
    with zipfile.ZipFile(OSF_ZIP) as z:
        def table(name):
            return np.loadtxt(io.BytesIO(z.read(folder + name)), delimiter=",")
        emissions, missing = table("neural_data.txt"), table("nan_mask.txt").astype(bool)
        frames = np.atleast_1d(table("stim_frame_indicies.txt").astype(int))
        cells = np.atleast_1d(table("stim_cell_indicies.txt").astype(int))
        ids = [r[0] if r else "" for r in csv.reader(io.StringIO(z.read(folder + "cell_ids.txt").decode()))]
    emissions[missing] = np.nan
    stim = np.zeros_like(emissions)
    stim[frames[cells >= 0], cells[cells >= 0]] = 1
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        emissions, stim = lu.preprocess_data(emissions, stim, start_index=120, correct_photobleach=True, filter_size=2)
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(".part")
    part.write_bytes(pickle.dumps({"emissions": emissions, "inputs": stim, "cell_ids": ids, "sample_rate": 2}))
    part.rename(out)


def rebuild(ids):
    """{'train': map of 80 recordings, 'test': map of 30}; rows respond, columns are stimulated."""
    ssmu, _ = analysis._import_authors_code()
    import loading_utilities as lu
    train, test = lu.load_data(RECORDINGS, num_data_sets=N_TRAIN, neuron_freq=0.1, held_out_data=HELD_OUT,
                               hold_out="worm", hold_out_start=0)
    assert [str(c) for c in train["cell_ids"]] == ids
    maps, counts = {}, {}
    for split, d in (("train", train), ("test", test)):
        counts[split] = len(d["emissions"])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            clips = ssmu.get_impulse_response_functions(d["emissions"], d["inputs"], sample_rate=2, window=WINDOW)[0]
        clips = clips[WINDOW[0] * 2:]
        maps[split] = np.where(np.isfinite(clips).any(axis=0), np.nansum(clips, axis=0) / 2, np.nan)
        np.fill_diagonal(maps[split], np.nan)
    return maps, counts


def main():
    download()
    with zipfile.ZipFile(OSF_ZIP) as z:
        folders = sorted(n[:-len("neural_data.txt")] for n in z.namelist() if n.endswith("/neural_data.txt")
                         and not n.startswith("__MACOSX"))
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        list(pool.map(convert, folders))
    ids, measured, pred, dist, mask, shuf_mask, met = analysis.load()
    published = measured["stams"]
    maps, counts = rebuild(ids)

    def score(stams):
        m = {"stams": stams, "corr": measured["corr"]}
        rows = analysis.by_distance("stams", m, pred, dist, mask, shuf_mask)
        relative = {r["model"]: r["relative_r"] for r in analysis.reproduction(m, pred, met) if r["metric"] == "stams"}
        by = {r["subset"]: [r[k] for k in ("delta_conn_minus_shuf", "delta_ci_lo", "delta_ci_hi")] for r in rows}
        return rows, relative, by

    rows, _, _ = score(published)
    with open(analysis.RESULTS / "by_distance.csv", newline="") as f:
        saved = [r for r in csv.DictReader(f) if r["metric"] == "stams"]
    for new, old in zip(rows, saved, strict=True):
        assert new["subset"] == old["subset"] and int(old["n_pairs"]) == new["n_pairs"]
        assert all(abs(new[k] - float(old[k])) < 1e-5
                   for k in ("delta_conn_minus_shuf", "delta_ci_lo", "delta_ci_hi")), old["subset"]

    rows, relative, by = score(maps)
    analysis.write_csv(analysis.RESULTS / "rebuilt_map.csv", rows)
    a, b = published["test"], maps["test"]
    both = np.isfinite(a) & np.isfinite(b)
    same = both & (np.abs(np.where(both, a - b, 0)) < TOLERANCE)
    summary = {
        "recordings": counts,
        "published_held_out_pairs": int(np.isfinite(a).sum()),
        "matched_within_0.0001": int(same.sum()),
        "different": int((both & ~same).sum()),
        "no_value_in_rebuilt_map": int((np.isfinite(a) & ~np.isfinite(b)).sum()),
        "real_minus_shuffled": {"under 10 um": by["near <10"], "10-15 um": by["bin 10-15"],
                                "15 um or more": by["far >=15"]},
        "relative_r_both_maps_rebuilt": relative,
        "verdict": st.verdict(by["near <10"], by["far >=15"]),
    }
    text = json.dumps(summary, indent=2, default=analysis._json)
    (analysis.RESULTS / "rebuilt_map.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()

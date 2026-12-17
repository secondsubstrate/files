# Kernel-derived correlations from the authors' own code

`authors_kernels.py` runs the authors' functions on their archive and saves the per-driver correlation matrices that the main rows of this check use (`authors_ck.npz`, read by `../analysis.py`). The archive carries no licence that lets us pass its contents on, so `authors_ck.npz` is not in this bundle. Without it, `analysis.py` falls back to the average kernels stored in the `wormneuroatlas` package and writes to `results_package_kernels/`; that run should reproduce `results/comparison_package_kernels.csv`.

## What we ran (8 December 2026, macOS 15, Apple silicon)

1. Archive: `exported_data_full.tar.gz` from the authors' OSF repository, doi:10.17605/OSF.IO/E2SYT (https://osf.io/download/34m5v/), 1,143,920,663 bytes, SHA-256 `f59e8f1f74cc468559a230a3b44832ebe394680be0b73ee871633510a4df9165`. It holds 131 recording folders (`pumpprobe_*`) and 126 folders with the neuron labels (`multicolorworm_*`).
2. Wild-type recordings: the archive has no list. `wild_type_recordings.txt` holds the 113 folder names found in the files `raw_extracted_data/<n>_ds_name.txt` of the same OSF repository; the other 18 folders are the *unc-31* recordings.
3. Libraries, at these commits: `leiferlab/pumpprobe` `1dbc5e0a2b609d54bc9b1c90c73d4e3bf183d3c7`, `leiferlab/wormdatamodel` `2ab956199e3931de41a190d2b9985e961df3810c`, `leiferlab/wormbrain` `d94f7a1456622f77eebcc181de1d8504618764c4`, `francescorandi/mistofrutta` `11ac8c3e40743b6e35f54568e2de36b95466bbc4`, `leiferlab/savitzkygolay` `fdda18d58306a98d5825ee46ee99ace94b4951f4`. Python 3.10 with numpy 1.23.5, scipy 1.10.1, matplotlib 3.10.9, statsmodels 0.15.0, multipy 0.16, h5py 3.16.0, GitPython 3.2.1, PyQt5 5.15.11, ujson 6.1.0, shapely 2.1.2, scikit-learn 1.2.2, opencv-python-headless 4.8.1.78, setuptools below 70.
4. Run: `MPLBACKEND=Agg python authors_kernels.py <exported_data_full> authors_ck.npz wild_type_recordings.txt <funatlas.h5>` — about three and a half minutes. `funatlas.h5` is the file `inputs.py` extracts from the `wormneuroatlas` wheel. Our output has SHA-256 `6a0a255ec2e59d1afea01cd2360aee291051d36a4e84f9700425ecaa1b51f8db`; a rebuild elsewhere may differ in the last bits.

## Workarounds, none of which touches an analysis step

- Build: the C++ extensions needed `CFLAGS="-I<numpy include> -std=c++14"`; numpy had to be below 1.24 (the code uses `np.float`).
- `mistofrutta/setup.py`: the version string taken from `git describe` is rejected by current setuptools; replaced by `'1.0'`.
- `wormbrain`: its registration extension (`dsmm`, needs Boost and Eigen) was not built, and `wormbrain/reg/__init__.py` was changed to import it only if present. An empty module `fdlc` stands in for a neuron-matching package that `wormbrain/match.py` imports. Neither is used here.
- Paths: the archive stores the lab's absolute paths. The authors' `adjust_paths.py` rewrites every file (it has a typo, `folder[ds]`, and takes about an hour); `authors_kernels.py` remaps the paths in memory instead (`Brains.from_file`, `Fconn.from_file`). For 37 recordings the files had already been rewritten by our first attempt with a corrected copy of their script; both routes lead to the same folders.
- Signals are not loaded (`load_signal=False`): the kernel map needs the fits, not the traces, and the library fails to open `green` without its pickle cache.

## What could not be run

`Funatlas.get_kolmogorov_smirnov_q` reads a list of control recordings from a lab path (`/projects/LEIFER/Sophie/Lists/No_stim_list.txt`) that is not public. The q-values are therefore the ones the authors distribute in `wormneuroatlas` (`funatlas.h5`, compiled 2023-06-28); the authors' optimisation script also reads q from a cache file rather than recomputing it. The script checks that the 300 neuron IDs come in the same order in both (pumpprobe writes `AWCL`/`AWCR` where the package writes `AWCOFF`/`AWCON`). The matrix of spontaneous-activity correlations is not built with the authors' loader either: the spontaneous recordings are on OSF only as text files, so `stats.spont_matrix` re-implements `Funatlas.get_signal_correlations`, including its counter that starts at one.

## Check

`python3 ../analysis.py` reproduces the three values of the authors' plotting script from this file (`results/reproduction.csv`, rows `authors_code` / `as_written`: 0.022, 0.211, 0.609 against 0.02, 0.21, 0.61). Our own post-processing of the per-driver matrices equals the authors' all-driven matrix saved in the same file (`ck_all`) to 3 × 10⁻⁸.

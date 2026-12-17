"""Q-084d, PROTOCOL.md section 2: pre-stimulus segment length of each wild-type recording (reads only the
stimulation times in fconn.pickle; no trace). Run with the authors' libraries installed (see Q-075 authors_code).
Usage: python segments.py <exported_data_full folder> <wild_type_recordings.txt> <out.csv>"""
import csv
import pickle
import sys

import pumpprobe  # noqa: F401  (classes of fconn.pickle)

root = sys.argv[1].rstrip("/") + "/"
names = [n.strip() for n in open(sys.argv[2]) if n.strip()]
rows = []
for n in names:
    with open(root + n + "/fconn.pickle", "rb") as f:
        fc = pickle.load(f)
    s1 = int(fc.i0s[0] + fc.shift_vols[0])
    rows.append(dict(recording=n, Dt=float(fc.Dt), first_stim_volume=s1, pre_stim_s=s1 * float(fc.Dt),
                     n_stim=len(fc.i0s), qualifies=s1 * float(fc.Dt) >= 120.0))
with open(sys.argv[3], "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
q = [r for r in rows if r["qualifies"]]
s = sorted(r["pre_stim_s"] for r in rows)
print(f"{len(rows)} recordings; qualifying (>= 120 s before the first stimulation): {len(q)}; pre-stimulus seconds "
      f"min {s[0]}, median {s[len(s) // 2]}, max {s[-1]}")

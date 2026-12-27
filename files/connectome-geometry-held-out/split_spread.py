#!/usr/bin/env python3
"""Descriptive and added after the run (not preregistered): how much
D_A depends on the particular split. For each of the 100 splits, both
directions together hold out every participant once; D is computed from those
held-out scores (gain variant, conditions and bands averaged)."""
import json
import sys

import numpy as np

z = np.load(sys.argv[1] if len(sys.argv) > 1 else "out/a.npz")
scores = z["scores"][..., 0]  # direction x cond x band x predictor x participant
per_split = []
for s in range(scores.shape[0] // 2):
    pair = scores[2 * s: 2 * s + 2]
    held = np.nansum(pair, axis=0) / np.isfinite(pair).sum(axis=0)  # cond x band x pred x part
    part = held.mean(axis=(0, 1)).T  # participant x predictor
    delta = part[:, [0]] - part[:, 1:3]
    per_split.append(delta.mean(axis=0).min())
per_split = np.array(per_split)
out = dict(splits=len(per_split), mean=float(per_split.mean()), sd=float(per_split.std(ddof=1)),
           min=float(per_split.min()), max=float(per_split.max()),
           q025_q975=[float(x) for x in np.quantile(per_split, [0.025, 0.975])],
           share_positive=float((per_split > 0).mean()))
print(json.dumps(out, indent=2))

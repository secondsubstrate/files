"""Post hoc diagnostic (copied from Q-084; run in Q-084b only if needed, and then reported as post hoc).

The authors' notebook prints the |r| of the 20 electrically connected neuron pairs with the largest value
(cell 103, saved output): four class pairs. If our value equals theirs for a pair, the correlation itself is
computed the same way and the difference lies in which neurons were labelled in which animals.
No new-row quantity (distance, strata) is computed here.
Usage: python3 diagnose.py  -> results/diagnostic_pairs.csv
"""
import numpy as np

import analysis as A
import data as D

PRINTED = [("AVA", "RIM", 0.905527174022259), ("AVE", "RIM", 0.878398710976178),
           ("AVA", "AVE", 0.8658961167982279), ("RIB", "SIBV", 0.5258498851058582)]


def main():
    rows = []
    for attempt, second in [(1, False), (2, True)]:
        env = A.setup(second_attempt=second)
        v = D.mean_abs_corr(env["stack"])
        n = (~np.isnan(env["stack"])).sum(0)
        ci = env["cls_idx"]
        for a, b, p in PRINTED:
            rows.append(dict(attempt=attempt, class_a=a, class_b=b, paper=round(p, 6),
                             ours=round(float(v[ci[a], ci[b]]), 6), animals_with_both=int(n[ci[a], ci[b]])))
    A.write_csv(A.OUT / "diagnostic_pairs.csv", rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()

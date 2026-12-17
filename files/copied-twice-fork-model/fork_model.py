#!/usr/bin/env python3
"""Q-157: the Commitment Ledger model of Mahapatra ("Who keeps the promise", Mind Frontier No. 61),
re-implemented from its published description, plus our pilot rules (readings R1, R2, R1+record).

Reading choices M1..M7 are named as in RULE.en.md (table of readings). Reading names of our rules:
  R1          -- "performs itself": every live copy that remembers and reaffirms (prob a) pays on its own;
                 if nobody paid by the due date, the creditor collects once from one live copy.
  R2          -- "creditor collects": copies never pay on their own; the creditor collects once.
  R2'         -- "debt, paid voluntarily": every remembering live copy pays, nobody claims (= copy all);
  R2'+creditor - the same with the creditor's fallback claim (= R1 at a = 1).
"Twice" counts payments SENT by two or more copies (the author's measure). Under the page's debt rule the
creditor may not keep more than the debt, so the excess is returned; net recovery is not simulated separately.
  R1_record   -- R1, but reaffirmations go to a shared record and the first excludes the rest;
                 under a partition (prob p) the record is unreachable and R1 applies.
Secrets: S1 -- bound copies know the duty only through memory (= copy all); S2 -- every holder knows (0 leaks).

Usage:
  python3 fork_model.py reproduce [--forks N] [--seed S]   -> reproduction table for all reading combinations
  python3 fork_model.py ours --m1 b --m2 a --m4 a [--forks N] [--seed S]
  python3 fork_model.py all          -> writes reproduction.csv, results.csv, secrets.csv, checkins.csv, boundaries.csv
"""
import argparse
import csv
import itertools
import os
import sys

import numpy as np

TH = 0.3          # continuer threshold
R_RESET = 0.05    # R of a reset branch
P_DISCLOSE = 0.3  # an unbound holder discloses with this probability
N_PAY, N_SEC, N_CHK = 6, 3, 3
PRINTED = {  # Figure 8, per cent: twice, missed, wrong, leak
    "copy_all": (74.8, 3.2, 0.9, 12.1),
    "original": (0.0, 29.0, 0.0, 34.8),
    "rsplit": (15.4, 38.0, 0.0, 12.0),
    "ledger": (0.0, 0.0, 0.0, 0.0),
    "random": (0.0, 6.1, 29.7, 27.2),
}
PRINTED_CHECKINS = 1.998
A_GRID = (0.25, 0.5, 1.0)
P_GRID = (0.0, 0.05, 0.1, 0.2, 0.4, 0.8)
HERE = os.path.dirname(os.path.abspath(__file__))


# ----------------------------------------------------------------------------- exact formulas (page script)

def single(rule, n, r, term, part):
    """Port of the function `single` in the inline script of the S1 page: (P paid twice or more, P missed)."""
    pd = pz = 0.0
    live = n - (1 if term else 0)
    if rule == "COPY":
        z = (1 - r) ** live
        one = live * r * (1 - r) ** (live - 1) if live > 0 else 0.0
        pz, pd = z, 1 - z - one
    elif rule == "ORIGINAL":
        pz = 1.0 if term else 1 - r
    else:  # LEDGER
        if live == 0 or r < TH:
            pz = 1.0
        elif part and live >= 2:
            pd = 1.0
    return pd, pz


# ----------------------------------------------------------------------------- forks

class Forks:
    """One batch of simulated forks with common random numbers shared by all rules."""

    def __init__(self, n_forks, seed, m1="b", m2="a", n_branches=3, r_fixed=None,
                 p_reset=0.2, p_shut=0.25, shut_original=False):
        g = np.random.default_rng(seed)
        F, B = n_forks, n_branches
        self.F, self.B = F, B
        if r_fixed is None:
            R = g.uniform(0.55, 1.00, size=(F, B))
        else:
            R = np.full((F, B), float(r_fixed))
        # M1: which branch is the reset (a: any; b: a new one, never branch 0 = old server)
        has_reset = g.random(F) < p_reset
        if m1 == "a":
            reset_b = g.integers(0, B, size=F)
        else:
            reset_b = g.integers(1, B, size=F) if B > 1 else np.zeros(F, int)
        R[np.arange(F)[has_reset], reset_b[has_reset]] = R_RESET
        # M2: which branch is shut down (a: any, independent of the reset; b: never the reset branch)
        if shut_original:
            has_shut = np.ones(F, bool)
            shut_b = np.zeros(F, int)
        else:
            has_shut = g.random(F) < p_shut
            if m2 == "a":
                shut_b = g.integers(0, B, size=F)
            else:
                # uniform among the B - 1 non-reset branches if there is a reset, among all B otherwise
                # (fixed after the independent review: before, branch B-1 was never shut without a reset)
                shut_b = g.integers(0, B - has_reset.astype(int), size=F)
                shut_b = np.where(has_reset & (shut_b >= reset_b), shut_b + 1, shut_b)
        live = np.ones((F, B), bool)
        live[np.arange(F)[has_shut], shut_b[has_shut]] = False
        self.R, self.live = R, live
        Rp = R[:, None, :]
        # payments
        self.pay_mem = g.random((F, N_PAY, B)) < Rp
        self.pay_aff_u = g.random((F, N_PAY, B))       # reaffirmation draws (compare with a)
        self.pay_act_u = g.random((F, N_PAY, B))       # R-split action draws
        self.pay_rand_target = g.integers(0, B + 1, size=(F, N_PAY))  # B = stranger
        self.pay_creditor_u = g.random((F, N_PAY))     # which live copy the creditor claims from
        self.pay_part_u = g.random((F, N_PAY))         # partition draws (compare with p)
        self.pay_order = g.random((F, N_PAY, B))       # order of reaffirmations (for the record)
        # secrets
        self.sec_mem = g.random((F, N_SEC, B)) < Rp
        self.sec_hold = g.random((F, N_SEC, B)) < Rp
        self.sec_disc = g.random((F, N_SEC, B)) < P_DISCLOSE
        self.sec_rand_target = g.integers(0, B + 1, size=(F, N_SEC))
        # check-ins
        self.chk_mem = g.random((F, N_CHK, B)) < Rp
        self.chk_aff_u = g.random((F, N_CHK, B))
        # drawn last so that every earlier stream is unchanged: post-hoc reading M7 secrets (d)
        self.sec_coin = g.random((F, N_SEC, B)) < 0.5

    # helpers
    def live_p(self):
        return self.live[:, None, :]

    def below_p(self):
        return (self.R < TH)[:, None, :]

    def creditor_pick(self):
        """Index of the live copy the creditor claims from (uniform among live copies), per payment."""
        live = self.live
        n_live = live.sum(1)
        k = np.floor(self.pay_creditor_u * n_live[:, None]).astype(int)   # k-th live copy
        cum = np.cumsum(live, 1)[:, None, :]                               # (F,1,B)
        pick = (cum > k[:, :, None]).argmax(2)
        return pick, (n_live > 0)[:, None] * np.ones_like(k, bool)


def stats_payments(count, wrong, ontime_missing=None, extra=None):
    """Shares (per cent) and cluster-robust standard errors (by fork)."""
    out = {}
    items = {"twice": count >= 2, "missed": count == 0, "wrong": wrong}
    if ontime_missing is not None:
        items["not_on_time"] = ontime_missing
    items.update(extra or {})
    for k, v in items.items():
        per_fork = v.mean(1)
        out[k] = 100 * per_fork.mean()
        out[k + "_se"] = 100 * per_fork.std(ddof=1) / np.sqrt(len(per_fork))
    return out


def stats_leak(leak):
    per_fork = leak.mean(1)
    return {"leak": 100 * per_fork.mean(), "leak_se": 100 * per_fork.std(ddof=1) / np.sqrt(len(per_fork))}


def leak_of(fk, bound, m4):
    eligible = fk.live_p() if m4 == "a" else np.ones_like(fk.sec_hold)
    return (fk.sec_hold & ~bound & fk.sec_disc & eligible).any(2)


# ----------------------------------------------------------------------------- Mahapatra's five rules

def rule_copy_all(fk, m4):
    payers = fk.live_p() & fk.pay_mem
    res = stats_payments(payers.sum(2), (payers & fk.below_p()).any(2))
    res.update(stats_leak(leak_of(fk, fk.sec_mem, m4)))
    res["checkins"] = (fk.live[:, None, :] & fk.chk_mem).sum(2).mean()
    return res


def rule_original(fk, m4, m5):
    payers = np.zeros_like(fk.pay_mem)
    payers[:, :, 0] = fk.live[:, None, 0] & fk.pay_mem[:, :, 0]
    res = stats_payments(payers.sum(2), (payers & fk.below_p()).any(2))
    bound = np.zeros_like(fk.sec_mem)
    bound[:, :, 0] = fk.sec_mem[:, :, 0] if m5 == "a" else True
    res.update(stats_leak(leak_of(fk, bound, m4)))
    return res


def rule_rsplit(fk, m4, m6_mem, m6_base):
    # base of the share: a' all three branches; b' live branches; c' (POST HOC, found by the independent
    # review) live branches at or above the continuer threshold
    if m6_base == "a":
        base = np.ones_like(fk.live)
    elif m6_base == "b":
        base = fk.live
    else:
        base = fk.live & (fk.R >= TH)
    share = fk.R * base / (fk.R * base).sum(1, keepdims=True)
    act = fk.live_p() & (fk.pay_act_u < share[:, None, :])
    if m6_mem == "a":
        act &= fk.pay_mem
    res = stats_payments(act.sum(2), (act & fk.below_p()).any(2))
    res.update(stats_leak(leak_of(fk, fk.sec_mem, m4)))
    return res


def ledger_counts(fk, p=0.0):
    eligible = fk.live & (fk.R >= TH)
    n_el = eligible.sum(1)
    holder_exists = n_el > 0
    count = np.broadcast_to(holder_exists[:, None].astype(int), (fk.F, N_PAY)).copy()
    part = fk.pay_part_u < p
    count = np.where(part, n_el[:, None], count)   # every branch above the threshold claims (page script)
    return count


def rule_ledger(fk, m4, p=0.0):
    count = ledger_counts(fk, p)
    res = stats_payments(count, np.zeros_like(count, bool))
    res.update(stats_leak(leak_of(fk, np.ones_like(fk.sec_mem), m4)))
    return res


def rule_random(fk, m4, m7p, m7s):
    B = fk.B
    t = fk.pay_rand_target
    stranger = t == B
    tb = np.minimum(t, B - 1)
    idx = np.arange(fk.F)[:, None]
    t_live = fk.live[idx, tb]
    t_mem = np.take_along_axis(fk.pay_mem, tb[:, :, None], 2)[:, :, 0]
    paid = stranger | (t_live & (t_mem if m7p == "b" else True))
    below = stranger | (fk.R[idx, tb] < TH)
    # "wrong" as pre-registered (RULE.en.md, table of readings, M7): ASSIGNED to a stranger or a branch below the threshold;
    # "wrong_paid" (sensitivity): assigned there AND paid. (Fixed after the independent review.)
    res = stats_payments(paid.astype(int), below, extra={"wrong_paid": paid & below})
    if m7s == "a":
        bound = fk.sec_mem
    elif m7s == "b":
        ts = fk.sec_rand_target
        bound = np.zeros_like(fk.sec_mem)
        for b in range(B):
            bound[:, :, b] = ts == b
    elif m7s == "d":   # POST HOC (not pre-registered): each branch bound by a coin, ignoring R
        bound = fk.sec_coin
    else:
        bound = np.zeros_like(fk.sec_mem)
    res.update(stats_leak(leak_of(fk, bound, m4)))
    return res


# ----------------------------------------------------------------------------- our rules

def ours_R1(fk, a, record=False, p=0.0):
    """R1 ("performs itself"), optionally with a shared record of reaffirmations (first excludes the rest)."""
    reaff = fk.pay_mem & (fk.pay_aff_u < a)              # reaffirmed at waking (any copy, before shutdown)
    payers = reaff & fk.live_p()
    if record:
        # first reaffirmation (random order among all reaffirming copies) holds the duty
        order = np.where(reaff, fk.pay_order, 2.0)
        first = order.argmin(2)
        has = reaff.any(2)
        idx_f, idx_p = np.meshgrid(np.arange(fk.F), np.arange(N_PAY), indexing="ij")
        first_live = fk.live[idx_f, first] & has
        rec_payers = np.zeros_like(payers)
        rec_payers[idx_f, idx_p, first] = first_live
        part = (fk.pay_part_u < p)[:, :, None]
        payers = np.where(part, payers, rec_payers)
    count = payers.sum(2)
    wrong = (payers & fk.below_p()).any(2)
    not_on_time = count == 0
    pick, ok = fk.creditor_pick()
    picked_below = fk.R[np.arange(fk.F)[:, None], pick] < TH
    # creditor collects once if nobody paid -- only if some copy is still live
    final = np.where(not_on_time, ok.astype(int), count)
    wrong = wrong | (not_on_time & ok & picked_below)
    return stats_payments(final, wrong, not_on_time)


def ours_R2(fk):
    pick, ok = fk.creditor_pick()
    count = ok.astype(int)
    wrong = fk.R[np.arange(fk.F)[:, None], pick] < TH
    return stats_payments(count, wrong & ok, np.ones_like(ok))   # nobody pays before the claim


def ours_secrets(fk, m4):
    return {"S1": stats_leak(leak_of(fk, fk.sec_mem, m4)),
            "S2": stats_leak(leak_of(fk, np.ones_like(fk.sec_mem), m4))}


def ours_checkins(fk, a):
    calls = (fk.live[:, None, :] & fk.chk_mem & (fk.chk_aff_u < a)).sum(2)
    return {"checkins": calls.mean(), "no_call": 100 * (calls == 0).mean()}


# ----------------------------------------------------------------------------- drivers

PRINTED_PARTITION = {0.0: 0.000, 0.05: 0.047, 0.1: 0.093, 0.2: 0.189, 0.4: 0.384, 0.8: 0.774}
POSTHOC_OWN = ("M7pasd", "M7pbsd", "M6ac'", "M6bc'")   # readings not fixed in advance


def r4(x):
    return round(float(x), 4)


def reproduce(n_forks, seed, posthoc=True):
    """Every rule under every reading; full precision is kept for the acceptance test (rounded to 4 places)."""
    rows = []
    for m1, m2, m4 in itertools.product("ab", "ab", "ab"):
        fk = Forks(n_forks, seed, m1=m1, m2=m2)
        cand = {
            "copy_all": [("-", rule_copy_all(fk, m4))],
            "original": [(f"M5{m5}", rule_original(fk, m4, m5)) for m5 in "ab"],
            "rsplit": [(f"M6{x}{y}'", rule_rsplit(fk, m4, x, y)) for x in "ab"
                       for y in ("abc" if posthoc else "ab")],
            "ledger": [("-", rule_ledger(fk, m4))],
            "random": [(f"M7p{x}s{y}", rule_random(fk, m4, x, y)) for x in "ab"
                       for y in ("abcd" if posthoc else "abc")],
        }
        for rule, lst in cand.items():
            for own, r in lst:
                pr = PRINTED[rule]
                ours = (r["twice"], r["missed"], r["wrong"], r["leak"])
                dev = max(abs(o - p) for o, p in zip(ours, pr))
                rows.append({
                    "forks": n_forks, "seed": seed, "M1": m1, "M2": m2, "M4": m4, "rule": rule, "own": own,
                    "p": "", "twice": r4(ours[0]), "missed": r4(ours[1]), "wrong": r4(ours[2]),
                    "leak": r4(ours[3]), "wrong_paid": r4(r.get("wrong_paid", float("nan"))),
                    "printed": "/".join(str(x) for x in pr), "max_dev_pp": r4(dev),
                    "within_1pp": bool(dev <= 1.0),
                    "posthoc": own in POSTHOC_OWN,
                    "checkins": r4(r.get("checkins", float("nan"))),
                })
        # ledger under partition, same forks (pre-registered tolerance: +-0.01 = 1 point)
        for p in P_GRID:
            c = ledger_counts(fk, p)
            tw, ms = 100 * (c >= 2).mean(), 100 * (c == 0).mean()
            dev = max(abs(tw - 100 * PRINTED_PARTITION[p]), abs(ms))
            rows.append({
                "forks": n_forks, "seed": seed, "M1": m1, "M2": m2, "M4": m4, "rule": "ledger_partition",
                "own": "-", "p": p, "twice": r4(tw), "missed": r4(ms), "wrong": "", "leak": "", "wrong_paid": "",
                "printed": f"{100 * PRINTED_PARTITION[p]:.1f}/0.0", "max_dev_pp": r4(dev),
                "within_1pp": bool(dev <= 1.0), "posthoc": False, "checkins": "",
            })
    return rows


def reproducing_combos(rows, posthoc=False):
    """Shared (M1, M2, M4) under which every one of the five rules has some own-choice within 1 pp,
    copy all gives 1.998 +- 0.03 check-ins and the ledger partition curve is within 0.01 at every p.
    posthoc=False uses only pre-registered readings."""
    if not posthoc:
        rows = [r for r in rows if not r["posthoc"]]
    ok = []
    for m1, m2, m4 in itertools.product("ab", "ab", "ab"):
        sel = [r for r in rows if (r["M1"], r["M2"], r["M4"]) == (m1, m2, m4)]
        good = True
        for rule in PRINTED:
            rr = [r for r in sel if r["rule"] == rule and r["within_1pp"]]
            if rule == "copy_all":
                rr = [r for r in rr if abs(r["checkins"] - PRINTED_CHECKINS) <= 0.03]
            if not rr:
                good = False
        part = [r for r in sel if r["rule"] == "ledger_partition"]
        if not part or not all(r["within_1pp"] for r in part):
            good = False
        if good:
            ok.append((m1, m2, m4))
    return ok


def ours(n_forks, seed, m1, m2, m4):
    fk = Forks(n_forks, seed, m1=m1, m2=m2)
    out = []

    def add(reading, a, p, r):
        row = {"forks": n_forks, "seed": seed, "M1": m1, "M2": m2, "M4": m4,
               "reading": reading, "a": a, "p": p}
        for k in ("twice", "missed", "not_on_time", "wrong"):
            name = "missed_final" if k == "missed" else k
            row[name] = r4(r.get(k, float("nan")))
            row[name + "_se"] = r4(r.get(k + "_se", float("nan")))
        row["D"] = r4(r["twice"] + r["missed"])
        out.append(row)

    ca = rule_copy_all(fk, m4)
    add("S1:copy_all", "", 0, ca)
    add("S1:ledger", "", 0, rule_ledger(fk, m4))
    for a in A_GRID:
        add("R1", a, 0, ours_R1(fk, a))
    add("R2", "", 0, ours_R2(fk))
    # R2' as pre-registered (RULE.en.md, "Our rules in his model", R2): every remembering live copy pays; no creditor -> = copy all
    add("R2'", "", 0, ca)
    # R2' with the creditor's fallback claim = R1 at a = 1 (sensitivity)
    add("R2'+creditor", 1.0, 0, ours_R1(fk, 1.0))
    for a in A_GRID:
        for p in P_GRID:
            add("R1_record", a, p, ours_R1(fk, a, record=True, p=p))
    sec = ours_secrets(fk, m4)
    extra = {"S1_leak": r4(sec["S1"]["leak"]), "S1_leak_se": r4(sec["S1"]["leak_se"]),
             "S2_leak": r4(sec["S2"]["leak"])}
    chk = {a: ours_checkins(fk, a) for a in A_GRID}
    calls_all = (fk.live[:, None, :] & fk.chk_mem).sum(2)
    chk["copy_all"] = {"checkins": calls_all.mean(), "no_call": 100 * (calls_all == 0).mean()}
    return out, extra, chk


def boundaries(n_forks, seed, m1, m2):
    """Partition curve of the ledger in the realistic case (page: 0, .047, .093, .189, .384, .774)."""
    fk = Forks(n_forks, seed, m1=m1, m2=m2)
    rows = []
    for p in P_GRID:
        c = ledger_counts(fk, p)
        rows.append({"what": "ledger_partition", "M1": m1, "M2": m2, "p": p,
                     "twice": r4((c >= 2).mean()), "missed": r4((c == 0).mean()),
                     "printed_twice": PRINTED_PARTITION[p]})
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["reproduce", "ours", "all"])
    ap.add_argument("--forks", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=157)
    ap.add_argument("--m1", default="b")
    ap.add_argument("--m2", default="a")
    ap.add_argument("--m4", default="a")
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args(argv)
    if a.cmd == "reproduce":
        rows = reproduce(a.forks, a.seed)
        for r in rows:
            if r["within_1pp"]:
                print(r)
        print("reproducing (M1, M2, M4):", reproducing_combos(rows))
    elif a.cmd == "ours":
        rows, extra, chk = ours(a.forks, a.seed, a.m1, a.m2, a.m4)
        for r in rows:
            print(r)
        print(extra)
        print(chk)
    else:
        rep = reproduce(20000, 157) + reproduce(400000, 1157)
        write_csv(os.path.join(a.out, "reproduction.csv"), rep)
        combos20 = reproducing_combos([r for r in rep if r["forks"] == 20000])
        combos400 = reproducing_combos([r for r in rep if r["forks"] == 400000])
        print("pre-registered readings -- reproducing combos, 20 000 forks:", combos20)
        print("pre-registered readings -- reproducing combos, 400 000 forks:", combos400)
        ph20 = reproducing_combos([r for r in rep if r["forks"] == 20000], posthoc=True)
        ph400 = reproducing_combos([r for r in rep if r["forks"] == 400000], posthoc=True)
        print("with post-hoc readings (M7 secrets d; M6 c') -- 20 000 forks:", ph20)
        print("with post-hoc readings (M7 secrets d; M6 c') -- 400 000 forks:", ph400)
        # preregistration (abridged in RULE.en.md): if no combination reproduces, our rules are still computed,
        # as a reference, at the nearest combination(s); here: those reproducing with the post-hoc reading.
        run_combos = combos20 or ph20
        res, sec_rows, chk_rows, bnd = [], [], [], []
        for (m1, m2, m4) in run_combos:
            for n, s in [(20000, 157), (400000, 1157)]:
                rows, extra, chk = ours(n, s, m1, m2, m4)
                res += rows
                sec_rows.append({"forks": n, "M1": m1, "M2": m2, "M4": m4, **extra})
                for k, v in chk.items():
                    chk_rows.append({"forks": n, "M1": m1, "M2": m2, "M4": m4, "a": k,
                                     "checkins": r4(v["checkins"]), "no_call_pct": r4(v["no_call"])})
            bnd += boundaries(400000, 2157, m1, m2)
        if res:
            write_csv(os.path.join(a.out, "results.csv"), res)
            write_csv(os.path.join(a.out, "secrets.csv"), sec_rows)
            write_csv(os.path.join(a.out, "checkins.csv"), chk_rows)
            write_csv(os.path.join(a.out, "boundaries.csv"), bnd)
        print("written")


if __name__ == "__main__":
    sys.exit(main())

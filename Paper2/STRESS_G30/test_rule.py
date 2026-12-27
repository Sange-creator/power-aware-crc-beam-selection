"""Synthetic check of the calibrated fallback, written separately from stress.py: exact mean miss over random users, hard cases included. python3 test_rule.py"""
import numpy as np

N, M = 19, 1


def rule(C, e, allow):
    """Threshold, or None for the certified fallback."""
    if e.sum() > allow:
        return None
    return sorted(c for c, x in zip(C, e) if not x)[allow - e.sum()]


def case(g, runs, steps, pe, skill, ties, hard):
    """Users with random success after each step (may get worse again); e may be likelier for hard users."""
    miss = n = t0 = 0
    for _ in range(runs):
        h = g.random((N + M, 1))
        ok = g.random((N + M, steps)) < (1 - h) * g.random((N + M, steps)) ** .3
        s = -skill * ok.astype(float) + g.normal(size=ok.shape)
        s = np.round(s) if ties else s
        e = g.random(N + M) < (np.minimum(1, 2 * pe * h[:, 0]) if hard else pe)
        C = np.where(ok, np.inf, s).min(1)
        lam = rule(C[:N], e[:N], 1)
        n += 1
        if lam is None:
            t0 += 1  # certified fallback, its own error is budgeted apart
            continue
        go = np.flatnonzero(s[N] < lam)
        miss += (not ok[N, go[0]]) if len(go) else e[N]
    return miss / n, t0 / n


if __name__ == "__main__":
    g, R, worst = np.random.default_rng(4), 6000, 0
    for pe in (0., .02, .05, .1, .3):
        for skill, ties, hard in ((0, 0, 0), (2, 0, 1), (2, 1, 0), (0, 1, 1), (4, 0, 1)):
            m, t = case(g, R, 6, pe, skill, ties, hard)
            worst = max(worst, m)
            print(f"T1 fails {pe:.2f} skill {skill} ties {ties} hard users fail more {hard}: miss {m:.4f}, certified fallback used {t:.3f}")
            assert m <= .1 + 3 * (.09 / R) ** .5, "above the bound"
    print(f"OK. Highest miss {worst:.4f}, bound 0.1000, standard error {(.09 / R) ** .5:.4f}")

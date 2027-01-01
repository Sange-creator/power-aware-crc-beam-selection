"""E11 attacks A1-A4 (PROTOCOL_CHECKS.md). MEASURED data; A2 uses SIMULATED labels on measured positions. Run: python3 BM/E11/checks.py"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import retest as rt
import stage1 as s1
import stage2 as s2
from stage1d import probs


def one(s):
    xy, P, seq = s2.load(s)
    y, db = P.argmax(1), 10 * np.log10(P / P.max(1, keepdims=True))
    L, nb = [f"scenario {s}"], rt.neighbours(xy, seq, .25)
    A, d = s2.pair_table(lambda i, k: y[k] == y[i], nb, seq)
    with np.errstate(invalid="ignore"):
        ok = np.isfinite(A).any(1)
    r2 = np.nanmean(A[ok], 1).mean()
    v = []  # A1
    for i in range(len(y)):
        by = {}
        for j in np.flatnonzero(((xy - xy[i]) ** 2).sum(1) <= .0625):
            if seq[j] != seq[i]:
                by.setdefault(seq[j], []).append(y[j] == y[i])
        if by:
            v.append(np.mean([np.mean(b) for b in by.values()]))
    L.append(f"  A1 R2 {r2:.6f}, brute force {np.mean(v):.6f}, {'match' if abs(np.mean(v) - r2) < 1e-9 else 'MISMATCH'}")
    p = probs(xy, y, xy, 15) ** 1.5  # A2
    p /= p.sum(1, keepdims=True)
    c, rng, D = p.cumsum(1), np.random.default_rng(5), []
    C = p[ok].max(1).mean()
    for _ in range(20):
        t = np.minimum((c < rng.random((len(y), 1))).sum(1), 63)
        a = np.array([np.mean([(t[k] == t[i]).mean() for k in nb[i]]) for i in np.flatnonzero(ok)])
        D.append(a.mean() ** .5)
    L.append(f"  A2 simulated labels: best possible top-1 {C:.3f}, computed limit {np.mean(D):.3f} (min {min(D):.3f}), {'ok' if np.mean(D) >= C - .01 else 'TOO LOW'}")
    srt = np.sort(db, 1)
    L.append(f"  A4 runner-up gap: median {np.median(-srt[:, -2]):.2f} dB; below 0.25 dB {(srt[:, -2] > -.25).mean():.2f}, below 0.5 dB {(srt[:, -2] > -.5).mean():.2f}")
    for step in (.05, .01):  # A3
        ep, _ = s1.episodes(xy, seq, step)
        o = []
        for g in (1, 2, 3, 5, 10):
            i = s1.runs(ep, 2, g)
            if len(i) >= 50:
                o.append(f"{g}: {(y[i] == y[i + g]).mean():.3f} (n {len(i)})")
        if o:
            i = s1.runs(ep, 2)
            r, top = np.arange(len(i)), np.argsort(-P[i], 1)
            gap = lambda q: 10 * np.log10(P[q][r, top[:, 0]] / P[q][r, top[:, 1]])  # noqa: E731
            L.append(f"  A3 step <= {step} m, agreement by lag " + ", ".join(o) + f"; top-two gap changes between sweeps by {np.std(gap(i + 1) - gap(i)):.2f} dB sd, median abs {np.median(abs(gap(i + 1) - gap(i))):.2f}")
    return L


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        L = ["E11 attacks. A2 labels are SIMULATED."] + [x for v in ex.map(one, s2.DEV + s2.FROZEN) for x in v]
    (s1.HERE / "checks.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

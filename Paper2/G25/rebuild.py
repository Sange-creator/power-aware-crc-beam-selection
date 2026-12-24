"""MEASURED. PROTOCOL.md. python3 rebuild.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent.parent / "BM/E11"))
import stage2  # noqa: E402

SITES = {"1": [(1, 2)], "2": [(3, 4)], "3": [(7,)], "4": [(5,)], "5": [(8, 9)], "6": [(32, 33), (34,)]}
PAPER = {"1": (8.1, 13.8), "2": (10.1, 13.5), "3": (8.5, 11.8), "4": (7.5, 14.8), "5": (7.3, 16.6), "6": (6.6, 10.9)}
BITREV = [int(f"{i:06b}"[::-1], 2) for i in range(64)]


def tower(scen):
    X, P, D = [], [], []
    for s in scen:
        xy, p, q = stage2.load(s)
        for v in np.unique(q):
            i = np.flatnonzero(q == v)
            a, b = (i[:-6], i[6:]) if s == 3 else (i, i)  # beam at t belongs to the position 6 samples earlier
            X.append(xy[a]), P.append(p[b]), D.append(np.full(len(a), len(D)))
    return np.concatenate(X), np.concatenate(P), np.concatenate(D)


def search(p, order):
    """Miss and readings of every length 1..64 for one sweep p."""
    miss, cost, top = np.zeros(64, bool), np.zeros(64, int), p.max()
    for k in range(1, 65):
        read = set(order[:k])
        b = max(order[:k], key=lambda j: p[j])
        while True:
            near = [j for j in (b - 1, b + 1) if 0 <= j < 64]
            read.update(near)
            c = max(near, key=lambda j: p[j])
            if p[c] <= p[b]:
                break
            b = c
        miss[k - 1], cost[k - 1] = 10 * np.log10(p[b] / top) < -1, len(read)
    return miss, cost


def lookup(x, X, P):
    s = ((P / P.max(1, keepdims=True)) / (1 + ((X - x) ** 2).sum(1))[:, None]).sum(0)
    groups = [range(0, 64, 4), range(2, 64, 4), range(1, 64, 2)]
    return [b for g in groups for b in sorted(g, key=lambda j: -s[j])]


def split(a):
    scen, seed = a
    X, P, D = tower(scen)
    z = np.random.default_rng([2025, scen[0], seed])
    d = z.permutation(D.max() + 1)
    pick = lambda v, n: z.permutation(np.flatnonzero(D == v))[:n]  # noqa: E731
    local = np.concatenate([pick(v, 5 if i == 0 else 4) for i, v in enumerate(d[:6])])
    cal = [pick(v, 1)[0] for v in d[6:25]]
    out = []
    for f in (lambda i: lookup(X[i], X[local], P[local]), lambda i: BITREV):
        S = []
        for i in cal:
            m = np.flatnonzero(search(P[i], f(i))[0])
            S.append(m[-1] + 2 if len(m) else 1)
        k = int(sorted(S)[17])
        T = []
        for v in d[25:]:
            r = [search(P[i], f(i)) for i in pick(v, 4)]
            T.append([np.mean([m[k - 1] for m, _ in r]), np.mean([c[k - 1] for _, c in r])])
        out.append(np.mean(T, 0))
    return out


if __name__ == "__main__":
    L, good = ["MEASURED. Independent rebuild from the text of the paper, new splits"], True
    with ProcessPoolExecutor(4) as ex:
        for s, T in SITES.items():
            n = 300 if s not in "25" else 100
            M = np.mean([np.mean(list(ex.map(split, [(t, i) for i in range(n)], chunksize=5)), 0) for t in T], 0)
            ok = all(abs(M[j, 1] / PAPER[s][j] - 1) <= .05 and M[j, 0] <= .1 for j in (0, 1))
            good &= ok
            L.append(f"   Site {s} ({n} splits): Lookup {M[0, 1]:.2f} ({100 * M[0, 0]:.1f}%), paper {PAPER[s][0]}; fixed order {M[1, 1]:.2f} ({100 * M[1, 0]:.1f}%), paper {PAPER[s][1]}{'' if ok else '  OUTSIDE'}")
            print(L[-1], flush=True)
    L.append("PASS at every site" if good else "NOT within 5% at every site")
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print(L[-1])

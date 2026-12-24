"""MEASURED. Audit of the one run, after it. No new test: independent code, and the best fixed search in hindsight.
python3 audit.py"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import fresh as F

sys.path.insert(0, str(F.H.parent / "G25"))
import rebuild as R  # noqa: E402


def job(a):
    """Lookup, leave-one-out, and fixed order with the code of G25 and new draws."""
    k, s = a
    X, P, q = F.powers()
    d = np.unique(q, return_inverse=True)[1]
    z = np.random.default_rng([77, k, s])
    rows = [z.permutation(np.flatnonzero(d == i)) for i in range(12)]
    rest = [i for i in range(12) if i != k]
    sw = np.concatenate([rows[i][:4] for i in rest])
    out = []
    for f in (lambda i, m: R.lookup(X[i], X[m], P[m]), lambda i, m: R.BITREV):
        u = 1
        for j in rest:
            b = np.flatnonzero(R.search(P[rows[j][0]], f(rows[j][0], sw[d[sw] != j]))[0])
            u = max(u, b[-1] + 2 if len(b) else 1)
        r = [R.search(P[i], f(i, sw)) for i in rows[k][:10]]
        out.append((np.mean([m[u - 1] for m, _ in r]), np.mean([c[u - 1] for _, c in r])))
    return out


if __name__ == "__main__":
    Z = np.load(F.H / "results.npz")["raw"].mean(0)
    with ProcessPoolExecutor(4) as ex:
        M = np.mean(list(ex.map(job, [(k, s) for k in range(12) for s in range(40)], chunksize=10)), 0)
    L = ["MEASURED, audit after the run",
         f"independent code, new draws: Lookup {M[0, 1]:.2f} readings, {100 * M[0, 0]:.1f}% misses (run: {Z[0, 1]:.2f}, {100 * Z[0, 0]:.1f}%); fixed order {M[1, 1]:.2f}, {100 * M[1, 0]:.1f}% (run: {Z[2, 1]:.2f}, {100 * Z[2, 0]:.1f}%)"]
    X, P, q = F.powers()
    m, r = F.simple(P)
    w = 1 / np.bincount(np.unique(q, return_inverse=True)[1])[np.unique(q, return_inverse=True)[1]] / 12
    m, r = m @ w, r @ w
    for a in (.1, .058, .031):
        i = np.where(m <= a, r, np.inf).argmin()
        L.append(f"best of {len(m)} fixed searches in hindsight with at most {a:.1%} misses: {r[i]:.2f} readings, {m[i]:.1%} misses")
    i = np.where(r <= Z[0, 1], m, np.inf).argmin()
    L.append(f"least misses of any fixed search with at most {Z[0, 1]:.2f} readings: {m[i]:.1%}")
    (F.H / "audit.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

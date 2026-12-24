"""MEASURED. PROTOCOL.md. python3 cause.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G17"))
import rolling as W  # noqa: E402

G, A = W.G, W.A
_site = G.site
SES = {"A": (1, 2), "B": (3, 4), "H": (8, 9)}
SHIFT = H / "shift.npz"


@lru_cache(None)
def raw(i, lag=0):
    from e17 import s2
    xy, P, q = s2.load(i)
    if lag:  # row t gets the position of row t + lag of its drive, as in P0
        k, s = [], []
        for v in np.unique(q):
            ix = np.flatnonzero(q == v)
            j = np.arange(max(0, -lag), min(len(ix), len(ix) - lag))
            k += list(ix[j])
            s += list(ix[j + lag])
        xy, P, q = xy[s], P[k], q[k]
    return xy, P, q


@lru_cache(None)
def make(name):
    """name: scenario list such as '3L+4' (L: lag removed; S: second session with the constant offset undone)."""
    X, P, D = [], [], []
    for n, s in enumerate(name.split("+")):
        xy, p, q = raw(int(s.strip("LS")), -6 if "L" in s else 0)
        if "S" in s:
            xy = xy + np.load(SHIFT)[name.replace("S", "")]
        X.append(xy), P.append(p), D.append(q + 10000 * n)
    xy, p, d = np.concatenate(X), np.concatenate(P), np.concatenate(D)
    a = np.arctan2(xy[:, 1], xy[:, 0])
    m = np.arctan2(np.sin(a).mean(), np.cos(a).mean())
    return dict(P=p, dB=10 * np.log10(p / p.max(1, keepdims=True)), a=np.degrees((a - m + np.pi) % (2 * np.pi) - np.pi), r=np.hypot(*xy.T),
                d=np.unique(d, return_inverse=True)[1], y=p.argmax(1), E=G.climb(p), slope=0.)


G.site = lambda g: _site(g) if g in G.SITES else make(g)


def offset(name):
    """Constant shift of the second session that agrees best with a map from the first."""
    a, b = name.split("+")
    (x1, P1, _), (x2, P2, _) = raw(int(a.strip("L")), -6 if "L" in a else 0), raw(int(b))
    z = np.random.default_rng(21)
    i, j = z.choice(len(x1), min(800, len(x1)), False), z.choice(len(x2), min(600, len(x2)), False)
    n1, n2 = P1[i] / P1[i].max(1, keepdims=True), P2[j] / P2[j].max(1, keepdims=True)
    out = {}
    for u in range(-8, 9):
        for v in range(-8, 9):
            w = 1 / (1 + ((x2[j][:, None] + [u, v] - x1[i][None]) ** 2).sum(2))
            out[u, v] = n2[np.arange(len(j)), (w @ n1).argmax(1)].mean()
    k = max(out, key=out.get)
    return k, out[0, 0], out[k]


def job(a):
    g, s, k = a
    t, o = G.site(g), []
    for _, m, c, te in W.windows(g, s, k):
        q = np.r_[c, te]
        x, y = G.safe(t["P"][q], t["E"][q], G.ranking(G.other("Lookup", W.X.C.dev(), t, m, q), 4), True)
        o.append((x.mean(), y.mean()))
    return o


def show(ex, g):
    r = []
    for k in (0, 1):
        z = np.array(list(ex.map(job, [(g, s, k) for s in range(100)], chunksize=5))).mean(0)
        se = z[:, 0].std(ddof=1) / np.sqrt(len(z))
        r.append(f"{'one sweep per drive' if k else 'never refreshed'} {z[:, 0].mean():.3f} (se {se:.3f}{'' if z[:, 0].mean() <= A + 2 * se else ', OVER'}), {z[:, 1].mean():.1f} readings")
    return f"   {g:6s} {len(z):3d} later drives: " + " | ".join(r)


if __name__ == "__main__":
    off = {n: offset(n) for n in ("1+2", "3L+4", "8+9", "3+4")}
    np.savez(SHIFT, **{n: np.array(v[0], float) for n, v in off.items()})
    L = ["MEASURED, diagnosis. Lookup, drives in order, target 10%"]
    with ProcessPoolExecutor(4) as ex:
        z = np.array(job(("3+4", 0, 0)))
        assert np.allclose(z, np.load(H.parent / "G17/results.npz")["B_0"][0][:, 0]), "3+4 must equal site B of G17"
        L.append("1. lag of scenario 3")
        L += [show(ex, g) for g in ("3+4", "3L+4")]
        L.append("2. one session only")
        L += [show(ex, g) for g in ("1", "2", "3", "3L", "4", "8", "9")]
        L.append("3. constant offset of the second session undone (oracle)")
        for n, (k, a, b) in off.items():
            L.append(f"   {n}: best shift {k} m (north, east), power of the mapped beam {a:.3f} -> {b:.3f}")
        L += [show(ex, g) for g in ("1+2", "1+2S", "3L+4S", "8+9", "8+9S")]
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

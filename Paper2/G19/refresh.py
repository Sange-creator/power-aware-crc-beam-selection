"""MEASURED. PROTOCOL.md parts 1 and 3. python3 refresh.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G17"))
import rolling as W  # noqa: E402

G, A, SITE, OF = W.G, W.A, W.SITE, W.OF
V = ["neither", "calibration only", "map only", "both"]


def job(a):
    g, s = a
    t, d, out = G.site(g), G.site(g)["d"], []
    new = []
    for (i, m, c, te), (_, m0, c0, _) in zip(W.windows(g, s, 1), W.windows(g, s, 0)):
        o = []
        for mm, cc in ((m0, c0), (m0, c), (np.array((list(m0) + new)[-25:]), c0), (m, c)):
            q = np.r_[cc, te]
            x, y = G.safe(t["P"][q], t["E"][q], G.ranking(G.other("Lookup", W.X.C.dev(g), t, mm, q), 4), True)
            o.append((x.mean(), y.mean()))
        out.append(o)
        new.append(sweep(g, s)[i])
    assert max(d[c0]) < 25
    return out


_S = {}


def sweep(g, s):
    """The full sweep that each drive gives in G17."""
    if (g, s) not in _S:
        d, z = G.site(g)["d"], np.random.default_rng([1700, s])
        _S[g, s] = [z.permutation(np.flatnonzero(d == i))[0] for i in range(d.max() + 1)]
    return _S[g, s]


def main():
    L = ["MEASURED, exploratory. Lookup, drives in order, one sweep per drive, target 10%"]
    with ProcessPoolExecutor(4) as ex:
        Z = {g: np.array(list(ex.map(job, [(g, s) for s in range(30)]))) for g in OF}
    old = np.load(H.parent / "G17/results.npz")
    for g in OF:
        assert np.allclose(Z[g][:, :, 0], old[f"{g}_0"][:30, :, 0]) and np.allclose(Z[g][:, :, 3], old[f"{g}_1"][:30, :, 0]), g
    L.append("neither and both equal G17")
    n, T = np.zeros(4, int), []
    for s, v in SITE.items():
        D = [Z[t].mean(0) for t in v]
        mi, rd = np.mean([x[..., 0].mean(0) for x in D], 0), np.mean([x[..., 1].mean(0) for x in D], 0)
        se = np.sqrt(np.sum([x[..., 0].var(0, ddof=1) / len(x) for x in D], 0)) / len(v)
        ok = mi <= A + 2 * se
        n += ok
        T.append((mi, rd))
        L.append(f"   {s}: " + ", ".join(f"{x} {rd[i]:.1f} ({mi[i]:.3f}{'' if ok[i] else ' OVER'})" for i, x in enumerate(V)))
    L.append("within the limit: " + ", ".join(f"{x} {k} of 6" for x, k in zip(V, n)) + "; mean readings " + ", ".join(f"{x:.2f}" for x in np.mean(T, 0)[1]) + "; mean misses " + ", ".join(f"{x:.3f}" for x in np.mean(T, 0)[0]))
    z = np.random.default_rng(19)
    L.append("Saving of Lookup against the chosen fixed search, both with one sweep per drive; block bootstrap over later drives")
    for s, v in SITE.items():
        num = den = 0
        for t in v:
            x = old[f"{t}_1"].mean(0)[..., 1]
            k, b = len(x), min(5, len(x))
            i = (z.integers(0, k, (10000, -(-k // b)))[..., None] + np.arange(b)) % k
            i = i.reshape(10000, -1)[:, :k]
            num, den = num + x[:, 0][i].mean(1), den + x[:, 2][i].mean(1)
        x = [old[f"{t}_1"].mean((0, 1))[:, 1] for t in v]
        r = 1 - num / den
        L.append(f"   {s}: {1 - sum(a[0] for a in x) / sum(a[2] for a in x):+.1%} [{np.percentile(r, 2.5):+.1%}, {np.percentile(r, 97.5):+.1%}]")
    np.savez_compressed(H / "refresh.npz", **Z)
    (H / "refresh.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

"""MEASURED. PROTOCOL.md. python3 parts.py"""
import itertools
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G17"))
import rolling as W  # noqa: E402

X, G, A, SITE, OF = W.X, W.G, W.A, W.SITE, W.OF
V = list(itertools.product(("soft", "bin"), ("power", "best", "near"), (4, 1), (True, False)))
NAME = [f"{a}, {b}, {'grid' if s == 4 else 'no grid'}, {'climb' if u else 'no climb'}" for a, b, s, u in V]


def rows(g, m, c, te):
    """Miss and readings of every test row for every variant."""
    t = G.site(g)
    q, n = np.r_[c, te], len(c)
    xy = lambda i: np.stack([t["r"][i] * np.cos(np.radians(t["a"][i])), t["r"][i] * np.sin(np.radians(t["a"][i]))], 1)  # noqa: E731
    d = np.sqrt(((xy(q)[:, None] - xy(m)[None]) ** 2).sum(2))
    w = {"soft": 1 / (1 + d * d), "bin": ((d <= 2.5) | (d == d.min(1, keepdims=True))).astype(float)}
    Y = {"power": 10 ** (t["dB"][m] / 10), "best": (t["dB"][m] == 0).astype(float), "near": (t["dB"][m] >= -1).astype(float)}
    o = []
    for a, b, s, u in V:
        S = w[a] / w[a].sum(1, keepdims=True)
        f = S @ Y[b] + (1e-3 * (S @ Y["power"]) if b != "power" else 0)
        if (a, b) == ("soft", "power"):
            f = G.other("Lookup", X.C.dev(g), t, m, q)  # the exact lead method, with its own rule for ties
        o.append(np.stack(G.safe(t["P"][q], t["E"][q], G.ranking(f, s), u), 1))
    return np.array(o)  # variant x row x (miss, readings)


def job(a):
    arm, g, s = a
    if arm == "random":
        c, ca, te, w = X.R.split6(g, 1301, s)
        return (rows(g, c, ca, te) * w[None, :, None]).sum(1)
    return np.mean([rows(g, m, c, te).mean(1) for _, m, c, te in W.windows(g, s, 1)], 0)


def main():
    L, D = ["MEASURED, exploratory, six used sites. Mean readings over sites A B E F H C (misses)"], {}
    with ProcessPoolExecutor(4) as ex:
        for arm in ("random", "order"):
            Z = {g: np.array(list(ex.map(job, [(arm, g, s) for s in range(100 if arm == "random" else 10)]))) for g in OF}
            D |= {f"{arm}_{g}": z for g, z in Z.items()}
            M = np.array([np.mean([Z[t].mean(0) for t in v], 0) for v in SITE.values()])  # site x variant x 2
            if arm == "random":
                old = np.load(X.Q.H / "results.npz")
                assert all(np.allclose(Z[g][:, 0], old[g][:, 6]) for g in OF)
            L.append(f"{arm}: mean readings, mean misses, readings per site")
            for i in np.argsort(M[..., 1].mean(0)):
                L.append(f"   {M[:, i, 1].mean():5.2f} {M[:, i, 0].mean():.3f}  {NAME[i]:32s} " + " ".join(f"{x:.1f} ({m:.3f})" for m, x in M[:, i]))
            k = [i for i, v in enumerate(V) if v[0] == "bin" and v[1] != "near"]
            b = M[:, k, 1].min(1)
            L.append(f"{arm}: Lookup {M[:, 0, 1].mean():.2f}; best Va-style variant per site {b.mean():.2f} ({', '.join(f'{x:.1f}' for x in b)}); Lookup {1 - M[:, 0, 1].mean() / b.mean():+.1%}")
    np.savez_compressed(H / "results.npz", **D)
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

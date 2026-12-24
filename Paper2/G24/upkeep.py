"""MEASURED. PROTOCOL.md. python3 upkeep.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / "G22"), str(H.parent / "G19")]
import lag as K  # noqa: E402  (removes the lag)
from refresh import sweep  # noqa: E402

G, W, A, B, SITE, OF = K.G, K.W, K.A, 64, K.SITE, K.OF
N = ["window", "growing map", "growing both", "ACI 0.05", "ACI 0.02", "ACI 0.05, sets not renewed"]


def length(S, a):
    r = int(np.ceil((1 - a) * (len(S) + 1) - 1e-9))
    return B if r > len(S) else 1 if r < 1 else min(int(np.sort(S)[r - 1]), B)


def job(z):
    g, s = z
    t, out = G.site(g), []
    a = {3: A, 4: A, 5: A}
    for i, m, c, te in W.windows(g, s, 1):
        if i == 25:
            m0, c0 = m, c
            am, ac = list(m), list(c)
        new = sweep(g, s)[i]
        sets = [(m, c), (np.r_[m0, np.r_[c0, sweep(g, s)[25:i]].astype(int)[:i - 25]], c), (np.array(am), np.array(ac)), (m, c), (m, c), (m0, c0)]
        assert set(sets[1][0][-19:]).isdisjoint(c) and len(sets[1][0]) == i  # 25 + (i - 25)
        o = []
        for k, (mm, cc) in enumerate(sets):
            q = np.r_[cc, te, new]
            bad, _, cost = K.X.walk(t["P"][q], t["E"][q], G.ranking(G.other("Lookup", K.X.C.dev(g), t, mm, q), 4), t["P"][q])
            n = len(cc)
            u = length(np.where(bad[:n], np.arange(1, B + 1), 0).max(1) + 1, a.get(k, A))
            o.append((bad[n:-1, u - 1].mean(), cost[n:-1, u - 1].mean()))
            if k in a:
                a[k] += (.02 if k == 4 else .05) * (A - bad[-1, u - 1])
        out.append(o)
        (am if (i - 25) % 2 == 0 else ac).append(new)
    return out


if __name__ == "__main__":
    old, L = np.load(H.parent / "G22/results.npz"), ["MEASURED, exploratory, lag removed. Lookup, one sweep per drive, target 10%"]
    with ProcessPoolExecutor(4) as ex:
        Z = {g: np.array(list(ex.map(job, [(g, s) for s in range(30 if g == "H" else 100)], chunksize=5))) for g in OF}
    for g in OF:
        assert np.allclose(Z[g][:, :, 0], old[f"roll1_{g}"][:, :, 0]), g
    n, T = np.zeros(len(N), int), []
    for s, v in SITE.items():
        D = [Z[t].mean(0) for t in v]
        mi, rd = np.mean([x[..., 0].mean(0) for x in D], 0), np.mean([x[..., 1].mean(0) for x in D], 0)
        ok = mi <= A + 2 * np.sqrt(np.sum([x[..., 0].var(0, ddof=1) / len(x) for x in D], 0)) / len(v)
        n += ok
        T.append((mi, rd))
        L.append(f"   {s}: " + ", ".join(f"{x} {rd[i]:.1f} ({mi[i]:.3f}{'' if ok[i] else ' OVER'})" for i, x in enumerate(N)))
    M = np.mean(T, 0)
    L += [f"{x}: within the limit at {n[i]} of 6, mean readings {M[1, i]:.2f} ({1 - M[1, i] / M[1, 0]:+.1%} against the window), mean misses {M[0, i]:.3f}" for i, x in enumerate(N)]
    np.savez_compressed(H / "results.npz", **Z)
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

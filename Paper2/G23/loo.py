"""MEASURED. PROTOCOL.md. python3 loo.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G22"))
import lag as K  # noqa: E402

G, W, A, B, SITE, OF = K.G, K.W, K.A, 64, K.SITE, K.OF


def loo(g, sw, cal, te):
    """sw: all sweeps; cal: those whose safe length counts. Miss and readings of the test rows."""
    t = G.site(g)
    q = np.r_[cal, te]
    xy = lambda i: np.stack([t["r"][i] * np.cos(np.radians(t["a"][i])), t["r"][i] * np.sin(np.radians(t["a"][i]))], 1)  # noqa: E731
    w = 1 / (1 + ((xy(q)[:, None] - xy(sw)[None]) ** 2).sum(2))
    w[: len(cal)] *= t["d"][cal][:, None] != t["d"][sw][None]
    rk = G.ranking(w @ 10 ** (t["dB"][sw] / 10), 4)
    bad, _, cost = K.X.walk(t["P"][q], t["E"][q], rk, t["P"][q])
    n = len(cal)
    u = K.X.quant(np.where(bad[:n], np.arange(1, B + 1), 0).max(1) + 1)
    return bad[n:, u - 1], cost[n:, u - 1]


def job(a):
    kind, g, s = a
    if kind == "split":
        c, ca, te, w = K.X.R.split6(g, 1301, s)
        d = G.site(g)["d"]
        first = c[np.unique(d[c], return_index=True)[1]]
        x, y = loo(g, np.r_[c, ca], np.r_[first, ca], te)
        return [[(x * w).sum(), (y * w).sum()]]
    return [[v.mean() for v in loo(g, np.r_[m, c], np.r_[m, c], te)] for _, m, c, te in W.windows(g, s, 1)]


if __name__ == "__main__":
    old, L = np.load(K.H / "results.npz"), ["MEASURED, exploratory, lag removed. Leave-one-drive-out Lookup against split Lookup, same sweeps"]
    with ProcessPoolExecutor(4) as ex:
        for kind, ref, col in (("split", "split", 6), ("roll", "roll1", 0)):
            T, ok = [], np.zeros(2, int)
            for s, v in SITE.items():
                o = []
                for t in v:
                    z = np.array(list(ex.map(job, [(kind, t, i) for i in range(30 if kind == "roll" and t == "H" else 100)], chunksize=5)))
                    r = old[f"{ref}_{t}"]
                    r = r[:, None, col] if kind == "split" else r[:, :, col]
                    o.append(np.stack([z, r]))  # method x draw x drive x 2
                M = np.mean([x.mean((1, 2)) for x in o], 0)
                se = [np.sqrt(sum((x[i, :, 0, 0].var() / 100 if kind == "split" else x[i, ..., 0].mean(0).var(ddof=1) / x.shape[2]) for x in o)) / len(v) for i in (0, 1)]
                f = [M[i, 0] <= A + 2 * se[i] for i in (0, 1)]
                ok += f
                T.append(M)
                L.append(f"   {s}: leave-one-out {M[0, 1]:.1f} ({M[0, 0]:.3f}{'' if f[0] else ' OVER'}), split {M[1, 1]:.1f} ({M[1, 0]:.3f}{'' if f[1] else ' OVER'}), {1 - M[0, 1] / M[1, 1]:+.1%}")
            m = np.mean(T, 0)
            L.append(f"{kind}: mean readings {m[0, 1]:.2f} against {m[1, 1]:.2f} ({1 - m[0, 1] / m[1, 1]:+.1%}), misses {m[0, 0]:.3f} against {m[1, 0]:.3f}, within the limit at {ok[0]} against {ok[1]} of 6")
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

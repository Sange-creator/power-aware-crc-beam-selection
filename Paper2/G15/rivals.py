"""MEASURED. PROTOCOL.md. python3 rivals.py check | run"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G14"))
import copied as C  # noqa: E402

R, G, B, A, NCAL, SITE, OF = C.R, C.G, C.B, C.A, C.NCAL, C.SITE, C.OF
N = ["Local average, grid", "Local average", "Local cover", "Chosen fixed search", "Free", "Position cover", "Lookup", "Kernel"]
RIVALS = range(5)
_F = {}


def cover(good, mean, W):
    """good: sweeps x beams. W: queries x sweeps. Order of beams for each query."""
    n = len(W)
    left, free, out, r = W.copy(), np.ones((n, B), bool), np.empty((n, B), int), np.arange(n)
    for k in range(B):
        gain = left @ good
        new = np.where(free, gain, 0).max(1) <= 1e-12  # nothing left to gain: next round
        left[new] = W[new]
        gain[new] = W[new] @ good
        b = np.where(free, gain + 1e-9 * mean, -np.inf).argmax(1)
        out[:, k], free[r, b] = b, False
        left *= ~good[:, b].T
    return out


def fixed(g):
    """Miss and readings of the 925 searches at one tower, and their whole-site means."""
    if g not in _F:
        _F[g] = R.simple(g)[1:4]
    return _F[g]


def path(g, c):
    """For 1..63 readings the most promising search."""
    m, r, _ = fixed(g)
    o = np.mean([np.mean([fixed(t)[2] for t in v], 0) for s, v in SITE.items() if s != OF[g]], 0)
    est, rd = (m[:, c].mean(1) + o) / 2, r[:, c].mean(1)
    return [int(np.where(rd <= n, est, np.inf).argmin()) if (rd <= n).any() else -1 for n in range(1, B)]


def quant(sc):
    return int(np.sort(sc)[int(np.ceil((1 - A) * (NCAL + 1) - 1e-9)) - 1])


def orders(g, c, q):
    t = G.site(g)
    P, E = t["P"][c], t["E"][c]
    good = P[np.arange(len(c))[:, None], E] >= P.max(1, keepdims=True) * 10 ** -.1
    mean = 10 ** (t["dB"][c] / 10)
    av = np.repeat(mean.mean(0)[None], len(q), 0)
    xy = lambda i: np.stack([t["r"][i] * np.cos(np.radians(t["a"][i])), t["r"][i] * np.sin(np.radians(t["a"][i]))], 1)  # noqa: E731
    W = 1 / (1 + ((xy(q)[:, None] - xy(c)[None]) ** 2).sum(2))
    W /= W.sum(1, keepdims=True)
    src, h = C.dev(g), C.SET["final 6"]
    return {0: G.ranking(av, 4), 1: G.ranking(av, 1), 2: np.repeat(cover(good, mean.mean(0)[None], np.full((1, len(c)), 1 / len(c))), len(q), 0), 4: G.ranking(G.other("Free", src, t, c, q), 1), 5: cover(good, W @ mean, W), 6: G.ranking(G.other("Lookup", src, t, c, q), 4), 7: G.ranking(G.kernel(h["kernel"], src, t, c, q), h["kernel"]["stride"])}


def job(a):
    g, s = a
    t = G.site(g)
    c, ca, te, w = R.split6(g, 1301, s)
    q, o = np.r_[ca, te], np.zeros((len(N), 2))
    for k, rk in orders(g, c, q).items():
        m, r = G.safe(t["P"][q], t["E"][q], rk, True)
        o[k] = (m * w).sum(), (r * w).sum()
    p, (m, r, _) = path(g, c), fixed(g)
    bad = np.array([m[k, ca] if k >= 0 else np.ones(NCAL, bool) for k in p])
    n = quant(np.where(bad, np.arange(1, B)[:, None], 0).max(0) + 1)
    o[3] = (0, B) if n >= B else ((m[p[n - 1], te] * w).sum(), (r[p[n - 1], te] * w).sum())
    return o


def check():
    z = np.random.default_rng(0)
    for _ in range(20):
        good, mean, W = z.random((9, B)) < .1, z.random((1, B)), z.random((1, 9))
        got, left, seen = cover(good, mean, W)[0], set(range(9)), []
        while len(seen) < B:
            rest = [b for b in range(B) if b not in seen]
            f = lambda b: sum(W[0, i] for i in left if good[i, b])  # noqa: E731
            if max(map(f, rest)) == 0:
                left = set(range(9))
            b = max(rest, key=lambda b: f(b) + 1e-9 * mean[0, b])
            seen.append(b)
            left -= {i for i in range(9) if good[i, b]}
        assert list(got) == seen, (list(got), seen)
    c, ca, te, w = R.split6("E", 1, 0)
    for k, rk in orders("E", c, te).items():
        assert (np.sort(rk, 1) == np.arange(B)).all(), k
    print("cover equals plain loop, all orders are complete")


def run():
    old = np.load(C.H / "results.npz")
    for g in OF:
        fixed(g)
    Z = {}
    with ProcessPoolExecutor(4) as ex:  # started after the fixed searches, which the workers inherit or rebuild
        for g in OF:
            Z[g] = np.array(list(ex.map(job, [(g, s) for s in range(G.NS)])))
    for g in OF:
        for k, j in ((4, 3), (6, 0), (7, 2)):
            assert np.allclose(Z[g][:, k], old[g][:, j, 0]), (g, N[k])
    np.savez_compressed(H / "results.npz", **Z)
    L, win, T = ["MEASURED, six used sites, exploratory. 25 + 19 local sweeps, target 10%"], np.zeros(2, int), []
    for s, v in SITE.items():
        z = np.mean([Z[t] for t in v], 0)
        mi, se, rd = z[..., 0].mean(0), z[..., 0].std(0) / np.sqrt(G.NS), z[..., 1].mean(0)
        ok = mi <= A + 2 * se
        j = min((i for i in RIVALS if ok[i]), key=lambda i: rd[i])
        T.append(rd)
        sv = [1 - rd[i] / rd[j] for i in (6, 7)]
        f = [sv[i] >= .1 and ok[6 + i] for i in (0, 1)]
        win += f
        L.append(f"{s}: " + ", ".join(f"{n} {rd[i]:.1f} ({mi[i]:.3f}{'' if ok[i] else ' OVER'})" for i, n in enumerate(N)) + f" | best rival {N[j]}: Lookup {sv[0]:+.1%} {'WIN' if f[0] else 'no win'}, fewer in {(z[:, 6, 1] < z[:, j, 1]).mean():.0%} of splits; Kernel {sv[1]:+.1%} {'WIN' if f[1] else 'no win'}")
    L += ["mean: " + ", ".join(f"{n} {x:.2f}" for n, x in zip(N, np.mean(T, 0))), f"Lookup wins at {win[0]} of 6, Kernel at {win[1]} of 6"]
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"check": check, "run": run}[sys.argv[1]]()

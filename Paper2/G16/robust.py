"""MEASURED. PROTOCOL.md. python3 robust.py check | run"""
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G15"))
import rivals as Q  # noqa: E402

C, R, G, B, A, SITE, OF = Q.C, Q.R, Q.G, Q.B, Q.A, Q.SITE, Q.OF
N = ["Lookup", "Kernel", "Chosen fixed search", "Free"]
ARMS = [("S", m, n, 0) for m in (6, 12, 25) for n in (9, 19)] + [("S", 25, 39, 0), ("T", 25, 19, 0), ("N", 25, 19, .2), ("N", 25, 19, .5)]
BIG = ("A", "B", "E", "H")


@lru_cache(None)
def tower(g, sd):
    """The site as the base station reads it, and the recorded power."""
    t = dict(G.site(g))
    t["true"] = t["P"]
    if sd:
        z = np.random.default_rng([1600, int(sd * 10), sorted(OF).index(g)])
        t["P"] = t["P"] * 10 ** (z.normal(0, sd, t["P"].shape) / 10)
        t["dB"], t["E"], t["y"] = 10 * np.log10(t["P"] / t["P"].max(1, keepdims=True)), G.climb(t["P"]), t["P"].argmax(1)
    return t


@lru_cache(None)
def fixed(g, sd):
    """925 searches: miss as read, miss in truth, readings, whole-site mean of the miss as read."""
    import e8
    t = tower(g, sd)
    P, T, lim = t["P"], t["true"], 10 ** -.1
    w = 1 / np.bincount(t["d"])[t["d"]] / (t["d"].max() + 1)
    a, b, r = [], [], []
    for _, p, k in e8.searches(P):
        a.append(p < P.max(1) * lim)
        b.append(T[np.arange(len(P)), (P == p[:, None]).argmax(1)] < T.max(1) * lim if sd else a[-1])
        r.append(np.asarray(k, np.int16))
    a = np.array(a)
    return a, np.array(b), np.array(r), (a * w).sum(1)


def split(g, seed, s, m, n, order):
    d = G.site(g)["d"]
    z = np.random.default_rng([seed, s])
    rows = [z.permutation(np.flatnonzero(d == k)) for k in range(d.max() + 1)]
    o = np.r_[z.permutation(25), np.arange(25, len(rows))] if order else z.permutation(len(rows))
    p = [(j, i, k) for k in o[:6] for i, j in enumerate(rows[k])]
    c = np.array([v[0] for v in sorted(p, key=lambda v: v[1])[:25]])
    c = z.permutation(c) if m == 25 else c[:m]  # with fewer sweeps the drives stay balanced
    te = [rows[k][:10] for k in o[6 + n:]]
    return c, np.array([rows[k][0] for k in o[6:6 + n]]), np.concatenate(te), np.concatenate([np.full(len(v), 1 / len(v) / len(te)) for v in te])


def quant(sc):
    n = len(sc)
    return int(np.sort(sc)[int(np.ceil((1 - A) * (n + 1) - 1e-9)) - 1])


def walk(P, E, rk, T):
    """At each length: miss as read, miss in truth, readings (list, then the climb)."""
    r, n, lim = np.arange(len(P))[:, None], np.arange(1, B + 1), 10 ** -.1
    v = P[r, rk]
    b = rk[r, np.maximum.accumulate(np.where(v == np.maximum.accumulate(v, 1), np.arange(B), 0), 1)]
    e, pos = E[r, b], np.empty_like(rk)
    pos[r, rk] = np.arange(B)
    lo, hi = np.maximum(np.minimum(b, e) - 1, 0), np.minimum(np.maximum(b, e) + 1, B - 1)
    cost = np.broadcast_to(n, b.shape).copy()
    for i in range(B):
        cost += (lo <= i) & (i <= hi) & (pos[:, i][:, None] >= n)
    return P[r, e] < P.max(1, keepdims=True) * lim, T[r, e] < T.max(1, keepdims=True) * lim, cost


def job(a):
    g, s, (arm, m, n, sd) = a
    t = tower(g, sd)
    c, ca, te, w = split(g, 1301, s, m, n, arm == "T")
    q, src, h, o = np.r_[ca, te], C.dev(g), C.SET["final 6"], np.zeros((4, 2))
    for k, f, st in ((0, G.other("Lookup", src, t, c, q), 4), (1, G.kernel(h["kernel"], src, t, c, q), h["kernel"]["stride"]), (3, G.other("Free", src, t, c, q), 1)):
        x, y, z = walk(t["P"][q], t["E"][q], G.ranking(f, st), t["true"][q])
        u = quant(np.where(x[:n], np.arange(1, B + 1), 0).max(1) + 1)
        # no safe length: read all 64 and take the strongest as read
        full = t["true"][te, t["P"][te].argmax(1)] < t["true"][te].max(1) * 10 ** -.1
        o[k] = ((full * w).sum(), B) if u > B else ((y[n:, u - 1] * w).sum(), (z[n:, u - 1] * w).sum())
    x, y, z, _ = fixed(g, sd)
    est = (x[:, c].mean(1) + np.mean([np.mean([fixed(v, sd)[3] for v in V], 0) for k, V in SITE.items() if k != OF[g]], 0)) / 2
    rd = z[:, c].mean(1)
    p = [int(np.where(rd <= i, est, np.inf).argmin()) if (rd <= i).any() else -1 for i in range(1, B)]
    bad = np.array([x[k, ca] if k >= 0 else np.ones(n, bool) for k in p])
    u = quant(np.where(bad, np.arange(1, B)[:, None], 0).max(0) + 1)
    o[2] = ((full * w).sum(), B) if u >= B else ((y[p[u - 1], te] * w).sum(), (z[p[u - 1], te] * w).sum())
    return o


def check():
    old = np.load(Q.H / "results.npz")
    for g in ("A", "E", "C2"):
        for s in range(3):
            o = job((g, s, ("S", 25, 19, 0)))
            assert np.allclose(o, old[g][s][[6, 7, 3, 4]]), (g, s, o, old[g][s])
    for g in OF:
        c, ca, te, w = split(g, 1, 0, 25, 19, True)
        d = G.site(g)["d"]
        assert max(d[np.r_[c, ca]]) < 25 <= min(d[te]) and not set(d[c]) & set(d[ca]) and abs(w.sum() - 1) < 1e-9
    print("standard arm equals G15; in drive order every test drive comes later")


def run(part):
    arms = [a for a in ARMS if (a[3] == 0) == (part == "0") and (part == "0" or a[3] == float(part))]
    Z, L = {}, []
    for a in arms:
        for g in OF:
            fixed(g, a[3])
    with ProcessPoolExecutor(4) as ex:
        for a in arms:
            for g in OF:
                if a[2] < 39 or OF[g] in BIG:
                    Z[f"{a[0]}_{a[1]}_{a[2]}_{a[3]}_{g}"] = np.array(list(ex.map(job, [(g, s, a) for s in range(G.NS)], chunksize=5)))
    np.savez_compressed(H / f"results_{part}.npz", **Z)
    for a in arms:
        safe = short = nn = 0
        tab = []
        for s, v in SITE.items():
            ks = [f"{a[0]}_{a[1]}_{a[2]}_{a[3]}_{t}" for t in v]
            if ks[0] not in Z:
                continue
            z = np.mean([Z[k] for k in ks], 0)
            mi, lim, rd = z[..., 0].mean(0), A + 2 * z[..., 0].std(0) / np.sqrt(G.NS), z[..., 1].mean(0)
            ok = mi <= lim
            j = min([i for i in (2, 3) if ok[i]] or [3], key=lambda i: rd[i])
            sv = 1 - rd[0] / rd[j]
            nn, safe, short = nn + 1, safe + ok[0], short + (sv >= .1)
            tab.append(rd)
            be = f"{64 * (a[1] + a[2]) / (rd[j] - rd[0]):.0f}" if rd[j] > rd[0] else "never"
            L.append(f"   {s}: " + ", ".join(f"{n} {rd[i]:.1f} ({mi[i]:.3f}{'' if ok[i] else ' OVER'})" for i, n in enumerate(N)) + f" | Lookup against {N[j]} {sv:+.1%}, repaid after {be} requests")
        L.append(f"{ {'S': 'sweeps', 'T': 'drive order', 'N': f'noise {a[3]} dB'}[a[0]] } {a[1]} + {a[2]}: Lookup safe at {safe} of {nn}, shorter at {short} of {nn}; mean readings " + ", ".join(f"{n} {x:.2f}" for n, x in zip(N, np.mean(tab, 0))))
    (H / f"summary_{part}.txt").write_text("MEASURED, six used sites, exploratory. The line under each block sums it up\n" + "\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    check() if sys.argv[1] == "check" else run(sys.argv[2])

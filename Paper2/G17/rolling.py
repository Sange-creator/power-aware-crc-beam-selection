"""MEASURED. PROTOCOL.md. python3 rolling.py check | run"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G16"))
import robust as X  # noqa: E402

G, B, A, SITE, OF = X.G, X.B, X.A, X.SITE, X.OF
N = ["Lookup", "Kernel", "Chosen fixed search", "Free"]
K = [1, 2, 4, 0]


def windows(g, s, k):
    """For every later drive: map sweeps, calibration sweeps, its test rows. A sweep is only used for later drives."""
    d = G.site(g)["d"]
    z = np.random.default_rng([1700, s])
    rows = [z.permutation(np.flatnonzero(d == i)) for i in range(d.max() + 1)]
    p = sorted((n, i, j) for i in range(6) for n, j in enumerate(rows[i]))[:25]
    m, c = [v[2] for v in sorted(p, key=lambda v: (v[1], v[0]))], [rows[i][0] for i in range(6, 25)]
    for i in range(25, len(rows)):
        yield i, np.array(m), np.array(c), rows[i][1:11] if len(rows[i]) > 1 else rows[i]  # the sweep itself is not scored
        if k and (i - 25) % k == 0:
            c.append(rows[i][0])
            m = (m + [c.pop(0)])[-25:]


def one(g, m, c, te):
    """Miss and readings at one drive for the four methods."""
    t = G.site(g)
    q, src, h, n = np.r_[c, te], X.C.dev(g), X.C.SET["final 6"], len(c)
    o = np.zeros((4, 2))
    for k, f, st in ((0, G.other("Lookup", src, t, m, q), 4), (1, G.kernel(h["kernel"], src, t, m, q), h["kernel"]["stride"]), (3, G.other("Free", src, t, m, q), 1)):
        x, y = G.safe(t["P"][q], t["E"][q], G.ranking(f, st), True)
        o[k] = x.mean(), y.mean()
    x, _, r, _ = X.fixed(g, 0)
    p = X.Q.path(g, m)
    u = X.quant(np.where(np.array([x[k, c] if k >= 0 else np.ones(n, bool) for k in p]), np.arange(1, B)[:, None], 0).max(0) + 1)
    o[2] = (0, B) if u >= B else (x[p[u - 1], te].mean(), r[p[u - 1], te].mean())
    return o


def job(a):
    g, s, k = a
    return [one(g, m, c, te) for _, m, c, te in windows(g, s, k)]


def check():
    for g in OF:
        d = G.site(g)["d"]
        for k in K:
            n = 0
            for i, m, c, te in windows(g, 0, k):
                assert len(m) == 25 and len(c) == 19 and max(d[np.r_[m, c]]) < i and set(d[te]) == {i} and max(d[m]) < min(d[c])
                if k == 1 and i > 60:
                    assert list(d[c]) == list(range(i - 19, i)) and list(d[m]) == list(range(i - 44, i - 19))
                n += 1
            assert n == d.max() + 1 - 25
    print("windows: sizes, order and separation correct at every site")


def run():
    for g in OF:
        X.fixed(g, 0), X.Q.fixed(g)
    Z = {}
    with ProcessPoolExecutor(4) as ex:
        for g in OF:
            S = 100 if G.site(g)["d"].max() < 130 else 30
            for k in K:
                Z[f"{g}_{k}"] = np.array(list(ex.map(job, [(g, s, k) for s in range(S)])))
            print(g, "done", flush=True)
    np.savez_compressed(H / "results.npz", **Z)
    L = ["MEASURED, exploratory method development on used sites. Drives in order; target 10%"]
    best = {}
    for s, v in SITE.items():  # the rival: any refresh, within the limit
        c = []
        for k in K:
            D = [Z[f"{t}_{k}"].mean(0) for t in v]
            mi, se = np.mean([x[..., 0].mean(0) for x in D], 0), np.sqrt(np.sum([x[..., 0].var(0, ddof=1) / len(x) for x in D], 0)) / len(v)
            rd = np.mean([x[..., 1].mean(0) for x in D], 0)
            c += [(rd[j], N[j], k) for j in (2, 3) if mi[j] <= A + 2 * se[j]]
            best[s, k] = mi, se, rd
        best[s] = min(c)
    for k in K:
        rep = use = 0
        for s, v in SITE.items():
            (mi, se, rd), (r, nm, kk) = best[s, k], best[s]
            ok, sv = mi[0] <= A + 2 * se[0], 1 - rd[0] / r
            rep, use = rep + ok, use + (ok and sv >= .1)
            L.append(f"   {s}: " + ", ".join(f"{n} {rd[i]:.1f} ({mi[i]:.3f} se {se[i]:.3f}{'' if mi[i] <= A + 2 * se[i] else ' OVER'})" for i, n in enumerate(N)) + f" | rival {nm}, refresh {kk or 'never'}: {r:.1f}; Lookup {sv:+.1%}" + (f", cheaper from {64 / (r - rd[0]):.0f} requests per sweep" if r > rd[0] else ""))
        L.append(f"refresh {'every ' + str(k) + ' drives' if k else 'never'}: Lookup within the limit at {rep} of 6, and at least 10% shorter at {use} of 6")
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"check": check, "run": run}[sys.argv[1]]()

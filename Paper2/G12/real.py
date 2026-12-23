"""MEASURED, DeepSense development sites. PROTOCOL.md. python3 real.py check | tune | test"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
R = H.parents[1]
sys.path[:0] = [str(R / "BM/E8"), str(R / "BM/E11"), str(R / "BM/E17")]
B, A, NCAL = 64, .1, 19
SITES = {"A": (1, 2), "B": (3, 4), "E": (7,)}
NS, NTUNE, NSET = 100, 20, 300
STRIDE = (1, 2, 4, 8)
REV = np.array([int(f"{b:06b}"[::-1], 2) for b in range(B)])


@lru_cache(None)
def site(g):
    from e17 import s2
    P = [s2.load(i) for i in SITES[g]]
    xy, p = np.concatenate([a[0] for a in P]), np.concatenate([a[1] for a in P])
    d = np.concatenate([a[2] + 10000 * i for a, i in zip(P, SITES[g])])
    a = np.arctan2(xy[:, 1], xy[:, 0])
    m = np.arctan2(np.sin(a).mean(), np.cos(a).mean())
    a = np.degrees((a - m + np.pi) % (2 * np.pi) - np.pi)  # degrees around the mean direction of the road
    j, k = np.random.default_rng(0).integers(0, len(a), (2, 40000))
    w = abs(a[j] - a[k]) > 10
    y = p.argmax(1)
    return dict(P=p, dB=10 * np.log10(p / p.max(1, keepdims=True)), a=a, r=np.hypot(*xy.T), d=np.unique(d, return_inverse=True)[1], y=y, slope=np.median((y[j] - y[k])[w] / (a[j] - a[k])[w]), E=climb(p))


def climb(P):
    a = np.pad(P, ((0, 0), (1, 1)), constant_values=-1)
    n = np.arange(B) + np.array([0, -1, 1])[np.stack([P, a[:, :-2], a[:, 2:]]).argmax(0)]
    for _ in range(6):
        n = np.take_along_axis(n, n, 1)
    return n


def split(g, seed, s):
    """Rows: local sweeps, calibration, test, and the test weights (drives equal)."""
    t, z = site(g), np.random.default_rng([seed, s])
    rows = [z.permutation(np.flatnonzero(t["d"] == k)) for k in range(t["d"].max() + 1)]
    o = z.permutation(len(rows))
    te = [rows[k][:10] for k in o[25 + NCAL:]]
    return np.array([rows[k][0] for k in o[:25]]), np.array([rows[k][0] for k in o[25:25 + NCAL]]), np.concatenate(te), np.concatenate([np.full(len(v), 1 / len(v) / len(te)) for v in te])


def ranking(score, stride):
    """Every stride-th beam in the order of the score, then the beams between, halving the gaps."""
    if stride == 1:
        return np.argsort(-score, 1, kind="stable")
    G, s = [np.arange(0, B, stride)], stride
    while s > 1:
        G.append(np.arange(s // 2, B, s))
        s //= 2
    return np.concatenate([v[np.argsort(-score[:, v], 1, kind="stable")] for v in G], 1)


def safe(P, E, rank, up):
    """First NCAL rows calibrate. Miss and readings of the others."""
    r = np.arange(len(P))[:, None]
    v = P[r, rank]
    b = rank[r, np.maximum.accumulate(np.where(v == np.maximum.accumulate(v, 1), np.arange(B), 0), 1)]
    e = E[r, b] if up else b
    ok = P[r, e] >= P.max(1, keepdims=True) * 10 ** -.1
    sc = np.where(ok[:NCAL], 0, np.arange(1, B + 1)).max(1) + 1
    q = int(np.sort(sc)[int(np.ceil((1 - A) * (NCAL + 1) - 1e-9)) - 1])
    n = len(P) - NCAL
    if q > B:
        return np.zeros(n, bool), np.full(n, B)
    x, y = b[NCAL:, q - 1], e[NCAL:, q - 1]
    if not up:
        return ~ok[NCAL:, q - 1], np.full(n, q)
    lo, hi = np.maximum(np.minimum(x, y) - 1, 0)[:, None], np.minimum(np.maximum(x, y) + 1, B - 1)[:, None]
    seen = rank[NCAL:, :q]
    return ~ok[NCAL:, q - 1], q + (hi - lo + 1)[:, 0] - ((seen >= lo) & (seen <= hi)).sum(1)


def slope(src):
    return float(np.mean([site(g)["slope"] for g in src]))


def aim(t, c, sl):
    """Predicted beam from the direction, offset from the local sweeps."""
    return np.median(t["y"][c] - sl * t["a"][c]) + sl * t["a"]


@lru_cache(None)
def prior(src):
    """Mean beam pattern around the pointing beam at the source sites; offset there from all their data."""
    S, n = np.zeros((2, 2 * B - 1)), np.zeros(2 * B - 1)
    for g in src:
        t = site(g)
        b = np.clip(np.round(aim(t, np.arange(len(t["y"])), slope(src))), 0, B - 1).astype(int)
        o = np.arange(B)[None] - b[:, None] + B - 1
        w = np.broadcast_to((1 / np.bincount(t["d"])[t["d"]] / (t["d"].max() + 1))[:, None], o.shape)
        for j, v in enumerate((10 ** (np.maximum(t["dB"], -30) / 10), t["dB"])):
            np.add.at(S[j], o, v * w)
        np.add.at(n, o, w)
    M = (S + 1e-3 * S.sum(1, keepdims=True) / n.sum()) / (n + 1e-3)
    return M[0]


def draw(z):
    lu = lambda a, b: float(np.exp(z.uniform(np.log(a), np.log(b))))  # noqa: E731
    return dict(lr=lu(2, 60), lt=lu(.5, 30), tail=float(z.choice([0, .5, 1, 2])), n0=lu(.003, 3), gam=float(z.choice([.3, .5, 1, 2, 4])), sm=int(z.choice([0, 1, 2])), turn=float(z.choice([0, .5, 1])), stride=int(z.choice(STRIDE)), up=bool(z.integers(2)))


def kernel(h, src, t, c, q):
    b = aim(t, c, slope(src))
    m = prior(src)[np.arange(B)[None] - np.clip(np.round(b[q]), 0, B - 1).astype(int)[:, None] + B - 1] ** h["gam"]
    Y = 10 ** (np.maximum(t["dB"][c], -30) / 10 * h["gam"])
    if h["sm"]:
        x = np.arange(-3 * h["sm"], 3 * h["sm"] + 1)
        w = np.exp(-.5 * (x / h["sm"]) ** 2)
        Y = np.stack([np.convolve(np.pad(v, 3 * h["sm"], mode="edge"), w / w.sum(), "valid") for v in Y])
    r1, r2 = t["r"][q][:, None], t["r"][c][None]
    da = (t["a"][q][:, None] - t["a"][c][None]) * np.pi / 180 * np.minimum(r1, r2)
    d2 = ((r1 - r2) / h["lr"]) ** 2 + (da / h["lt"]) ** 2
    W = np.exp(-d2 / 2) if not h["tail"] else (1 + d2) ** -h["tail"]
    S = W @ Y
    if h["turn"]:
        o = np.clip(np.arange(B)[None, None] - np.round(b[q][:, None] - b[c][None]).astype(int)[..., None], 0, B - 1)
        S += h["turn"] * (np.einsum("qc,qcb->qb", W, Y[np.arange(len(c))[None, :, None], o]) - S)
    return (S + h["n0"] * m) / (W.sum(1, keepdims=True) + h["n0"])


def other(name, src, t, c, q):
    b = aim(t, c, slope(src))[q]
    pt = -np.abs(np.arange(B)[None] - b[:, None])
    if name == "Free":
        return np.repeat(-REV[None].astype(float), len(q), 0)
    if name == "Point":
        return pt
    xy = lambda i: np.stack([t["r"][i] * np.cos(np.radians(t["a"][i])), t["r"][i] * np.sin(np.radians(t["a"][i]))], 1)  # noqa: E731
    d = ((xy(q)[:, None] - xy(c)[None]) ** 2).sum(2)
    return (1 / (1 + d)) @ 10 ** (t["dB"][c] / 10) + 1e-6 * pt


def job(a):
    """One site, one split: miss and readings for a list of (name or kernel setting, stride, climb)."""
    g, src, seed, s, L, nc = a
    t = site(g)
    c, ca, te, w = split(g, seed, s)
    q, out, F = np.r_[ca, te], [], {}
    for n in L:
        f = kernel(n, src, t, c[:nc], q) if isinstance(n, dict) else F.setdefault(n[0], other(n[0], src, t, c[:nc], q))
        st, up = (n["stride"], n["up"]) if isinstance(n, dict) else n[1:]
        m, r = safe(t["P"][q], t["E"][q], ranking(f, st), up)
        out.append(((m * w).sum(), (r * w).sum()))
    return out


OTHERS = [(n, s, u) for n in ("Free", "Point", "Lookup") for s in STRIDE for u in (False, True)]


def tune():
    z, t0 = np.random.default_rng(12), time.time()
    hs = [draw(z) for _ in range(NSET)]
    o = {}
    with ProcessPoolExecutor(4) as ex:
        for nc in (25, 6):
            for g in SITES:
                V = []
                for v in SITES:
                    if v != g:
                        src = tuple(x for x in SITES if x not in (g, v))
                        V.append(np.mean(list(ex.map(job, [(v, src, 1200, s, hs + OTHERS, nc) for s in range(NTUNE)])), 0))
                m = np.mean(V, 0)[:, 1]
                k = int(m[:NSET].argmin())
                o[f"{g} {nc}"] = dict(kernel=hs[k], readings=float(m[k]), median=float(np.median(m[:NSET]))) | {n: OTHERS[min((i for i, x in enumerate(OTHERS) if x[0] == n), key=lambda i: m[NSET + i])] for n in ("Free", "Point", "Lookup")}
                print(g, nc, json.dumps(o[f"{g} {nc}"]), round(time.time() - t0), "s", flush=True)
    (H / "tuned.json").write_text(json.dumps(o, indent=1) + "\n")


def simple(g):
    """All 925 fixed searches of E8 on every sample: miss and readings."""
    import e8
    P, n, m, r = site(g)["P"], [], [], []
    for a, p, k in e8.searches(P):
        n.append(a), m.append(p < P.max(1) * 10 ** -.1), r.append(k)
    return n, np.array(m), np.array(r)


def test():
    T = json.load(open(H / "tuned.json"))
    X = {g: simple(g) for g in SITES}
    dw = {g: 1 / np.bincount(site(g)["d"])[site(g)["d"]] / (site(g)["d"].max() + 1) for g in SITES}
    M = {g: ((X[g][1] * dw[g]).sum(1), (X[g][2] * dw[g]).sum(1)) for g in SITES}
    L, D = ["MEASURED development sites. 25 or 6 local sweeps, 19 calibration sweeps, target 10%"], {}
    with ProcessPoolExecutor(4) as ex:
        for nc in (25, 6):
            wins = 0
            for g in SITES:
                src = tuple(x for x in SITES if x != g)
                h = T[f"{g} {nc}"]
                N = ["kernel", "Free", "Point", "Lookup"]
                Z = np.array(list(ex.map(job, [(g, src, 1201, s, [h["kernel"]] + [tuple(h[n]) for n in N[1:]], nc) for s in range(NS)])))
                ok = [k for k in range(len(X[g][0])) if all(M[v][0][k] <= A for v in src)]
                pr = min(ok, key=lambda k: np.mean([M[v][1][k] for v in src]))
                hi = min((k for k in range(len(X[g][0])) if M[g][0][k] <= A), key=lambda k: M[g][1][k])
                S = [split(g, 1201, s)[2:] for s in range(NS)]
                for nm, k in (("simple", pr), ("hindsight", hi)):
                    Z = np.concatenate([Z, np.array([[[(X[g][1][k][te] * w).sum(), (X[g][2][k][te] * w).sum()]] for te, w in S])], 1)
                N += ["simple", "hindsight"]
                D[f"{g}_{nc}"] = Z
                mi, rd = Z[..., 0].mean(0), Z[..., 1].mean(0)
                lim = A + 2 * Z[..., 0].std(0) / np.sqrt(NS)
                j = min((i for i in range(1, 5) if mi[i] <= lim[i]), key=lambda i: rd[i])
                sv = 1 - rd[0] / rd[j]
                w = sv >= .1 and mi[0] <= lim[0]
                wins += w
                L.append(f"{nc:2d} sweeps, site {g}: " + " ".join(f"{n} {rd[i]:.1f} (miss {mi[i]:.3f})" for i, n in enumerate(N)) + f" | limit {lim[0]:.3f}; rival {N[j]}: kernel {sv:+.1%}, splits 2.5-97.5% {np.percentile(1 - Z[:, 0, 1] / Z[:, j, 1], [2.5, 97.5]).round(2)}, against hindsight {1 - rd[0] / rd[5]:+.1%}: {'WIN' if w else 'no win'}")
                L.append(f"     simple = {X[g][0][pr]}, hindsight = {X[g][0][hi]}; calibration miss range over splits: kernel {np.percentile(Z[:, 0, 0], [2.5, 97.5]).round(2)}")
            L.append(f"{nc} sweeps: wins at {wins} of 3")
    np.savez_compressed(H / "results.npz", **D)
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def check():
    """The fast search against a plain loop, on shuffled beams, so no real result is seen."""
    t = site("A")
    z = np.random.default_rng(3)
    for s in range(40):
        i = z.integers(0, len(t["P"]), 60)
        P = z.permuted(t["P"][i], axis=1) if s % 2 else np.sort(t["P"][i], 1)[:, z.permutation(B)]
        E, st, up = climb(P), STRIDE[s % 4], s % 3 > 0
        rk = ranking(z.random((60, B)), st)
        assert (np.sort(rk, 1) == np.arange(B)).all()

        def walk(p, o, k):
            seen = list(o[:k])
            b = max(seen, key=lambda x: (p[x], seen.index(x)))
            while up:
                for x in (b - 1, b + 1):
                    if 0 <= x < B and x not in seen:
                        seen.append(x)
                n = max((x for x in (b, b - 1, b + 1) if 0 <= x < B), key=lambda x: p[x])
                if n == b:
                    break
                b = n
            return p[b] < p.max() * 10 ** -.1, len(seen)
        sc = sorted(max([k for k in range(1, B + 1) if walk(P[u], rk[u], k)[0]], default=0) + 1 for u in range(NCAL))[17]
        m, r = safe(P, E, rk, up)
        w = [walk(P[u], rk[u], sc) for u in range(NCAL, 60)] if sc <= B else [(False, B)] * 41
        assert np.array_equal(m, [v[0] for v in w]) and np.array_equal(r, [v[1] for v in w]), (s, sc)
    print("search equals plain loop, 40 cases")
    for g in SITES:
        c, ca, te, w = split(g, 1, 0)
        d = site(g)["d"]
        assert not set(d[c]) & set(d[ca]) and not (set(d[c]) | set(d[ca])) & set(d[te]) and abs(w.sum() - 1) < 1e-9
        print(g, len(site(g)["y"]), "samples", d.max() + 1, "drives,", len(set(d[te])), "test drives, slope", round(site(g)["slope"], 2))


if __name__ == "__main__":
    {"check": check, "tune": tune, "test": test}[sys.argv[1]]()

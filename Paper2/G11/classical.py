"""SIMULATED. PROTOCOL.md. python3 classical.py feats | tune <kernel|gp> <0|6|25> | pick | test <biratnagar|pokhara>"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / d) for d in ("G10", "G9", "G8", "G4")]
os.environ["G4_DAMAGE"] = "gps3"
import feats  # noqa: E402
import g10  # noqa: E402,F401  names of the Pokhara areas
import g9  # noqa: E402
import s1  # noqa: E402

sys.path.insert(0, str(H.parents[1] / "Week16"))
import search  # noqa: E402  safe search: an infinite cutoff reads all beams

K = 256
STEP = np.deg2rad(120 / (K - 1))
RB = np.array([60, 120])
N0 = 200  # settings per family


def bins(t, q):
    """Class of a user (map visibility and distance) and direction in beams."""
    a = np.arcsin(np.clip(t["ul"][q], -1, 1))
    return (t["vis"][q] == 0) * 3 + np.searchsorted(RB, t["r"][q]), np.clip((a + np.pi / 3) / STEP, 0, K - 1), a


def dB(P):
    return 10 * np.log10(P / P.max(1, keepdims=True))


def load(c, i):
    z = np.load(feats.OUT / feats.CITIES[c] / f"g4_bs{i}gps3.npz")
    return {k: z[k] for k in ("P", "xy", "tile", "los", "vis", "r", "ul")} | {"name": (c, i)}


def prior():
    """Mean beam profile around the user's direction, training cities only: class x offset, linear and dB, equal weight per tower."""
    S, n = np.zeros((2, 6, 2 * K - 1)), np.zeros((6, 2 * K - 1))
    for c, i in g9.towers("train"):
        t = load(c, i)
        q = np.arange(len(t["P"]))
        k, b, _ = bins(t, q)
        o = np.arange(K)[None] - np.round(b).astype(int)[:, None] + K - 1
        d = np.maximum(dB(t["P"]), -30)
        w = np.full(o.shape, 1 / len(q))
        for j, v in enumerate((10 ** (d / 10), d)):
            np.add.at(S[j], (k[:, None], o), v * w)
        np.add.at(n, (k[:, None], o), w)
    m = n.sum(1, keepdims=True)
    a = S.sum(2, keepdims=True) / m[None]
    M = (S + 1e-3 * a) / (n + 1e-3)
    g = np.exp(-.5 * (np.arange(-6, 7) / 2) ** 2)
    M = np.stack([[np.convolve(np.pad(r, 6, mode="edge"), g / g.sum(), "valid") for r in x] for x in M])
    np.save(H / "prior.npy", M.astype(np.float32))


def smooth(X, s):
    if not s:
        return X
    x = np.arange(-3 * s, 3 * s + 1)
    g = np.exp(-.5 * (x / s) ** 2)
    f = np.fft.rfft(np.pad(X, ((0, 0), (3 * s, 3 * s)), mode="edge"), 512, axis=1) * np.fft.rfft(g / g.sum(), 512)
    return np.fft.irfft(f, 512, axis=1)[:, 6 * s:6 * s + K]


def draw(fam, g):
    """One random setting."""
    lu = lambda a, b: float(np.exp(g.uniform(np.log(a), np.log(b))))  # noqa: E731
    h = dict(lr=lu(5, 150), lt=lu(3, 60), v=float(g.choice([0, .5, 1, 2, 4])), sm=int(g.choice([0, 1, 2, 4])), tv=float(g.choice([0, .5, 1])), tb=float(g.choice([0, 0, .5, 1])))
    if fam == "kernel":
        return h | dict(fam=fam, tail=float(g.choice([0, .5, 1, 2])), n0=lu(.003, 3), gam=float(g.choice([.3, .5, 1, 2])))
    return h | dict(fam=fam, floor=float(g.choice([10, 15, 20, 30])), noise=lu(.02, 2), p=float(g.choice([1, 2])))


def score(h, M, t, c, q):
    """Scores of all beams for the users q, given the local sweeps c."""
    kq, bq, aq = bins(t, q)
    off = lambda b: np.arange(K)[None] - np.round(b).astype(int)[:, None] + K - 1  # noqa: E731
    ker = h["fam"] == "kernel"
    base = lambda k, b: M[0][k[:, None], off(b)] ** h["gam"] if ker else np.maximum(M[1][k[:, None], off(b)], -h["floor"])  # noqa: E731
    m = base(kq, bq)
    if not len(c):
        return m
    kc, bc, ac = bins(t, c)
    Y = dB(t["P"][c].astype(float))
    Y = 10 ** (np.maximum(Y, -30) / 10 * h["gam"]) if ker else np.maximum(Y, -h["floor"])
    Y = smooth(Y, h["sm"])

    def gap(r1, a1, k1, r2, a2, k2):
        dr, da = r1[:, None] - r2[None], (a1[:, None] - a2[None]) * np.minimum(r1[:, None], r2[None])
        return (dr / h["lr"]) ** 2 + (da / h["lt"]) ** 2, (k1[:, None] // 3) != (k2[None] // 3)
    d2, x = gap(t["r"][q], aq, kq, t["r"][c], ac, kc)
    turn = np.where(kq >= 3, h["tv"], h["tb"])
    if ker:
        W = (np.exp(-d2 / 2) if not h["tail"] else (1 + d2) ** -h["tail"]) * np.exp(-h["v"] * x)
        R = Y
    else:
        f = lambda d2, x: np.exp(-(d2 ** .5 if h["p"] == 1 else d2 / 2) - h["v"] * x)  # noqa: E731
        d3, x3 = gap(t["r"][c], ac, kc, t["r"][c], ac, kc)
        W = np.linalg.solve(f(d3, x3) + h["noise"] * np.eye(len(c)), f(d2, x).T).T
        R = Y - base(kc, bc)
    S = W @ R
    j = np.flatnonzero(turn > 0)
    if len(j):  # profiles turned with the user's direction
        o = np.clip(np.arange(K)[None, None] - np.round(bq[j][:, None] - bc[None]).astype(int)[..., None], 0, K - 1)
        T = np.einsum("qc,qcb->qb", W[j], R[np.arange(len(c))[None, :, None], o])
        S[j] += turn[j][:, None] * (T - S[j])
    return (S + h["n0"] * m) / (W.sum(1, keepdims=True) + h["n0"]) if ker else m + S


def one(a):
    """All settings on one tower: readings and misses, settings x splits."""
    (c, i), hs, nc, seed, n = a
    t, M = load(c, i), np.load(H / "prior.npy")
    o = np.zeros((len(hs), n, 2))
    for s, (cx, ca, te) in enumerate(s1.splits(t, seed, n)):
        q = np.r_[ca, te]
        P = t["P"][q].astype(float)
        E = search.climb(P)
        for j, h in enumerate(hs):
            m, r, _ = safe(P, score(h, M, t, cx[:nc], q), E)
            o[j, s] = r.mean(), m.mean()
    return o


def safe(P, pred, E, w=256):
    """Misses, readings and whether the cutoff was infinite, for the 19 + test users in P. w = 64: every 4th beam only."""
    rk = search.order(pred)
    q, n, loss = search.evaluate(P, rk, search.outcomes(P, rk, E), w)
    return loss > 1, n, np.isinf(q)


def tune(fam, nc):
    t0 = time.time()
    g = np.random.default_rng([11, fam == "gp", nc])
    hs, T = [draw(fam, g) for _ in range(N0)], g9.towers("train")
    with ProcessPoolExecutor(4) as ex:
        a = np.stack(list(ex.map(one, [(t, hs, nc, 77, 3) for t in T])), 1)
        top = np.argsort(a[..., 0].mean((1, 2)))[:15]
        b = np.stack(list(ex.map(one, [(t, [hs[j] for j in top], nc, 78, 12) for t in T])), 1)
    m = b[..., 0].mean((1, 2))
    j = int(m.argmin())
    r = dict(fam=fam, nc=nc, readings=float(m[j]), miss=float(b[j, ..., 1].mean()), spread=[float(v) for v in np.sort(m)[[0, 7, 14]]], random_median=float(np.median(a[..., 0].mean((1, 2)))), setting=hs[top[j]])
    (H / f"tuned_{fam}_{nc}.json").write_text(json.dumps(r, indent=1) + "\n")
    print(json.dumps(r), round(time.time() - t0), "s", flush=True)


FREE = -np.array([int(f"{b:08b}"[::-1], 2) for b in range(K)], float)


def judge(a):
    """One tower and split: methods x two searches x (miss, readings, infinite)."""
    P, S = a
    E = search.climb(P)
    return [[[f(v) for f, v in zip((np.mean, np.mean, float), safe(P, z, E, w))] for w in (256, 64)] for z in S]


def test(where):
    import models as M_
    import torch
    from r3 import Mean
    C, seed = ((("g9_biratnagar",), 5) if where == "biratnagar" else (tuple(f"g10_{a}" for a in g10.areas()), 10))
    M, F = np.load(H / "prior.npy"), {(f, nc): json.load(open(H / f"tuned_{f}_{nc}.json")) for f in ("kernel", "gp") for nc in s1.CTX}

    def net(nm):
        o = []
        for s in range(3):
            o.append(s1.make(nm))
            o[-1].load_state_dict(torch.load(s1.CK / f"g9_{nm}_{s}.pt", weights_only=True))
        return Mean(o).to(M_.DEV).eval()
    nets = {"Ray2": net("Ray2"), "Ray2 no map": net("Ray2-nomap")}
    names = ["Free", "Point", "Lookup", "Hybrid", "kernel", "gp", *nets]
    T, J = [(c, i) for c in C for i in range(3)], []
    with ProcessPoolExecutor(4) as ex:
        for c, i in T:
            t = M_.load(c, i)
            for cx, ca, te in s1.splits(t, seed, 100):
                q = np.r_[ca, te]
                for nc in s1.CTX:
                    S = [np.repeat(FREE[None], len(q), 0), *s1.simple(t, cx[:nc], q).values()]
                    S += [score(F[f, nc]["setting"], M, t, cx[:nc], q) for f in ("kernel", "gp")]
                    S += [M_.predict(m, t, q, cx[:nc]) for m in nets.values()]
                    J.append(ex.submit(judge, (t["P"][q].astype(float), [s.astype(np.float32) for s in S])))
        R = np.array([j.result() for j in J]).reshape(len(T), 100, len(s1.CTX), len(names), 2, 3)
    np.savez_compressed(H / f"result_{where}.npz", R=R.astype(np.float32), names=names, towers=[f"{c}_{i}" for c, i in T], sweeps=s1.CTX)
    n = len(T)
    ix = np.random.default_rng(0).integers(0, n, (10000, n))
    L = [f"{where}, 3 m error. SIMULATED. {n} towers, safe search (infinite cutoff reads all 256)"]
    for w, title in enumerate(("NESTED search (main)", "EVERY 4TH BEAM only (corrected G9/G10)")):
        L.append(title)
        for k, nc in enumerate(s1.CTX):
            A = {m: R[:, :, k, z, w] for z, m in enumerate(names)}
            best = min(("kernel", "gp"), key=lambda f: F[f, nc]["readings"])
            L.append(f"{nc:2d} sweeps: " + " ".join(f"{m} {a[..., 1].mean():.1f} (miss {a[..., 0].mean():.3f})" for m, a in A.items()) + f"; infinite {A['Ray2'][..., 2].mean():.3f}; classical rival: {best}")
            X = A["Ray2"][..., 1].mean(1)
            for f in ("Free", "Point", "Hybrid", "kernel", "gp"):
                Y = A[f][..., 1].mean(1)
                lo, hi = np.percentile(1 - X[ix].mean(1) / Y[ix].mean(1), [2.5, 97.5])
                L.append(f"   Ray2 against {f}{' (rival)' * (f == best)}: {1 - X.mean() / Y.mean():+.1%} [{lo:+.1%}, {hi:+.1%}], fewer at {(X < Y).sum()}/{n} | Ray2 " + " ".join(f"{v:.1f}" for v in X) + f" | {f} " + " ".join(f"{v:.1f}" for v in Y))
    (H / f"result_{where}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "feats":
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(feats.tower, [(c, i, "gps3") for c, i in g9.towers("train")]))
        prior()
        print("prior", np.load(H / "prior.npy").shape)
    if a[1] == "speed":
        t0 = time.time()
        g = np.random.default_rng(0)
        for f in ("kernel", "gp"):
            o = one((("g9_paris", 0), [draw(f, g) for _ in range(20)], 25, 1, 2))
            print(f, o[..., 0].mean(1).round(1), round((time.time() - t0) / 40 * 1000), "ms each")
            t0 = time.time()
    if a[1] == "tune":
        tune(a[2], int(a[3]))
    if a[1] == "test":
        test(a[2])

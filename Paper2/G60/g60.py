"""PROTOCOL.md. python3 Paper2/G60/g60.py   SIMULATED only."""
import json
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / "G55"), str(P2 / "G33")]
import data64 as D  # noqa: E402
import g55c as T  # noqa: E402

K, STEPS = 64, 32
SHIFT = np.arange(-4, 5)
g = np.random.default_rng(60)
SET = [dict(lr=float(np.exp(g.uniform(np.log(2), np.log(40)))), lt=float(np.exp(g.uniform(np.log(1), np.log(12)))), sd=float(g.uniform(.3, 2.5)),
            noise=float(g.uniform(0, 1.5)), lw=float(g.choice([0, .03, .1])), c=float(g.choice([0, .1, .3, 1])), pull=float(g.uniform(.3, 1))) for _ in range(24)]


def profiles(t, h, rng):
    """Whole profiles (dB below their own best) and weights for every user: users x N x 64, users x N"""
    cr, r = t["cr"], t["r"]
    pc, pq = t["ca"] / D.STEP + 31.5, t["a"] / D.STEP + 31.5
    off = np.median(t["cV"].argmax(1) - pc)
    pc, pq = pc + off, pq + off
    o = np.arange(K) - np.round(pq[:, None] - pc[None]).astype(int)[..., None]
    o = np.clip(o[:, :, None] - SHIFT[None, None, :, None], 0, K - 1)  # user x sweep x shift x beam
    X = t["cV"][np.arange(len(cr))[None, :, None, None], o]
    X = X + h["noise"] * rng.standard_normal(X.shape[1:])[None]
    da = np.radians(t["a"][:, None] - t["ca"][None]) * np.minimum(r[:, None], cr[None])
    w = (1 + ((r[:, None] - cr[None]) / h["lr"]) ** 2 + (da / h["lt"]) ** 2) ** -2.
    w = w[..., None] * np.exp(-.5 * (SHIFT / h["sd"]) ** 2)
    n = len(r)
    X = X.reshape(n, -1, K)
    return (X.max(-1, keepdims=True) - X).astype(np.float32), (w.reshape(n, -1) / w.sum((1, 2))[:, None]).astype(np.float32)


def pull(L, w, p, a):
    """Move weights so that the chance of a good beam follows p."""
    G = (L <= 1).astype(np.float32)
    m = G.sum(-1)
    for _ in range(6):
        q = np.einsum("un,unb->ub", w, G) + 1e-3
        w = w * np.exp(a * np.einsum("unb,ub->un", G, np.log((p + 1e-3) / q)) / m)
        w = w / w.sum(1, keepdims=True)
    return w


def cover(L, w, lw, tie):
    """Greedy order and the weight still missed after each pick."""
    n, u = len(L), np.arange(len(L))
    R = (L > 1) + lw * np.minimum(L, 10)
    best = np.full(L.shape[:2], 1 + 10 * lw, np.float32)
    missed, done = np.ones(L.shape[:2], bool), np.zeros((n, K), bool)
    order, q = [], []
    for _ in range(STEPS):
        gain = np.einsum("un,unb->ub", w, np.maximum(best[..., None] - R, 0)) + 1e-6 * tie
        b = np.where(done, -1, gain).argmax(1)
        done[u, b] = True
        best = np.minimum(best, R[u, :, b])
        missed &= L[u, :, b] > 1
        order.append(b), q.append((w * missed).sum(1))
    rest = np.where(done, -1, tie).argsort(1)[:, ::-1][:, :K - STEPS]
    return np.c_[np.stack(order, 1), rest], np.c_[np.stack(q, 1), np.repeat(q[-1][:, None], K - STEPS, 1)]


def res(t, q, o, common=False):
    d, n, _ = T.oneround(t, q, o)[int(common)]
    return (d > 1).mean(), n.mean(), d.mean()


def job(a):
    i, j = a
    m = pickle.load(open(P2 / "G55/m_V3_all.pkl", "rb"))
    s = json.load(open(P2 / "G55/h_V3_all.json"))["setting"]
    t = D.task(D.raw(D.names(True)[i]), [60, i, j], nt=80)
    F, u, p = T.prepare(m, t)
    length = lambda o: np.minimum.accumulate(T.prob(m["prefix"], T.prefix(p, o, u)), 1)  # noqa: E731
    o = T.greedy(p, s["c"], s["w"])
    q = length(o)
    out = np.zeros((3, len(SET), 3))
    pen = np.arange(1, K + 1) / K
    for x, h in enumerate(SET):
        L, w = profiles(t, h, np.random.default_rng([61, i, j]))
        tie = np.einsum("un,unb->ub", w, (L <= 1).astype(np.float32)) - 1e-3 * np.einsum("un,unb->ub", w, L)
        tie = tie - tie.min(1, keepdims=True)
        a1, q1 = cover(L, w, h["lw"], tie)
        out[0, x] = res(t, q1 - h["c"] * pen, a1)
        a2, q2 = cover(L, pull(L, w, p, h["pull"]), h["lw"], p)
        assert (np.sort(a1, 1) == np.arange(K)).all() and (np.sort(a2, 1) == np.arange(K)).all()
        out[1, x] = res(t, q2 - h["c"] * pen, a2)
        out[2, x] = res(t, length(a2), a2)
    return np.array([res(t, q, o), res(t, q, o, True)]), out


if __name__ == "__main__":
    t0, N = time.time(), D.names(True)
    J = [(i, j) for i in range(15) for j in range(4)]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(job, J))
    B, C = np.array([r[0] for r in R]), np.array([r[1] for r in R])
    np.savez(H / "results.npz", rival=B, cand=C)
    city = np.array([N[i][:-2] for i, _ in J])
    U = np.unique(city)
    by = lambda x: np.array([x[city == c].mean(0) for c in U])  # noqa: E731
    b, c = by(B), by(C)
    f = lambda v: f"cost {14 + v[:, 1].mean():.2f} misses {100 * v[:, 0].mean():.2f}% readings by city {v[:, 1].round(2)}"  # noqa: E731
    out = ["SIMULATED, 15 development towers, 60 tasks. " + " ".join(U), "T own length     " + f(b[:, 0]), "T common length  " + f(b[:, 1])]

    def nested(arms):
        v, k = [], []
        for i in range(5):
            z = np.delete(c, i, 0)[:, arms].mean(0)
            s = np.where(z[..., 0] <= .1, z[..., 1], z[..., 1] + 100)
            a, x = np.unravel_index(s.argmin(), s.shape)
            v.append(c[i, arms[a], x]), k.append(("M H HT".split()[arms[a]], int(x)))
        return np.array(v), k
    for nm, arms in (("M", [0]), ("H", [1]), ("HT", [2]), ("CHOSEN", [0, 1, 2])):
        v, k = nested(arms)
        out.append(f"{nm:16s} {f(v)} chosen {k}")
    ratio = (14 + v[:, 1].mean()) / (14 + b[:, 0, 1].mean()) - 1
    out.append(f"best setting picked with hindsight, cost by arm: {(14 + c[..., 1].mean(0).min(1)).round(2)}")
    out.append(f"GATE {'MET' if ratio <= -.05 and v[:, 0].mean() <= .1 else 'FAILED'}: cost {100 * ratio:+.1f}% against T own length")
    (H / "summary.txt").write_text("\n".join(out) + "\n")
    print(*out, round(time.time() - t0), sep="\n")

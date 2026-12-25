"""SIMULATED. Rivals. Sequential classical rival: a Bayesian vote of local sweeps (as they are and turned to the user's direction) and typical
profiles of training cities, reweighted by how well each agrees with the readings so far. python3 rivals.py lib <dev|final> | tune <dev|final>"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import data
import classical as cl
from data import K

TMAX = 72
FLOOR = -30.


def library(use, per=40, seed=0):
    """Profiles of training users, stored relative to the user's direction (offset by K): dB, best power, class."""
    C = [c for c in data.SN + data.US if use == "final" or c not in data.DEV_CITIES]
    X, p, k = [], [], []
    for c, i in data.towers(C):
        t = data.load(c, i)
        q = np.random.default_rng([seed, i]).choice(len(t["r"]), per, replace=False)
        kk, b, _ = cl.bins(t, q)
        o = np.full((per, 2 * K - 1), FLOOR, np.float32)
        ix = np.arange(K)[None] - np.round(b).astype(int)[:, None] + K - 1
        np.put_along_axis(o, ix, np.maximum(t["dB"][q], FLOOR), 1)
        X.append(o), p.append(t["pk"][q]), k.append(kk)
    np.savez_compressed(data.H / f"lib_{use}.npz", X=np.concatenate(X).astype(np.float16), pk=np.concatenate(p), k=np.concatenate(k))


def draw(g):
    lu = lambda a, b: float(np.exp(g.uniform(np.log(a), np.log(b))))  # noqa: E731
    return dict(lr=lu(5, 150), lt=lu(3, 60), v=float(g.choice([0, .5, 1, 2])), tail=float(g.choice([.5, 1, 2])), turn=float(g.choice([0, .25, .5])), prior=lu(.003, 3),
                sig=lu(1.5, 12), sigp=lu(3, 30), cap=float(g.choice([1, 2, 4, 8, 99])), mix=lu(1e-4, 3e-2), sm=int(g.choice([0, 1, 2])), gam=float(g.choice([.5, 1, 2])))


def run(h, L, t, c, q, T=TMAX, noise=0., seed=0):
    """Plays the search for users q: is the best reading good after 1..T reads, and the rule's miss chance."""
    n = len(q)
    kq, bq, aq = cl.bins(t, q)
    V = t["dB"][q] + t["pk"][q][:, None]
    N = V + np.random.default_rng(seed).normal(0, noise, V.shape) if noise else V
    good = t["dB"][q] >= -1
    # members: M profiles per user as (user, member, K) absolute dB over the floor, and log prior weight
    W, Z = [], []
    if len(c):
        kc, bc, ac = cl.bins(t, c)
        dr, da = t["r"][q][:, None] - t["r"][c][None], (aq[:, None] - ac[None]) * np.minimum(t["r"][q][:, None], t["r"][c][None])
        d2 = (dr / h["lr"]) ** 2 + (da / h["lt"]) ** 2
        lw = -h["tail"] * np.log1p(d2) - h["v"] * ((kq[:, None] // 3) != (kc[None] // 3))
        Y = np.maximum(t["dB"][c], FLOOR) + t["pk"][c][:, None]
        W.append(lw + np.log(1 - h["turn"] + 1e-9)), Z.append(np.broadcast_to(Y[None], (n, *Y.shape)))
        if h["turn"]:
            o = np.clip(np.arange(K)[None, None] - np.round(bq[:, None] - bc[None]).astype(int)[..., None], 0, K - 1)
            W.append(lw + np.log(h["turn"])), Z.append(Y[np.arange(len(c))[None, :, None], o])
    g = np.random.default_rng(1)
    A, w0 = np.empty((n, 40, K), np.float32), np.full((n, 40), np.log(h["prior"] / 40))
    for u in range(n):
        j = g.choice(L["at"][kq[u]], 40)
        A[u] = L["X"][j, K - 1 - int(round(bq[u])):2 * K - 1 - int(round(bq[u]))] + L["pk"][j, None]
    W.append(w0), Z.append(A)
    Z, lw = np.concatenate(Z, 1).astype(np.float32), np.concatenate(W, 1)
    G = np.exp(np.minimum(Z - Z.max(2, keepdims=True) + 1, 0) * h["gam"])  # softened "within 1 dB"
    if h["sm"]:
        G = np.stack([np.roll(G, s, 2) * np.exp(-.5 * (s / h["sm"]) ** 2) for s in range(-2 * h["sm"], 2 * h["sm"] + 1)]).max(0)
    r = np.arange(n)
    dead = np.zeros((n, K), bool)
    top, tb = np.full(n, -99.), np.zeros(n, int)
    ll = np.zeros_like(lw)
    ok, s = np.zeros((n, T), bool), np.zeros((n, T))
    pkm = Z.max(2)
    for i in range(T):
        # evidence: squared error per reading, bounded; a member whose peak lies above what is left to find also speaks for a miss
        a = lw + ll
        w = np.exp(a - a.max(1, keepdims=True))
        w /= w.sum(1, keepdims=True)
        p = np.einsum("nm,nmk->nk", w, G) + h["mix"]
        p[dead] = -1
        b = p.argmax(1)
        dead[r, b] = True
        v = N[r, b]
        up = v > top
        top, tb = np.where(up, v, top), np.where(up, b, tb)
        ll -= np.minimum((Z[r, :, b] - v[:, None]) ** 2 / (2 * h["sig"] ** 2), h["cap"])
        a = lw + ll
        w = np.exp(a - a.max(1, keepdims=True))
        w /= w.sum(1, keepdims=True)
        gb = np.exp(np.minimum(Z[r, :, tb] - pkm + 1, 0) * h["gam"])
        hi = 1 / (1 + np.exp(-np.clip((pkm - top[:, None] - 1) / h["sigp"] * 4, -50, 50)))
        left = np.where(dead[:, None], 0, G).max(2)  # is this member's peak still unread
        ok[:, i] = good[r, tb]
        s[:, i] = (w * left * (1 - gb * (1 - hi) * .999) * (.5 + .5 * hi)).sum(1) + 1e-6 * (T - i)
    return ok, s


def lib(use):
    z = np.load(data.H / f"lib_{use}.npz")
    k = z["k"]
    return dict(X=z["X"].astype(np.float32), pk=z["pk"], at=[np.flatnonzero(k == j) if (k == j).any() else np.arange(len(k)) for j in range(6)])


def one(a):
    (c, i), hs, nc, seed, n, use, nt = a
    t, L = data.load(c, i, "gps3" if data.path(c, i, "gps3").exists() else "gps2"), lib(use)
    o = np.zeros((len(hs), n, 2))
    for s, (cx, ca, te) in enumerate(data.splits(t, seed, n, nt)):
        for j, h in enumerate(hs):
            m, k, _ = data.stop(*run(h, L, t, cx[:nc], np.r_[ca, te]))
            o[j, s] = m.mean(), k.mean()
    return o


def tune(use, nc=25, n0=160):
    t0, g = time.time(), np.random.default_rng([28, nc])
    C = [c for c in data.SN + data.US if use == "final" or c not in data.DEV_CITIES]
    T = [x for x in data.towers(C) if len(np.unique(np.load(data.path(*x, ''))['tile'])) >= 90]  # enough places for test users
    T = [T[j] for j in g.permutation(len(T))[:24]]
    hs = [draw(g) for _ in range(n0)]
    with ProcessPoolExecutor(3) as ex:
        a = np.stack(list(ex.map(one, [(t, hs, nc, 77, 1, use, 60) for t in T])), 1)[..., 1].mean((1, 2))
        top = np.argsort(a)[:12]
        b = np.stack(list(ex.map(one, [(t, [hs[j] for j in top], nc, 78, 5, use, 80) for t in T])), 1)
    m = b[..., 1].mean((1, 2))
    r = dict(nc=nc, readings=float(m.min()), miss=float(b[m.argmin(), ..., 0].mean()), median=float(np.median(a)), best=[float(x) for x in np.sort(m)[:5]], setting=hs[top[m.argmin()]])
    (data.H / f"tuned_seq_{use}_{nc}.json").write_text(json.dumps(r, indent=1) + "\n")
    print(json.dumps(r), round(time.time() - t0), "s")


if __name__ == "__main__":
    if sys.argv[1] == "lib":
        library(sys.argv[2])
    if sys.argv[1] == "tune":
        tune(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 25)
    if sys.argv[1] == "speed":
        t0 = time.time()
        g = np.random.default_rng(0)
        print(one((("g9_nairobi", 0), [draw(g) for _ in range(12)], 25, 1, 1, "dev", 60))[:, 0].round(2), (time.time() - t0) / 12)

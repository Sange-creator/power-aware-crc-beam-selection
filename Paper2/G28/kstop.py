"""SIMULATED. Rival: kernel order of G11, climb as you go, and a learned stop per user (boosted trees on simple features, no network).
python3 kstop.py fit <dev|final>"""
import json
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import data
import classical as cl  # noqa: E402  found through data
from data import K

TMAX = 72


def setting(nc):
    return json.loads((cl.H / f"tuned_kernel_{min((0, 6, 25), key=lambda v: abs(v - nc))}.json").read_text())["setting"]


def run(t, c, q, T=TMAX, noise=0., seed=0):
    """Order of reads, whether the best so far is good, and the features after each read."""
    n, r = len(q), np.arange(len(q))
    Z = cl.score(setting(len(c)), np.load(cl.H / "prior.npy"), t, c, q)
    Z = Z / Z.sum(1, keepdims=True)
    rk = cl.search.order(Z)
    pos = np.argsort(rk, 1)  # place of each beam in the order
    V = t["dB"][q] + t["pk"][q][:, None]
    N = V + np.random.default_rng(seed).normal(0, noise, V.shape) if noise else V
    good = t["dB"][q] >= -1
    kq, bq, aq = cl.bins(t, q)
    if len(c):
        d = np.hypot(t["r"][q][:, None] - t["r"][c][None], (aq[:, None] - np.arcsin(np.clip(t["ul"][c], -1, 1))[None]) * np.minimum(t["r"][q][:, None], t["r"][c][None]))
        w = 1 / (1 + (d / 15) ** 2)
        ep, near = (w * t["pk"][c][None]).sum(1) / w.sum(1), d.min(1)
        sp = np.sqrt((w * (t["pk"][c][None] - ep[:, None]) ** 2).sum(1) / w.sum(1))
    else:
        ep, near, sp = np.full(n, np.nan), np.full(n, 300.), np.full(n, np.nan)
    read = np.zeros((n, K + 2), bool)
    read[:, [0, -1]] = True  # edges count as read
    top, tb = np.full(n, -99.), np.zeros(n, int)
    sec = np.full(n, 0.)
    ok, F = np.zeros((n, T), bool), np.zeros((n, T, 15), np.float32)
    since, cur = np.zeros(n), np.zeros(n, int)
    seq = pos.astype(float)
    left = np.ones(n)
    for i in range(T):
        lo, hi = ~read[r, tb], ~read[r, tb + 2]  # neighbours of the best (index shifted by one)
        nb = (lo | hi) & (i > 0)
        go = np.where(read[:, 1:-1], 1e9, seq).argmin(1)
        a, b = np.where(tb > 0, pos[r, tb - 1], 1e9), np.where(tb < K - 1, pos[r, np.minimum(tb + 1, K - 1)], 1e9)
        b_ = np.where(lo & (~hi | (a < b)), tb - 1, tb + 1)
        x = np.where(nb, b_, go)
        read[r, x + 1] = True
        left -= Z[r, x]
        v = N[r, x]
        up = v > top
        since = np.where(up, 0, since + 1)
        top, tb = np.where(up, v, top), np.where(up, x, tb)
        sec = np.maximum(sec, v)
        ok[:, i] = good[r, tb]
        zu = np.where(read[:, 1:-1], 0, Z)
        un = ~read[r, tb] | ~read[r, tb + 2]
        gap = (read[:, 1:-1]).sum(1)
        F[:, i] = np.stack([np.full(n, np.log1p(i)), top, top - ep, sp, np.log(near + 1), np.log(Z[r, tb] + 1e-6), np.log(zu.max(1) + 1e-6), left, un, since, kq % 3, kq // 3, np.log(Z.max(1)), np.abs(tb - bq) / 50, gap], 1)
    return ok, F


def rows(a):
    (c, i), seed, n = a
    t = data.load(c, i)
    X, Y = [], []
    g = np.random.default_rng([seed, i, len(c)])
    for s in range(n):
        for kind in (25, 25, int(g.choice([0, 6]))):
            u = data.load(c, i)
            sig = float(g.choice([2, 3, 4]))
            xy = u["xy"] + g.normal(0, sig, u["xy"].shape)
            h2 = np.median((u["xy"][:, 1] / u["ul"]) ** 2 - u["r"] ** 2)
            u["r"] = np.hypot(*xy.T)
            u["ul"] = xy[:, 1] / np.sqrt(u["r"] ** 2 + max(h2, 0))
            cx, ca, te = data.splits(u, int(g.integers(1 << 30)), 1, 60)[0]
            q = np.r_[ca, te]
            ok, F = run(u, cx[:kind], q)
            k = np.unique(np.r_[np.arange(6), g.integers(0, TMAX, 10)])
            X.append(F[:, k].reshape(-1, F.shape[2])), Y.append(~ok[:, k].ravel())
    return np.concatenate(X), np.concatenate(Y)


def fit(use):
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    C = [c for c in data.SN + data.US if use == "final" or c not in data.DEV_CITIES]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(rows, [(t, 5, 3) for t in data.towers(C)]))
    X, Y = np.concatenate([x for x, _ in R]), np.concatenate([y for _, y in R])
    m = H(max_iter=250, learning_rate=.05, max_leaf_nodes=24, min_samples_leaf=200, l2_regularization=1.).fit(X, Y)
    pickle.dump(m, open(data.H / f"kstop_{use}.pkl", "wb"))
    print(len(X), "states; miss share", Y.mean().round(3), "log loss", -np.log(np.where(Y, *m.predict_proba(X).T[::-1])).mean().round(3))


def chance(m, F):
    n, T, k = F.shape
    return m.predict_proba(F.reshape(-1, k))[:, 1].reshape(n, T)


def cost(ok, s, beta, full=None, detail=False, batch=1):
    """Calibrated reads when long searches are also cut by count: the family between per-user stopping and one length for all."""
    s = np.clip(s, 1e-6, 1 - 1e-6)
    m, k, lam = data.stop(ok, np.log(s / (1 - s)) - beta * batch * np.arange(1, s.shape[1] + 1), full=full)
    k = np.where(k < K, k * batch, K) if batch > 1 else k
    return (m, k, lam) if detail else (m.mean(), k.mean())


def full_scan(t, q, noise, seed):
    """Does the strongest of all 256 noisy readings lie within 1 dB of the best?"""
    N = t["dB"][q] + np.random.default_rng(seed).normal(0, noise, (len(q), K)) if noise else t["dB"][q]
    return t["dB"][q][np.arange(len(q)), N.argmax(1)] >= -1


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        fit(sys.argv[2])
    if sys.argv[1] == "show":
        m = pickle.load(open(data.H / "kstop_dev.pkl", "rb"))
        B = (0, .02, .05, .1, .2, .4, .8, 100)
        for c in data.DEV_CITIES:
            o = []
            for _, i in data.towers((c,)):
                t = data.load(c, i, "gps3")
                for a, ca, te in data.splits(t, 280, 8, 150):
                    ok, F = run(t, a, np.r_[ca, te])
                    s = chance(m, F)
                    o.append([cost(ok, s, b) for b in B])
            print(f"{c:14s}", " ".join(f"b{b}: {x[1]:.1f}/{x[0]:.3f}" for b, x in zip(B, np.mean(o, 0))), flush=True)

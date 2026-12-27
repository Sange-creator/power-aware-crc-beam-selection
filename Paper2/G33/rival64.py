"""BeamCount-64 (PROTOCOL.md): belief over (best beam, its strength) with counted statistics and a learned stop. No network, SIMULATED training towers only.
Rebuilt from ../G28/beamcount.py and the kernel of ../G12/real.py. python3 rival64.py table | tune <shard> <seconds> | states <0..2> | fit"""
import json
import pickle
import sys
import time

import numpy as np
import torch

import data64 as D
from data64 import H, K, STEP
from net64 import DEV

NA, NV, TMAX = 40, 80, 48  # best beam in 1 dB, reading in 0.5 dB
EDGE = np.r_[np.arange(0, 17), 20, 24, 32, 48]
OFF = np.searchsorted(EDGE, np.arange(K), "right") - 1
ZE = np.array([-1.2, -.6, -.3])  # log10 of the kernel score over its maximum
f32 = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32, device=DEV)  # noqa: E731
BASE = dict(lr=20., lt=6., tail=1., n0=.1, kg=1., turn=.5, sm=1, gam=2., sa=3., temp=.7, nov=4., mix=1e-3, tz=.5)


def draw(g):
    lu = lambda a, b: float(np.exp(g.uniform(np.log(a), np.log(b))))  # noqa: E731
    return dict(lr=lu(2, 150), lt=lu(.5, 60), tail=float(g.choice([.5, 1, 2])), n0=lu(.003, 3), kg=float(g.choice([.5, 1, 2, 4])), turn=float(g.choice([0, .5, 1])), sm=int(g.choice([0, 1, 2])),
                gam=lu(.7, 8), sa=lu(1, 10), temp=lu(.1, 1.5), nov=lu(.5, 30), mix=lu(1e-5, 1e-2), tz=float(g.choice([0, .3, .6, 1])))


def beam(a):
    return np.clip(a / STEP + 31.5, 0, K - 1)


def score(h, M, t):
    """Kernel average of the local sweeps, as they are and turned with the user, over the mean pattern of the training cities."""
    b = beam(t["a"])
    off = lambda x: np.arange(K)[None] - np.round(x).astype(int)[:, None] + K - 1  # noqa: E731
    m = M[off(b)] ** h["kg"]
    if not len(t["cr"]):
        return m / m.sum(1, keepdims=True)
    cb = beam(t["ca"])
    Y = 10 ** ((t["cV"] - t["cV"].max(1, keepdims=True)) / 10 * h["kg"])
    if h["sm"]:
        x = np.arange(-3 * h["sm"], 3 * h["sm"] + 1)
        w = np.exp(-.5 * (x / h["sm"]) ** 2)
        Y = np.stack([np.convolve(np.pad(v, 3 * h["sm"], mode="edge"), w / w.sum(), "valid") for v in Y])
    r1, r2 = t["r"][:, None], t["cr"][None]
    d2 = ((r1 - r2) / h["lr"]) ** 2 + (np.radians(t["a"][:, None] - t["ca"][None]) * np.minimum(r1, r2) / h["lt"]) ** 2
    W = (1 + d2) ** -h["tail"]
    S = W @ Y
    if h["turn"]:
        o = np.clip(np.arange(K)[None, None] - np.round(b[:, None] - cb[None]).astype(int)[..., None], 0, K - 1)
        S = S + h["turn"] * (np.einsum("qc,qcb->qb", W, Y[np.arange(len(cb))[None, :, None], o]) - S)
    Z = np.maximum((S + h["n0"] * m) / (W.sum(1, keepdims=True) + h["n0"]), 1e-9)
    return Z / Z.sum(1, keepdims=True)


def zbin(Z):
    return np.searchsorted(ZE, np.log10(Z / Z.max(1, keepdims=True)))


def pool():
    return [D.raw(n) for n in D.names(False)]


def table():
    P, S, n = pool(), np.zeros(2 * K - 1), np.zeros(2 * K - 1)
    L = [(j, r) for j in range(len(P)) for r in range(6)]
    for j, r in L:
        t = D.task(P[j], [41, j, r])
        o = np.arange(K)[None] - np.round(beam(t["a"])).astype(int)[:, None] + K - 1
        np.add.at(S, o, 10 ** (t["dB"] / 10) / len(o)), np.add.at(n, o, 1 / len(o))
    M = (S + 1e-3 * S.sum() / n.sum()) / (n + 1e-3)
    C = np.zeros((NA, len(EDGE), len(ZE) + 1, NV))
    for j, r in L:
        t = D.task(P[j], [42, j, r], nc=0 if r == 5 else 25)
        z, pk = zbin(score(BASE, M, t)), t["V"].max(1)
        o = OFF[np.abs(np.arange(K)[None] - t["dB"].argmax(1)[:, None])]
        np.add.at(C, (np.repeat(np.clip(pk, 0, NA - 1).astype(int)[:, None], K, 1), o, z, np.clip(2 * t["V"], 0, NV - 1).astype(int)), 1 / len(pk))
    C *= 170
    k = np.exp(-.5 * np.arange(-2, 3) ** 2)
    sm = lambda X, ax: np.apply_along_axis(lambda r: np.convolve(r, k / k.sum(), "same"), ax, X)  # noqa: E731
    C = sm(sm(C, 3), 0)
    base = C.sum(2, keepdims=True)
    P0 = (base + 20 / NV) / (base.sum(3, keepdims=True) + 20)
    Q = (C + 30 * P0) / (C.sum(3, keepdims=True) + 30)
    np.savez_compressed(H / "count64.npz", P=np.log(Q).astype(np.float32), P0=np.log(P0).astype(np.float32), M=M)


def run(h, B, t, batch=1, T=TMAX):
    """Success of the served (strongest read) beam after each round and the features of the learned stop."""
    n, nc = len(t["r"]), len(t["cr"])
    P = f32(B["P"] * h["tz"] + B["P0"] * (1 - h["tz"]))
    Z = score(h, B["M"], t)
    zb, zt = torch.tensor(zbin(Z), device=DEV), f32(Z)
    if nc:
        d = np.hypot(t["r"][:, None] - t["cr"][None], np.radians(t["a"][:, None] - t["ca"][None]) * np.minimum(t["r"][:, None], t["cr"][None]))
        w, pk = 1 / (1 + (d / h["lr"]) ** 2), t["cV"].max(1)
        ep, near = (w * pk).sum(1) / w.sum(1), d.min(1)
        sp = np.sqrt((w * (pk[None] - ep[:, None]) ** 2).sum(1) / w.sum(1))
    else:
        ep, near, sp = np.full(n, 10.), np.full(n, 300.), np.full(n, 6.)
    good, V = torch.tensor(t["dB"] >= -1, device=DEV), f32(t["V"])
    av = np.arange(NA) + .5
    la = f32(np.logaddexp(-.5 * ((av[None] - ep[:, None]) / (h["sa"] * (1 if nc else 2))) ** 2, -4.))
    L = f32(h["gam"] * np.log(Z))[:, :, None] + la[:, None]
    ag, r, off, ix = f32(av), torch.arange(n, device=DEV), torch.tensor(OFF, device=DEV), torch.arange(K, device=DEV)
    bq = f32(beam(t["a"]))
    read = torch.zeros((n, K), dtype=torch.bool, device=DEV)
    win = (torch.abs(ix[:, None] - ix[None]) <= 1).float()
    win[ix, ix] = 1.05
    top, tb, since = torch.full((n,), -99., device=DEV), torch.zeros(n, dtype=torch.long, device=DEV), torch.zeros(n, device=DEV)
    ok, F = [], []
    post = torch.softmax(L.flatten(1), 1).view_as(L)
    for i in range(T):
        if i % batch == 0:
            picks = torch.where(read, -1., post.sum(2) @ win + h["mix"] * zt / zt.max(1, keepdim=True)[0]).topk(batch, 1).indices
        b = picks[:, i % batch]
        v = V[r, b]
        dist = torch.where(read, (ix[None] - b[:, None]).abs().float(), 1e3).min(1)[0]
        read[r, b] = True
        up = v > top
        since = torch.where(up, 0., since + 1)
        top, tb = torch.where(up, v, top), torch.where(up, b, tb)
        d = (ix[None] - b[:, None]).abs()
        e = P[:, off[d], zb[r, b][:, None].expand(-1, K), (2 * v).clamp(0, NV - 1).long()[:, None].expand(-1, K)].permute(1, 2, 0)
        L = L + h["temp"] * torch.where(d <= 8, 1., (1 - torch.exp(-dist / h["nov"]))[:, None])[..., None] * e
        lse = torch.logsumexp(L, (1, 2))
        L = L - lse[:, None, None]
        if (i + 1) % batch:
            continue
        dead = read & (ix[None] != tb[:, None])
        X = torch.where(dead[:, :, None] | (ag[None, None] < top[:, None, None] - .5), -1e9, L)
        X[r, tb] = torch.where((ag[None] - top[:, None]).abs() <= .5, L[r, tb], torch.tensor(-1e9, device=DEV))
        X[r, tb, top.clamp(0, NA - 1).long()] = L[r, tb, top.clamp(0, NA - 1).long()]
        post = torch.softmax(X.flatten(1), 1).view_as(X)
        pa, pu = post.sum(1), post.sum(2)
        miss = torch.sigmoid((ag[None] - top[:, None] - 1) / .3)
        ms = (post * miss[:, None]).sum((1, 2)) - post[r, tb].mul(miss).sum(1)
        ok.append(good[r, tb])
        pad = torch.nn.functional.pad(read, (1, 1), value=True)
        rv = torch.where(read, V, -99.)
        rp = torch.nn.functional.pad(rv, (1, 1), value=-99.)
        far = (ix[None] - tb[:, None]).abs() > 3
        open_ = read & ~(pad[:, :-2] & pad[:, 2:])
        F.append(torch.stack([torch.full((n,), float(np.log1p(i)), device=DEV), top, top - f32(ep), f32(sp), f32(np.log(near + 1)), torch.log(zt[r, tb] + 1e-6), torch.log(torch.where(read, 0., zt).max(1)[0] + 1e-6),
                              torch.where(read, 0., zt).sum(1), (~pad[r, tb] | ~pad[r, tb + 2]).float(), since, f32(np.log(t["r"] + 1)), torch.full((n,), float(nc), device=DEV), torch.log(zt.max(1)[0]), (tb - bq).abs() / 10,
                              torch.logit(ms.clamp(1e-6, 1 - 1e-6)), (pa * ag).sum(1) - top, torch.where(read, 0., pu @ win).max(1)[0], -(pu * torch.log(pu + 1e-9)).sum(1), pu[r, tb], lse,
                              torch.where(open_ & far, V, -99.).max(1)[0].clamp(min=-9) - top, torch.where(read & far, V, -99.).max(1)[0].clamp(min=-9) - top, (top - rp[r, tb]).clamp(max=40), (top - rp[r, tb + 2]).clamp(max=40),
                              torch.where(far, torch.where(read, 0., pu), 0.).sum(1), torch.where(read, V, 0.).sum(1) / (i + 1)], 1))
    return torch.stack(ok, 1).cpu().numpy(), torch.stack(F, 1).cpu().numpy()


def chance(m, F):
    n, T, k = F.shape
    return m.predict_proba(F.reshape(-1, k))[:, 1].reshape(n, T)


def setting():
    R = [json.loads(x) for f in H.glob("tune_[0-9].jsonl") for x in open(f)]
    return min(R, key=lambda r: r["score"])["setting"]


def frozen():
    return json.load(open(H / "tuned64.json")), np.load(H / "count64.npz"), pickle.load(open(H / "trees64.pkl", "rb"))


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "table":
        table()
    if sys.argv[1] == "tune":  # mean readings until a good beam, capped, 48 training tasks
        k, B, P = int(sys.argv[2]), {**np.load(H / "count64.npz")}, pool()
        g, n = np.random.default_rng([43, k]), 0
        S = [D.task(P[j % len(P)], [44, j], nt=40) for j in np.random.default_rng(4).permutation(len(P))[:48]]
        while time.time() - t0 < float(sys.argv[3]):
            h = dict(BASE) if n == 0 and k == 0 else draw(g)
            if k > 2:
                R = sorted((json.loads(x) for f in H.glob("tune_[0-2].jsonl") for x in open(f)), key=lambda r: r["score"])[:4]
                h = {a: v * float(np.exp(g.normal(0, .3))) if a not in ("tz", "sm", "turn", "kg", "tail") else v for a, v in R[n % 4]["setting"].items()}
            n += 1
            o = [np.where(x.any(1), x.argmax(1) + 1, 40).mean() for x in (run(h, B, t, T=32)[0] for t in S)]
            print(json.dumps(dict(score=float(np.mean(o)), setting=h)), flush=True)
    if sys.argv[1] == "states":
        h, B, P, X, Y = setting(), {**np.load(H / "count64.npz")}, pool(), [], []
        for j in range(int(sys.argv[2]), len(P), 3):
            for r in range(14):
                g = np.random.default_rng([45, j, r])
                ok, F = run(h, B, D.task(P[j], [46, j, r], nc=25 if r < 11 else int(g.choice([0, 6])), nt=60))
                i = np.unique(np.r_[np.arange(12), g.integers(0, TMAX, 12)])
                X.append(F[:, i].reshape(-1, F.shape[2])), Y.append(~ok[:, i].ravel())
        np.savez(H / f"states64_{sys.argv[2]}.npz", X=np.concatenate(X), Y=np.concatenate(Y))
    if sys.argv[1] == "fit":
        from sklearn.ensemble import HistGradientBoostingClassifier as HG
        z = [np.load(H / f"states64_{k}.npz") for k in range(3)]
        X, Y = np.concatenate([x["X"] for x in z]), np.concatenate([x["Y"] for x in z])
        m = HG(max_iter=400, learning_rate=.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.).fit(X, Y)
        pickle.dump(m, open(H / "trees64.pkl", "wb"))
        (H / "tuned64.json").write_text(json.dumps(setting(), indent=1) + "\n")
        print(len(X), "states, misses", Y.mean().round(3), "log loss", -np.log(np.where(Y, *m.predict_proba(X).T[::-1])).mean().round(3))
    print(round(time.time() - t0), "s", file=sys.stderr)

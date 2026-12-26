"""SIMULATED. BeamCount (../G28/beamcount.py) made aware of noise (PROTOCOL.md). No network.
python3 rival.py tune <shard> <seconds> | states <0..2> | fit"""
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

H = Path(__file__).resolve().parent
sys.path.insert(1, str(H.parent / "G28"))
import data  # noqa: E402
import kstop  # noqa: E402
import classical as cl  # noqa: E402
from beamcount import EDGE, NA, NV, OFF, zbin  # noqa: E402
from beambayes import DEV, f32, kind, prepare, train_towers  # noqa: E402
from data import K  # noqa: E402

TMAX = 72


def blur(L, s):
    """Log table with the reading (1 dB bins) blurred by the noise; mass below 0 goes to 0."""
    if s < .05:
        return L
    c = np.arange(NV)
    P = lambda x: .5 * (1 + np.vectorize(math.erf)(x / (math.sqrt(2) * s)))  # noqa: E731
    M = np.stack([P(c + 1 - (i + .5)) - P(c - (i + .5)) for i in range(NV)])
    M[:, 0] += P(-(c + .5))
    M /= M.sum(1, keepdims=True)
    return np.log(np.exp(L) @ M + 1e-7).astype(np.float32)


def run(h, t, c, q, s=0., T=TMAX, V=None, batch=1, feats=True, seed=0):
    """V: noisy readings (user x beam). Returns success of the served beam after each round and the features of the learned stop."""
    n = len(q)
    z = np.load(H.parent / "G28/lib_count.npz")
    P = f32(blur(z["P"] * h["tz"] + z["P0"] * (1 - h["tz"]), s))
    Z, ep, sp, near, kq, bq = prepare(t, c, q)
    zb = torch.tensor(zbin(Z), device=DEV)
    if V is None:
        V = np.maximum(t["dB"][q] + t["pk"][q][:, None] + np.random.default_rng(seed).normal(0, 1, (n, K)) * s, 0)
    good, V = torch.tensor(t["dB"][q] >= -1, device=DEV), f32(V)
    av = np.arange(NA) * 2 + 1.
    la = f32(np.logaddexp(-.5 * ((av[None] - ep[:, None]) / (h["sa"] * (1 if len(c) else 1.5))) ** 2, -4.))
    L = f32(h["gam"] * np.log(Z))[:, :, None] + la[:, None]
    ag, r, off, ix = f32(av), torch.arange(n, device=DEV), torch.tensor(OFF, device=DEV), torch.arange(K, device=DEV)
    zt = f32(Z)
    read = torch.zeros((n, K), dtype=torch.bool, device=DEV)
    win = (torch.abs(ix[:, None] - ix[None]) <= 1).float()
    win[ix, ix] = 1.05
    top, tb, sb, since = torch.full((n,), -99., device=DEV), torch.zeros(n, dtype=torch.long, device=DEV), torch.zeros(n, dtype=torch.long, device=DEV), torch.zeros(n, device=DEV)
    ok, F = [], []
    post = torch.softmax(L.flatten(1), 1).view_as(L)
    slack = 1 + 2 * s
    for i in range(T):
        if i % batch == 0:
            p = torch.where(read, -1., post.sum(2) @ win + h["mix"] * zt / zt.max(1, keepdim=True)[0])
            picks = p.topk(batch, 1).indices
        b = picks[:, i % batch]
        v = V[r, b]
        dist = torch.where(read, (ix[None] - b[:, None]).abs().float(), 1e3).min(1)[0]
        read[r, b] = True
        up = v > top
        top, tb = torch.where(up, v, top), torch.where(up, b, tb)
        d = (ix[None] - b[:, None]).abs()
        e = P[:, off[d], zb[r, b][:, None].expand(-1, K), v.clamp(0, NV - 1).long()[:, None].expand(-1, K)].permute(1, 2, 0)
        w = torch.where(d <= 8, 1., (1 - torch.exp(-dist / h["nov"]))[:, None])
        L = L + h["temp"] * w[..., None] * e
        lse = torch.logsumexp(L, (1, 2))
        L = L - lse[:, None, None]
        if (i + 1) % batch:
            continue
        rv = torch.where(read, V, -99.)
        dead = read & (ix[None] != tb[:, None]) & (V < top[:, None] - 3 * 1.41 * s)
        X = torch.where(dead[:, :, None] | (ag[None, None] < top[:, None, None] - slack), -1e9, L)
        X[r, tb] = torch.where((ag[None] - top[:, None]).abs() <= slack, L[r, tb], torch.tensor(-1e9, device=DEV))
        post = torch.softmax(X.flatten(1), 1).view_as(X)
        pa, pu = post.sum(1), post.sum(2)
        pg = pu @ (win > 0).float()  # chance of each beam to be good
        new = (rv + h["kap"] * s * torch.log(pg + 1e-6)).argmax(1)  # the beam to serve
        since = torch.where(new != sb, 0., since + batch)
        sb = new
        miss = torch.sigmoid((ag[None] - top[:, None] - 1) / .5)
        ms = (post * miss[:, None]).sum((1, 2)) - post[r, tb].mul(miss).sum(1)
        ok.append(good[r, sb])
        if feats:
            pad = torch.nn.functional.pad(read, (1, 1), value=True)
            rp = torch.nn.functional.pad(rv, (1, 1), value=-99.)
            open_ = read & ~(pad[:, :-2] & pad[:, 2:])
            far = (ix[None] - sb[:, None]).abs() > 3
            sv = V[r, sb]
            nb = read & ~far
            F.append(torch.stack([torch.full((n,), float(np.log1p(i)), device=DEV), top, top - f32(ep), f32(sp), f32(np.log(near + 1)), torch.log(zt[r, sb] + 1e-6), torch.log(torch.where(read, 0., zt).max(1)[0] + 1e-6),
                                  torch.where(read, 0., zt).sum(1), (~pad[r, sb] | ~pad[r, sb + 2]).float(), since, f32(kq % 3), f32(kq // 3), torch.log(zt.max(1)[0]), (sb - f32(bq)).abs() / 50,
                                  torch.logit(ms.clamp(1e-6, 1 - 1e-6)), (pa * ag).sum(1) - top, torch.where(read, 0., pu @ win).max(1)[0], -(pu * torch.log(pu + 1e-9)).sum(1), pu[r, sb], lse,
                                  torch.where(open_ & far, V, -99.).max(1)[0].clamp(min=-9) - top, torch.where(read & far, V, -99.).max(1)[0].clamp(min=-9) - top, (sv - rp[r, sb]).clamp(max=40), (sv - rp[r, sb + 2]).clamp(max=40),
                                  torch.where(far, torch.where(read, 0., pu), 0.).sum(1), torch.where(read, V, 0.).sum(1) / (i + 1),
                                  torch.full((n,), float(s), device=DEV), pg[r, sb], sv - top, nb.sum(1).float(), torch.where(nb, V, 0.).sum(1) / nb.sum(1) - top, (sb - tb).abs().float().clamp(max=20)], 1))
    return torch.stack(ok, 1).cpu().numpy(), torch.stack(F, 1).cpu().numpy() if feats else None


def setting():
    R = [json.loads(x) for f in H.glob("tune_[0-9].jsonl") for x in open(f)]
    return min(R, key=lambda r: r["score"])["setting"]


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "tune":  # share of misses of the served beam over reads 8 to 48, training towers, noise 0.5 and 1 dB
        k = int(sys.argv[2])
        g, n, T, D = np.random.default_rng([32, k]), 0, train_towers(), []
        for x in [T[j] for j in np.random.default_rng(5).permutation(len(T))[:12]]:
            t = data.load(*x, kind(*x))
            c, ca, te = data.splits(t, 80, 1, 60)[0]
            D.append((t, c, np.r_[ca, te]))
        base = json.load(open(H.parent / "G28/tuned_count.json"))
        while time.time() - t0 < float(sys.argv[3]):
            h = dict(base, kap=(0., .5, 1.)[k % 3]) if n == 0 else {a: v * float(np.exp(g.normal(0, .4))) if a != "tz" else v for a, v in base.items()} | dict(kap=float(g.choice([0, .25, .5, 1, 2])))
            if k > 2:  # second stage: around the three best
                R = sorted((json.loads(x) for f in H.glob("tune_[0-2].jsonl") for x in open(f)), key=lambda r: r["score"])[:3]
                h = {a: v * float(np.exp(g.normal(0, .3 if a != "kap" else .7))) if a != "tz" else v for a, v in R[n % 3]["setting"].items()}
            n += 1
            o = [[1 - run(h, t, c, q, s, T=48, feats=False)[0][:, 7:].mean() for s in (.5, 1.)] for t, c, q in D]
            print(json.dumps(dict(score=float(np.mean(o)), by_noise=np.mean(o, 0).tolist(), setting=h)), flush=True)
    if sys.argv[1] == "states":
        h, X, Y = setting(), [], []
        for x in data.towers([c for c in data.SN + data.US if c not in data.DEV_CITIES])[int(sys.argv[2])::3]:
            g = np.random.default_rng([7, x[1], len(x[0])])
            for nc, s in ((25, 0.), (25, .5), (25, 1.), (25, float(g.uniform(0, 1.2))), (int(g.choice([0, 6])), float(g.uniform(0, 1.2)))):
                u = data.load(*x)
                xy = u["xy"] + g.normal(0, float(g.choice([2, 3, 4])), u["xy"].shape)
                h2 = np.median((u["xy"][:, 1] / u["ul"]) ** 2 - u["r"] ** 2)
                u["r"] = np.hypot(*xy.T)
                u["ul"] = xy[:, 1] / np.sqrt(u["r"] ** 2 + max(h2, 0))
                c, ca, te = data.splits(u, int(g.integers(1 << 30)), 1, 80)[0]
                ok, F = run(h, u, c[:nc], np.r_[ca, te], s, seed=int(g.integers(1 << 30)))
                j = np.unique(np.r_[np.arange(8), g.integers(0, TMAX, 16)])
                X.append(F[:, j].reshape(-1, F.shape[2])), Y.append(~ok[:, j].ravel())
        np.savez(H / f"lib_states_{sys.argv[2]}.npz", X=np.concatenate(X), Y=np.concatenate(Y))
    if sys.argv[1] == "fit":
        from sklearn.ensemble import HistGradientBoostingClassifier as HG
        z = [np.load(H / f"lib_states_{k}.npz") for k in range(3)]
        X, Y = np.concatenate([x["X"] for x in z]), np.concatenate([x["Y"] for x in z])
        m = HG(max_iter=500, learning_rate=.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.).fit(X, Y)
        pickle.dump(m, open(H / "count.pkl", "wb"))
        (H / "tuned.json").write_text(json.dumps(setting(), indent=1) + "\n")
        print(len(X), "states; log loss", -np.log(np.where(Y, *m.predict_proba(X).T[::-1])).mean().round(3), round(time.time() - t0), "s")

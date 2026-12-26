"""SIMULATED. Second version of the antenna-aware rival: the belief is over (best beam, its strength), and how likely a reading is under each
hypothesis is counted on training cities: strength x distance to the best beam x kernel score of the beam x reading. No network.
python3 beamcount.py table | tune <shard> <seconds> [local] | pick | states <0..2> | fit | dev <shard> [nc=] [noise=]"""
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch

import data
import classical as cl
import kstop
from beambayes import prepare, f32, DEV, kind, train_towers
from data import K

NA, NV, TMAX = 32, 64, 72  # strength in 2 dB, reading in 1 dB
EDGE = np.r_[np.arange(0, 17), 20, 24, 32, 48, 64, 96, 128, 192]
OFF = np.searchsorted(EDGE, np.arange(K), "right") - 1
ZE = np.array([-3., -1.5, -.6])  # log10 of the kernel score over its maximum
BASE = dict(gam=2., sa=8., temp=.7, nov=4., mix=1e-3, tz=.5)


def draw(g):
    lu = lambda a, b: float(np.exp(g.uniform(np.log(a), np.log(b))))  # noqa: E731
    return dict(gam=lu(.7, 8), sa=lu(3, 25), temp=lu(.1, 1.5), nov=lu(.5, 30), mix=lu(1e-5, 1e-2), tz=float(g.choice([0, .3, .6, 1])))


def zbin(Z):
    return np.searchsorted(ZE, np.log10(Z / Z.max(1, keepdims=True)))


def count(x):
    t = data.load(*x, kind(*x))
    C = np.zeros((NA, len(EDGE), len(ZE) + 1, NV))
    n = len(t["r"])
    g = np.random.default_rng([31, x[1]])
    for nc in (25, 25, 0):
        c, ca, te = data.splits(t, int(g.integers(1 << 30)), 1, 1)[0]
        q = g.permutation(n)[:500]
        q = q[~np.isin(t["tile"][q], t["tile"][c])]
        z = zbin(prepare(t, c[:nc], q)[0])
        a = np.clip(t["pk"][q] / 2, 0, NA - 1).astype(int)
        v = np.clip(t["dB"][q] + t["pk"][q][:, None], 0, NV - 1).astype(int)
        o = OFF[np.abs(np.arange(K)[None] - t["dB"][q].argmax(1)[:, None])]
        np.add.at(C, (np.repeat(a[:, None], K, 1), o, z, v), 1 / len(q))
    return C


def table():
    with ProcessPoolExecutor(4) as ex:
        C = sum(ex.map(count, train_towers()))
    C = C * 500  # about counts
    k = np.exp(-.5 * np.arange(-3, 4) ** 2 / 1.)
    sm = lambda X, ax: np.apply_along_axis(lambda r: np.convolve(r, k / k.sum(), "same"), ax, X)  # noqa: E731
    C = sm(sm(C, 3), 0)
    base = C.sum(2, keepdims=True)  # without the kernel score
    b0 = np.ones(NV) / NV
    P0 = (base + 20 * b0) / (base.sum(3, keepdims=True) + 20)
    P = (C + 30 * P0) / (C.sum(3, keepdims=True) + 30)
    np.savez_compressed(data.H / "lib_count.npz", P=np.log(P).astype(np.float32), P0=np.log(P0).astype(np.float32))


def run(h, t, c, q, T=TMAX, noise=0., seed=0, feats=True, full_out=True, *, observations=None, batch=1):
    n = len(q)
    L_ = np.load(data.H / "lib_count.npz")
    P = f32(L_["P"] * h["tz"] + L_["P0"] * (1 - h["tz"]))
    Z, ep, sp, near, kq, bq = prepare(t, c, q)
    zb = torch.tensor(zbin(Z), device=DEV)
    V = t["dB"][q] + t["pk"][q][:, None]
    if not 1 <= batch <= T <= K or T % batch:
        raise ValueError("Use complete batches with at most 256 unique probes")
    if observations is not None:
        if noise or V.shape != observations.shape or not np.isfinite(observations).all():
            raise ValueError("Expected one finite matched reading per user and beam, with noise already applied")
        V = observations
    elif noise:
        V = np.maximum(V + np.random.default_rng(seed).normal(0, noise, V.shape), 0)
    full = t["dB"][q][np.arange(n), V.argmax(1)] >= -1
    good, V = torch.tensor(t["dB"][q] >= -1, device=DEV), f32(V)
    av = np.arange(NA) * 2 + 1.
    la = f32(np.logaddexp(-.5 * ((av[None] - ep[:, None]) / (h["sa"] * (1 if len(c) else 1.5))) ** 2, -4.))
    L = f32(h["gam"] * np.log(Z))[:, :, None] + la[:, None]
    ag, r, off, ix = f32(av), torch.arange(n, device=DEV), torch.tensor(OFF, device=DEV), torch.arange(K, device=DEV)
    zt = f32(Z)
    read, order = torch.zeros((n, K), dtype=torch.bool, device=DEV), []
    top, tb, since = torch.full((n,), -99., device=DEV), torch.zeros(n, dtype=torch.long, device=DEV), torch.zeros(n, device=DEV)
    win = (torch.abs(ix[:, None] - ix[None]) <= 1).float()
    win[ix, ix] = 1.05
    ok, s, F = [], [], []
    post = torch.softmax(L.flatten(1), 1).view_as(L)
    for i in range(T):
        # Reserve every beam of this round before revealing its first reading.
        if i % batch == 0:
            p = post.sum(2) @ win + h["mix"] * zt / zt.max(1, keepdim=True)[0]
            p = torch.where(read, -1., p)
            picks = p.argmax(1, keepdim=True) if batch == 1 else p.topk(batch, dim=1).indices
        b = picks[:, i % batch]
        v = V[r, b]
        dist = torch.where(read, (ix[None] - b[:, None]).abs().float(), 1e3).min(1)[0]  # to the nearest beam read before
        read[r, b] = True
        up = v > top
        since = torch.where(up, 0., since + 1)
        top, tb = torch.where(up, v, top), torch.where(up, b, tb)
        d = (ix[None] - b[:, None]).abs()
        e = P[:, off[d], zb[r, b][:, None].expand(-1, K), v.clamp(0, NV - 1).long()[:, None].expand(-1, K)].permute(1, 2, 0)  # user x beam x strength
        w = torch.where(d <= 8, 1., (1 - torch.exp(-dist / h["nov"]))[:, None])
        L = L + h["temp"] * w[..., None] * e
        lse = torch.logsumexp(L, (1, 2))
        L = L - lse[:, None, None]
        if (i + 1) % batch:
            continue
        # the best beam is not one already read and weaker than the best reading; its strength is not below the best reading
        dead = read & (ix[None] != tb[:, None])
        H = torch.where(dead[:, :, None] | (ag[None, None] < top[:, None, None] - 1), -1e9, L)
        H[r, tb] = torch.where((ag[None] - top[:, None]).abs() <= 1, L[r, tb], torch.tensor(-1e9, device=DEV))
        post = torch.softmax(H.flatten(1), 1).view_as(H)
        pa = post.sum(1)
        pu = post.sum(2)
        miss = torch.sigmoid((ag[None] - top[:, None] - 1) / .5)
        ms = (post * miss[:, None]).sum((1, 2)) - post[r, tb].mul(miss).sum(1)
        ok.append(good[r, tb]), s.append(ms)
        if feats:
            pad = torch.nn.functional.pad(read, (1, 1), value=True)
            rv = torch.where(read, V, -99.)
            rp = torch.nn.functional.pad(rv, (1, 1), value=-99.)
            open_ = read & ~(pad[:, :-2] & pad[:, 2:])  # read beams with an unread neighbour
            far = (ix[None] - tb[:, None]).abs() > 3
            side = torch.where(open_ & far, V, -99.).max(1)[0].clamp(min=-9)  # strongest side peak not yet followed
            extra = [side - top, torch.where(read & far, V, -99.).max(1)[0].clamp(min=-9) - top, (top - rp[r, tb]).clamp(max=40), (top - rp[r, tb + 2]).clamp(max=40),
                     torch.where(far, torch.where(read, 0., pu), 0.).sum(1), torch.where(read, V, 0.).sum(1) / (i + 1)]
            F.append(torch.stack([torch.full((n,), float(np.log1p(i)), device=DEV), top, top - f32(ep), f32(sp), f32(np.log(near + 1)), torch.log(zt[r, tb] + 1e-6), torch.log(torch.where(read, 0., zt).max(1)[0] + 1e-6),
                                  torch.where(read, 0., zt).sum(1), (~pad[r, tb] | ~pad[r, tb + 2]).float(), since, f32(kq % 3), f32(kq // 3), torch.log(zt.max(1)[0]), (tb - f32(bq)).abs() / 50,
                                  torch.logit(ms.clamp(1e-6, 1 - 1e-6)), (pa * ag).sum(1) - top, torch.where(read, 0., pu @ win).max(1)[0], -(pu * torch.log(pu + 1e-9)).sum(1), pu[r, tb], lse, *extra], 1))
    ok, s = torch.stack(ok, 1).cpu().numpy(), torch.stack(s, 1).cpu().numpy().astype(float)
    return ok, s + 1e-7 * (T - np.arange(T // batch)), torch.stack(F, 1).cpu().numpy() if feats else None, full


def reads_(ok):
    k = np.where(ok.any(1), ok.argmax(1) + 1, K)[19:]
    return [np.median(k), np.quantile(k, .9)]


def tuneset(a=0, m=16):
    T = train_towers()
    D = []
    for x in [T[j] for j in np.random.default_rng(5).permutation(len(T))[a:a + m]]:
        t = data.load(*x, kind(*x))
        c, ca, te = data.splits(t, 80, 1, 50)[0]
        D.append((t, c, np.r_[ca, te]))
    return D


def trial(h, D, r=None):
    o = []
    for t, c, q in D:
        ok, s, _, _ = (r or run)(h, t, c, q, T=48, feats=False)
        o.append([np.where(ok.any(1), ok.argmax(1) + 1, 72).mean(), min(kstop.cost(ok, s, b)[1] for b in (0, .05, .1, .2))])
    return np.mean(o, 0)


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "table":
        table()
        print(round(time.time() - t0), "s")
    if sys.argv[1] == "tune":
        k, D = int(sys.argv[2]), tuneset()
        g, n = np.random.default_rng([30, k, len(sys.argv)]), 0
        while time.time() - t0 < float(sys.argv[3]):
            h = draw(g) if n or k else dict(BASE)
            if len(sys.argv) > 4:
                R = sorted((json.loads(x) for f in data.H.glob("tune_bc_[0-9].jsonl") for x in open(f)), key=lambda r: r["found"])[:4]
                h = {a: v * float(np.exp(g.normal(0, .3))) if a != "tz" else v for a, v in R[int(g.integers(4))]["setting"].items()}
            n += 1
            f, c = trial(h, D)
            print(json.dumps(dict(found=f, calibrated=c, setting=h)), flush=True)

    def best():
        R = [json.loads(x) for f in data.H.glob("tune*_bc_[0-9].jsonl") for x in open(f)]
        return min(R, key=lambda r: r["found"])["setting"]
    if sys.argv[1] == "pick":  # best of the tuning, in a file
        (data.H / "tuned_count.json").write_text(json.dumps(best(), indent=1) + "\n")
    if sys.argv[1] == "states":  # shard 0..2
        h = json.load(open(data.H / "tuned_count.json"))
        X, Y = [], []
        for x in data.towers([c for c in data.SN + data.US if c not in data.DEV_CITIES])[int(sys.argv[2])::3]:
            g = np.random.default_rng([6, x[1], len(x[0])])
            for nc in (25, 25, 25, int(g.choice([0, 6]))):
                u = data.load(*x)
                xy = u["xy"] + g.normal(0, float(g.choice([2, 3, 4])), u["xy"].shape)
                h2 = np.median((u["xy"][:, 1] / u["ul"]) ** 2 - u["r"] ** 2)
                u["r"] = np.hypot(*xy.T)
                u["ul"] = xy[:, 1] / np.sqrt(u["r"] ** 2 + max(h2, 0))
                c, ca, te = data.splits(u, int(g.integers(1 << 30)), 1, 80)[0]
                ok, _, F, _ = run(h, u, c[:nc], np.r_[ca, te])
                j = np.unique(np.r_[np.arange(8), g.integers(0, TMAX, 12)])
                X.append(F[:, j].reshape(-1, F.shape[2])), Y.append(~ok[:, j].ravel())
        X, Y = np.concatenate(X), np.concatenate(Y)
        np.savez(data.H / f"lib_states_{sys.argv[2]}.npz", X=X, Y=Y)
    if sys.argv[1] == "fit":
        from sklearn.ensemble import HistGradientBoostingClassifier as HG
        z = [np.load(data.H / f"lib_states_{k}.npz") for k in range(3)]
        X, Y = np.concatenate([x["X"] for x in z]), np.concatenate([x["Y"] for x in z])
        m = HG(max_iter=400, learning_rate=.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.).fit(X, Y)
        pickle.dump(m, open(data.H / "count_dev.pkl", "wb"))
        print(len(X), "states; log loss", -np.log(np.where(Y, *m.predict_proba(X).T[::-1])).mean().round(3), round(time.time() - t0), "s")
    if sys.argv[1] == "dev":  # same towers, splits and users as evaluate.py; shard = city number
        kw = dict(x.split("=") for x in sys.argv if "=" in x)
        nc, noise, n = int(kw.get("nc", 25)), float(kw.get("noise", 0)), int(kw.get("n", 8))
        data.require_noiseless(noise)
        h, m = json.load(open(data.H / "tuned_count.json")), pickle.load(open(data.H / "count_dev.pkl", "rb"))
        c, o = data.DEV_CITIES[int(sys.argv[2])], []
        B = (0, .02, .05, .1, .2, 1e3)
        for _, i in data.towers((c,)):
            t = data.load(c, i, "gps3")
            a = []
            for cx, ca, te in data.splits(t, 280, n, 150):
                ok, s, F, fu = run(h, t, cx[:nc], np.r_[ca, te], noise=noise)
                p = kstop.chance(m, F)
                a.append([[*kstop.cost(ok, x, b, fu)] for x in (p, s) for b in B] + [reads_(ok)])
            o.append(a)
        o = np.array(o)
        np.save(data.H / f"res_count_{c}_{nc}_{noise}.npy", o)
        x = o.mean((0, 1))
        print(f"{c:13s} nc {nc} noise {noise} | trees, cuts {B[:-1]}, one length: " + " ".join(f"{v[1]:.1f} ({v[0]:.3f})" for v in x[:6]) + " | belief: " + " ".join(f"{v[1]:.1f}" for v in x[6:12]) + f" | until good, median {x[12][0]:.1f}, 90% {x[12][1]:.1f}  {time.time() - t0:.0f} s", flush=True)

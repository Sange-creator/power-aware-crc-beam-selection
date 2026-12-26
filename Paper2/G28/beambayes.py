"""SIMULATED. Rival that knows the antenna (PROTOCOL_RIVAL.md): a belief over direction and strength of the strongest path, updated by every reading
through the known 64-element pattern. No network. python3 beambayes.py show | tune [n] | fit | dev [nc=] [noise=]"""
import json
import pickle
import sys
import time

import numpy as np
import torch

import data
import classical as cl
import kstop
from data import K

DEV = "mps" if torch.backends.mps.is_available() else "cpu"
U, TMAX = 256, 72
A = np.arange(1., 64., 2.)  # strength over the noise floor, dB
UG = np.sin(np.deg2rad(np.linspace(-60, 60, U)))
BM = np.sin(np.deg2rad(np.linspace(-60, 60, K)))


def gain(d, n=64):
    x = np.pi * d / 2
    s = np.sin(x)
    return np.where(np.abs(s) < 1e-9, 1., (np.sin(n * x) / (n * np.where(np.abs(s) < 1e-9, 1, s))) ** 2)


f32 = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32, device=DEV)  # noqa: E731
G = f32(gain(BM[:, None] - UG[None]))  # beam x direction
G = G / G.max(0, keepdim=True)[0]  # strength counts at the best beam
S = f32(10 ** (A / 10))
W = f32((10 * np.log10(np.maximum(gain(BM[:, None] - UG[None]) / gain(BM[:, None] - UG[None]).max(0), 1e-9)) >= -1).astype(float))  # beam good for direction
BASE = dict(gam=1., sa=8., hi=3., lo=3., chi=4., clo=8., rho=.1, mix=1e-3, over=1., bg=True, temp=1.)


def draw(g):
    lu = lambda a, b: float(np.exp(g.uniform(np.log(a), np.log(b))))  # noqa: E731
    return dict(gam=lu(.3, 3), sa=lu(3, 20), hi=lu(.7, 6), lo=lu(.7, 6), chi=lu(1, 12), clo=lu(2, 30), rho=lu(.003, 1), mix=lu(1e-5, 1e-2), over=lu(.5, 3), bg=bool(g.random() < .75), temp=lu(.3, 1.5))


def prepare(t, c, q):
    Z = cl.score(kstop.setting(len(c)), np.load(cl.H / "prior.npy"), t, c, q).astype(float)
    Z = np.maximum(Z, 1e-9)
    Z /= Z.sum(1, keepdims=True)
    n = len(q)
    kq, bq, aq = cl.bins(t, q)
    if len(c):
        d = np.hypot(t["r"][q][:, None] - t["r"][c][None], (aq[:, None] - np.arcsin(np.clip(t["ul"][c], -1, 1))[None]) * np.minimum(t["r"][q][:, None], t["r"][c][None]))
        w = 1 / (1 + (d / 15) ** 2)
        ep, near = (w * t["pk"][c][None]).sum(1) / w.sum(1), d.min(1)
        sp = np.sqrt((w * (t["pk"][c][None] - ep[:, None]) ** 2).sum(1) / w.sum(1))
    else:
        ep, near, sp = np.full(n, 25.), np.full(n, 300.), np.full(n, 10.)
    return Z, ep, sp, near, kq, bq


def run(h, t, c, q, T=TMAX, noise=0., seed=0, feats=True):
    """Plays the search for users q. Returns success after each read, the belief's miss chance, features for the learned stop, full-scan success."""
    n = len(q)
    Z, ep, sp, near, kq, bq = prepare(t, c, q)
    V = t["dB"][q] + t["pk"][q][:, None]
    if noise:
        V = np.maximum(V + np.random.default_rng(seed).normal(0, noise, V.shape), 0)
    full = t["dB"][q][np.arange(n), V.argmax(1)] >= -1
    good, V = torch.tensor(t["dB"][q] >= -1, device=DEV), f32(V)
    x = np.linspace(0, K - 1, U)
    lz = np.log(Z)
    j = np.minimum(x.astype(int), K - 2)
    lp = f32(h["gam"] * (lz[:, j] * (1 - (x - j)) + lz[:, j + 1] * (x - j)))
    sa = h["sa"] * (1.5 if not len(c) else 1.)
    la = f32(np.logaddexp(-.5 * ((A[None] - ep[:, None]) / sa) ** 2, -4.))
    L0 = lp[:, :, None] + la[:, None]  # user x direction x strength
    L0 = L0 - torch.logsumexp(L0, (1, 2), keepdim=True)
    ag = f32(A)
    r = torch.arange(n, device=DEV)
    E1 = torch.zeros_like(L0)
    E2 = torch.full_like(L0, -30.) if h["bg"] else None
    B = torch.zeros((n, K), device=DEV)  # power explained by the path already found
    cur = torch.full((n, 2), -1, dtype=torch.long, device=DEV)
    read = torch.zeros((n, K), dtype=torch.bool, device=DEV)
    order = torch.zeros((n, T), dtype=torch.long, device=DEV)
    top, tb = torch.full((n,), -99., device=DEV), torch.zeros(n, dtype=torch.long, device=DEV)
    zt = f32(Z)
    ok, s, F = [], [], []

    def cost(b, v, bg=None):
        """Bounded misfit of reading v (.. users) at beam b for every hypothesis."""
        m = S * G[b][..., None] + 1  # users x U x A
        if bg is not None:
            m = m + bg[..., None, None]
        e = v[..., None, None] - 10 * torch.log10(m)
        o = torch.where(e > 0, (e * e / (2 * h["hi"] ** 2)).clamp(max=h["chi"]), (e * e / (2 * h["lo"] ** 2)).clamp(max=h["clo"]))
        return o + ((v[..., None, None] - ag[None, None] - .7).clamp(min=0) / h["over"]) ** 2  # no reading exceeds the strongest path

    post = torch.softmax(L0.flatten(1), 1).view_as(L0)
    since = torch.zeros(n, device=DEV)
    for i in range(T):
        p = post.sum(2) @ W.T + h["mix"] * zt / zt.max(1, keepdim=True)[0]
        b = torch.where(read, -1., p).argmax(1)
        v = V[r, b]
        read[r, b] = True
        order[:, i] = b
        up = v > top
        since = torch.where(up, 0., since + 1)
        top, tb = torch.where(up, v, top), torch.where(up, b, tb)
        E1 = E1 - cost(b, v)
        L = L0 + h["temp"] * E1
        if h["bg"]:
            # the path that explains the best reading: best single hypothesis whose main lobe covers it
            near_ = (torch.linspace(0, K - 1, U, device=DEV)[None] - tb[:, None]).abs() <= 3
            M = torch.where(near_[:, :, None], L, -1e9).flatten(1).argmax(1)
            new = torch.stack([M // len(A), M % len(A)], 1)
            ch = (new != cur).any(1)
            keep = torch.nonzero(~ch)[:, 0]
            if len(keep):
                E2[keep] -= cost(b[keep], v[keep], B[keep, b[keep]])
            k = torch.nonzero(ch)[:, 0]
            if len(k):
                cur[k] = new[k]
                B[k] = S[new[k, 1]][:, None] * G[:, new[k, 0]].T
                e = torch.zeros((len(k), U, len(A)), device=DEV)
                for m in range(i + 1):
                    bb = order[k, m]
                    e -= cost(bb, V[k, bb], B[k, bb])
                E2[k] = e
            L2 = L0 + np.log(h["rho"]) + h["temp"] * E2
            L2 = torch.where(ag[None, None] >= ag[cur[:, 1]][:, None, None], L2, -1e9)
            L = torch.logaddexp(L, L2)
        lse = torch.logsumexp(L, (1, 2))
        post = torch.exp(L - lse[:, None, None])
        pa = post.sum(1)
        miss = torch.sigmoid((ag[None] - top[:, None] - 1) / .4)
        ms = (pa * miss).sum(1)
        ok.append(good[r, tb]), s.append(ms)
        if feats:
            pu = post.sum(2)
            pr = torch.where(read, 0., pu @ W.T)
            pad = torch.nn.functional.pad(read, (1, 1), value=True)
            F.append(torch.stack([torch.full((n,), float(np.log1p(i)), device=DEV), top, top - f32(ep), f32(sp), f32(np.log(near + 1)), torch.log(zt[r, tb] + 1e-6), torch.log(torch.where(read, 0., zt).max(1)[0] + 1e-6),
                                  torch.where(read, 0., zt).sum(1), (~pad[r, tb] | ~pad[r, tb + 2]).float(), since, f32(kq % 3), f32(kq // 3), torch.log(zt.max(1)[0]), (tb - f32(bq)).abs() / 50,
                                  torch.logit(ms.clamp(1e-6, 1 - 1e-6)), (pa * ag).sum(1) - top, pr.max(1)[0], -(pu * torch.log(pu + 1e-9)).sum(1), lse, (post * miss[:, None]).sum(2).max(1)[0]], 1))
    ok, s = torch.stack(ok, 1).cpu().numpy(), torch.stack(s, 1).cpu().numpy().astype(float)
    return ok, s + 1e-7 * (T - np.arange(T)), torch.stack(F, 1).cpu().numpy() if feats else None, full


def kind(c, i):
    return next(k for k in ("gps3", "gps2") if data.path(c, i, k).exists())


def train_towers(m=90):
    C = [c for c in data.SN + data.US if c not in data.DEV_CITIES]
    return [x for x in data.towers(C) if len(np.unique(np.load(data.path(*x, ''))["tile"])) >= m]


def reads(ok, s, q=.9):
    k = np.where(ok.any(1), ok.argmax(1) + 1, K)
    return np.median(k), np.quantile(k, q)


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "show":  # training towers only
        T = train_towers()[::6]
        for nm, h in (("no background", BASE | dict(bg=False)), ("background", BASE), ("tight", BASE | dict(hi=1.5, lo=1.5)), ("gam .5", BASE | dict(gam=.5))):
            o = []
            for x in T:
                t = data.load(*x, kind(*x))
                c, ca, te = data.splits(t, 79, 1, 60)[0]
                ok, s, F, _ = run(h, t, c, np.r_[ca, te], T=60)
                o.append([*kstop.cost(ok, s, 0), *kstop.cost(ok, s, .05), *kstop.cost(ok, s, .2), *reads(ok, s), ok[:, -1].mean()])
            print(nm, "| miss, reads at cut 0, .05, .2 | reads till good 50%, 90% | found in 60:", np.mean(o, 0).round(3), round(time.time() - t0), "s", flush=True)
    if sys.argv[1] == "tune":  # shard: random settings on training towers; score = mean reads until a good beam (cut at 72), the part the learned stop cannot repair
        k = int(sys.argv[2])
        g = np.random.default_rng([29, k])
        T, D = train_towers(), []
        T = [T[j] for j in np.random.default_rng(5).permutation(len(T))[:10]]
        for x in T:
            t = data.load(*x, kind(*x))
            c, ca, te = data.splits(t, 80, 1, 50)[0]
            D.append((t, c, np.r_[ca, te]))
        n = 0
        while time.time() - t0 < float(sys.argv[3]):
            h = draw(g) if n or k else dict(BASE)
            if len(sys.argv) > 4:  # second stage: around the five best so far
                R = sorted((json.loads(x) for f in data.H.glob("tune_bb_[0-9].jsonl") for x in open(f)), key=lambda r: r["found"])[:5]
                h = R[n % 5]["setting"] if n < 5 and k == 0 else {a: (v if isinstance(v, bool) else v * float(np.exp(g.normal(0, .35)))) for a, v in R[int(g.integers(5))]["setting"].items()}
            n += 1
            o = []
            for t, c, q in D:
                ok, s, _, _ = run(h, t, c, q, T=48, feats=False)
                o.append([np.where(ok.any(1), ok.argmax(1) + 1, 72).mean(), min(kstop.cost(ok, s, b)[1] for b in (0, .05, .1, .2))])
            print(json.dumps(dict(found=np.mean(o, 0)[0], calibrated=np.mean(o, 0)[1], setting=h)), flush=True)

"""SIMULATED development side checks on model v1 (no training). python3 sidecheck.py"""
import json
import pickle

import numpy as np
import torch

import data
import classical as cl
import evaluate as ev
import kstop
from data import K
from model import DEV

N = ev.nets("v1")
T = data.towers(data.DEV_CITIES)
tree = pickle.load(open(data.H / "kstop_dev.pkl", "rb"))
g = np.random.default_rng(0)

# 1. leak: replay the search through a read function that hides everything unread; other users' powers are replaced by garbage
t = data.load(*T[0], "gps3")
a, b, d = data.splits(t, 282, 1, 40)[0]
q = np.r_[b, d]
ok, sc, _ = ev.play(N, t, [(a, q)], T=24)
u = {k: v.copy() if isinstance(v, np.ndarray) else v for k, v in t.items()}
diff = 0.
for j in range(0, len(q), 6):  # one user at a time: the sweep is scrambled except at the beams it reads itself
    seen = []
    for i in range(12):
        x = dict(u, dB=u["dB"].copy())
        junk = g.uniform(-40, -1.5, K)
        keep = np.isin(np.arange(K), seen)
        x["dB"][q[j]] = np.where(keep, t["dB"][q[j]], junk)
        # same model step by hand, given only the readings so far
        aa = np.arcsin(np.clip(t["ul"], -1, 1))
        f = lambda v: torch.tensor(np.asarray(v), dtype=torch.float32, device=DEV)  # noqa: E731
        m = len(a)
        bt = dict(r=f([[t["r"][q[j]]]]), ang=f([[aa[q[j]]]]), cr=f([t["r"][a]]), cang=f([aa[a]]), cd=f(t["dB"][a][None]), cpk=f([t["pk"][a]]), m=torch.ones(1, m, device=DEV))
        rd = f(keep[None, None])
        bt["obs"], bt["val"] = rd, f((x["dB"][q[j]] + t["pk"][q[j]])[None, None]) * rd
        with torch.no_grad():
            z, s = N[0](bt)
        if i:
            diff = max(diff, abs(float(torch.sigmoid(s)) - (sc[0, j, i - 1] - 1e-7 * (24 - (i - 1)))))
        z = z.reshape(-1).cpu().numpy()
        z[seen] = -np.inf
        seen.append(int(z.argmax()))
print(f"1 leak: largest change of the miss chance when unread powers are garbage {diff:.1e}")


def table(name, change=lambda t, i: t, ctx=lambda t, a, i: a, nc=25, batch=1, other=False):
    o = {"network": [], "network one length": [], "kernel+trees": [], "kernel": []}
    for i, (c, k) in enumerate(T):
        t = change(data.load(c, k, "gps3"), i)
        SP = [(a[:nc], np.r_[b, d]) for a, b, d in data.splits(t, 283, 4, 100)]
        for (cx, q), okk, s in zip(SP, *ev.play(N, t, SP, batch=batch, T=72)[:2]):
            o["network"].append(kstop.cost(okk, s, ev.BN, batch=batch))
            o["network one length"].append(kstop.cost(okk, s, 1e3, batch=batch))
            if batch == 1:
                okk, F = kstop.run(t, cx, q)
                o["kernel+trees"].append(kstop.cost(okk, kstop.chance(tree, F), ev.BT))
                P = t["P"][q].astype(float)
                m, r, _ = cl.safe(P, cl.score(kstop.setting(nc), np.load(cl.H / "prior.npy"), t, cx, q), cl.search.climb(P))
                o["kernel"].append((m.mean(), r.mean()))
    print(name.ljust(34), " ".join(f"{m} {np.mean(v, 0)[1]:.1f} ({np.mean(v, 0)[0]:.3f})" for m, v in o.items() if v), flush=True)


def floor(add):
    def f(t, i):
        P = t["P"] + np.float32(np.median(t["P"].max(1)) * 10 ** (-add / 10))
        t = dict(t, P=P)
        t["dB"] = (10 * np.log10(P / P.max(1, keepdims=True))).astype(np.float32)
        t["pk"] = (10 * np.log10(P.max(1) / P.min())).astype(np.float32)
        return t
    return f


def badpos(t, i):
    j = np.random.default_rng(i).permutation(len(t["r"]))
    return dict(t, r=t["r"][j], ul=t["ul"][j], vis=t["vis"][j], xy=t["xy"][j])


print("2 readings (misses), mean over 15 development towers")
table("as is")
table("0 local sweeps", nc=0)
table("6 local sweeps", nc=6)
table("positions shuffled (useless)", change=badpos)
table("noise floor 15 dB under typical", change=floor(15))
table("4 readings per round", batch=4)
table("8 readings per round", batch=8)

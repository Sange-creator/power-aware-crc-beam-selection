"""SIMULATED. python3 train64.py <seed> <steps>: self-play of ../G30/train.py for 64 beams with the signal model of PROTOCOL.md."""
import sys
import time

import numpy as np
import torch
import torch.nn as nn

import data64 as D
from net64 import DEV, Search

K, NC, CK = D.K, D.NC, D.OUT.parent / "g28_models"
f = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32, device=DEV)  # noqa: E731


class Play:
    def __init__(self, pool, T, q, g, life=40):
        self.D, self.T, self.q, self.g, self.life = pool, T, q, g, life
        self.sl = [None] * T
        self.dB, self.V = torch.zeros(T, q, K, device=DEV), torch.zeros(T, q, K, device=DEV)
        self.read = torch.zeros(T, q, K, dtype=torch.bool, device=DEV)
        self.b = {k: torch.zeros(s, device=DEV) for k, s in dict(r=(T, q), ang=(T, q), cr=(T, NC), cang=(T, NC), cd=(T, NC, K), cpk=(T, NC), m=(T, NC), noise=(T,)).items()}
        w = np.array([1.5 if t["name"].startswith("g9") else 1. for t in pool])
        self.w = w / w.sum()
        self.age = g.integers(0, life, T)
        for j in range(T):
            self.tower(j)

    def tower(self, j):
        g = self.g
        t = D.view(self.D[g.choice(len(self.D), p=self.w)], g)
        R, r, a = D.record(t, D.signal(g), g)
        R0 = R
        if g.random() < .5:
            R0 = R = R[:, ::-1]
            a = -a
        k = int(g.integers(-10, 11)) if g.random() < .5 else 0
        if k:
            R = np.roll(R, k, 1)
            R[:, slice(0, k) if k > 0 else slice(k, None)] = 0
            a = a + k * D.STEP
        keep = np.flatnonzero(R.max(1) >= R0.max(1) - .5) if k else np.arange(len(R))
        if len(np.unique(t["tile"][keep])) < 40:
            return self.tower(j)
        p = g.permutation(keep)
        u = g.permutation(np.unique(t["tile"][p], return_index=True)[1])
        c = p[u[:int(g.choice([0, 6, 25, 25, 25, g.integers(1, 26)]))]]
        n = len(c)
        fl = R[c].min() if n else 0.
        self.sl[j] = dict(R=np.maximum(R - fl, 0), M=R - R.max(1, keepdims=True), r=r, a=np.radians(a), rest=keep[~np.isin(t["tile"][keep], t["tile"][c])])
        for x in ("cr", "cang", "cd", "cpk", "m"):
            self.b[x][j] = 0
        if n:
            s = self.sl[j]
            pk = s["R"][c].max(1)
            self.b["cr"][j, :n], self.b["cang"][j, :n], self.b["cd"][j, :n], self.b["cpk"][j, :n], self.b["m"][j, :n] = f(r[c]), f(s["a"][c]), f(s["R"][c] - pk[:, None]), f(pk), 1
        self.users(j, np.arange(self.q))

    def users(self, j, at):
        s = self.sl[j]
        i, k = self.g.choice(s["rest"], len(at)), torch.from_numpy(at).to(DEV)
        self.dB[j, k], self.V[j, k], self.b["r"][j, k], self.b["ang"][j, k], self.read[j, k] = f(s["M"][i]), f(s["R"][i]), f(s["r"][i]), f(s["a"][i]), False

    def state(self):
        self.b["obs"], self.b["val"] = self.read.float(), self.V * self.read
        return self.b

    def served(self, y):
        return (self.dB.gather(2, y.argmax(-1, keepdim=True))[..., 0] >= -1) & self.read.any(-1)

    def step(self, z, s, good):
        t = torch.where(self.read, -1e9, z.detach())
        e = torch.rand(t.shape[:2], device=DEV)
        x = torch.where(e < .08, torch.randint(0, K, e.shape, device=DEV), torch.where(e < .3, (t - torch.log(-torch.log(torch.rand_like(t).clamp(1e-6, 1 - 1e-6)))).argmax(-1), t.argmax(-1)))
        self.read.scatter_(2, x[..., None], True)
        n, u = self.read.sum(-1), torch.rand(e.shape, device=DEV)
        end = ((good & (u < .12)) | (good & (torch.sigmoid(s.detach()) < .03) & (u < .5)) | (n > 45)).cpu().numpy()
        self.age += 1
        for j in range(self.T):
            if self.age[j] >= self.life:
                self.age[j] = 0
                self.tower(j)
            elif end[j].any():
                self.users(j, np.flatnonzero(end[j]))


def losses(z, s, y, G):
    good, read, n = G.dB >= -1, G.read, G.read.sum(-1)
    done = G.served(y.detach())
    lp = torch.log_softmax(torch.where(read, -1e9, z), -1)
    hit = -torch.logsumexp(torch.where(good & ~read, lp, -1e9), -1)
    Y = torch.where(read, 0., torch.exp(G.dB * .5))
    ce = -(Y / Y.sum(-1, keepdim=True).clamp(min=1e-6) * lp.clamp(min=-50)).sum(-1)
    o = (~done).float()
    w = o * (good & ~read).any(-1).float()
    rank = torch.where(w > 0, hit + .3 * ce, 0.).sum() / w.sum().clamp(min=1)
    e = (nn.functional.binary_cross_entropy_with_logits(s, o, reduction="none") * (n > 0)).sum() / (n > 0).sum().clamp(min=1)
    seen = (good & read).any(-1) & (n > 0)
    v = seen.float() + .1 * ((n > 0) & ~seen).float()
    h = -torch.logsumexp(torch.where(good, torch.log_softmax(y, -1), -1e9), -1).clamp(min=-50)
    return rank, e, (v * h).sum() / v.sum().clamp(min=1), done


def main(seed, steps, T=8, q=24, lr=1e-3):
    torch.manual_seed(seed)
    G = Play([D.raw(n) for n in D.names(False)], T, q, np.random.default_rng([33, seed]))
    print(len(G.D), "training towers", flush=True)
    net = Search().to(DEV).train()
    op = torch.optim.AdamW(net.parameters(), lr, weight_decay=1e-2)
    sc = torch.optim.lr_scheduler.OneCycleLR(op, lr, steps, pct_start=.05)
    ema = {k: v.detach().clone() for k, v in net.state_dict().items()}
    t0, run = time.time(), []
    for i in range(steps):
        z, s, y = net(G.state())
        a, e, h, done = losses(z, s, y, G)
        op.zero_grad()
        (a + e + h).backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1)
        op.step(), sc.step()
        if i % 10 == 0:
            for k, v in net.state_dict().items():
                ema[k].lerp_(v.detach(), .02) if v.is_floating_point() else None
        if i % 50 == 0:
            run.append([x.item() for x in (a, e, h, done.float().mean(), G.read.sum(-1).float().mean())])
            assert np.isfinite(run[-1]).all(), "training diverged"
        G.step(z, s, done)
        if i % 1000 == 999 or i == 99:
            print(seed, i + 1, "rank %.3f stop %.3f choice %.3f found %.2f reads %.1f" % tuple(np.mean(run[-20:], 0)), f"{time.time() - t0:.0f} s", flush=True)
    torch.save({k: v.cpu() for k, v in ema.items()}, CK / f"g33_{seed}.pt")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))

"""SIMULATED. python3 train.py <name> <seed> <steps> <dev|final> [blind] : the model plays searches in training towers and learns from every state."""
import sys
import time

import numpy as np
import torch
import torch.nn as nn

import data
from model import ANG, DEV, K, NC, Search

CK = data.feats.OUT.parent / "g28_models"


def pool(use, T=None):
    C = [c for c in data.SN + data.US if use == "final" or c not in data.DEV_CITIES]
    o = []
    for c, i in data.towers(C)[:T]:
        t = data.load(c, i)
        h2 = np.median((t["xy"][:, 1] / t["ul"]) ** 2 - t["r"] ** 2)
        o.append(dict(dB=torch.from_numpy(t["dB"]).to(DEV), pk=torch.from_numpy(t["pk"]).to(DEV), xy=t["xy"], tile=t["tile"], h2=max(float(h2), 0), sn=c.startswith("g9")))
    return o


class Play:
    """T towers x q users in parallel; finished users are replaced, whole towers every `life` steps."""

    def __init__(self, D, T, q, rng, life=60, noisy=True):
        self.D, self.T, self.q, self.g, self.life = D, T, q, rng, life
        self.noisy = noisy
        self.sl = [None] * T
        self.dB, self.pk = torch.zeros(T, q, K, device=DEV), torch.zeros(T, q, device=DEV)
        self.read = torch.zeros(T, q, K, dtype=torch.bool, device=DEV)
        self.e = torch.zeros(T, q, K, device=DEV)
        self.b = {k: torch.zeros(s, device=DEV) for k, s in dict(r=(T, q), ang=(T, q), cr=(T, NC), cang=(T, NC), cd=(T, NC, K), cpk=(T, NC), m=(T, NC)).items()}
        self.w = np.array([1.5 if d["sn"] else 1. for d in D])
        self.w /= self.w.sum()
        self.age = rng.integers(0, life, T)
        for j in range(T):
            self.tower(j)

    def pos(self, d, i, sig, flip, st, turn):
        xy = d["xy"][i] + self.g.normal(0, 1, (len(i), 2)) * sig
        r = np.hypot(*xy.T)
        a = np.arcsin(np.clip(xy[:, 1] / np.sqrt(r ** 2 + d["h2"]), -1, 1)) * flip + turn * np.deg2rad(120 / (K - 1))
        return torch.tensor(r * st, dtype=torch.float32, device=DEV), torch.tensor(a, dtype=torch.float32, device=DEV)

    def beams(self, x, s):
        if s["flip"] < 0:
            x = x.flip(-1)
        k = s["turn"]
        if k:
            x = torch.roll(x, k, -1)
            if k > 0:
                x[..., :k] = -60.
            else:
                x[..., k:] = -60.
        return x

    def tower(self, j):
        g = self.g
        d = self.D[g.choice(len(self.D), p=self.w)]
        p = g.permutation(len(d["tile"]))
        f = np.unique(d["tile"][p], return_index=True)[1]
        nc = int(g.choice([0, 6, 25, 25, g.integers(1, 26)]))
        c = p[g.permutation(f)[:nc]]
        nc = len(c)
        rest = np.flatnonzero(~np.isin(d["tile"], d["tile"][c]))
        s = self.sl[j] = dict(noise=float(g.choice([0, .25, .5, .5, 1])) if self.noisy else 0., d=d, rest=rest, sig=float(g.choice([0, 2, 3, 3, 5])), flip=1 if g.random() < .5 else -1, st=float(np.exp((g.random() - .5) * .5)), turn=int(g.integers(-40, 41)) if g.random() < .5 else 0)
        for k in ("cr", "cang", "cd", "cpk", "m"):
            self.b[k][j] = 0
        if nc:
            self.b["cr"][j, :nc], self.b["cang"][j, :nc] = self.pos(d, c, s["sig"], s["flip"], s["st"], s["turn"])
            x = self.beams(d["dB"][torch.from_numpy(c).to(DEV)].clone(), s)
            mx = x.max(-1, keepdim=True)[0]
            self.b["cd"][j, :nc], self.b["cpk"][j, :nc], self.b["m"][j, :nc] = x - mx, d["pk"][torch.from_numpy(c).to(DEV)] + mx[:, 0], 1
        self.users(j, np.arange(self.q))

    def users(self, j, at):
        s = self.sl[j]
        d, i = s["d"], None
        for _ in range(3):  # users whose best beams left the view after a turn are drawn again
            i = self.g.choice(s["rest"], len(at))
            x = self.beams(d["dB"][torch.from_numpy(i).to(DEV)].clone(), s)
            if not s["turn"] or (x.max(-1)[0] > -1).float().mean() > .7:
                break
        mx = x.max(-1, keepdim=True)[0]
        r, a = self.pos(d, i, s["sig"], s["flip"], s["st"], s["turn"])
        k = torch.from_numpy(at).to(DEV)
        self.dB[j, k], self.pk[j, k] = x - mx, (d["pk"][torch.from_numpy(i).to(DEV)] + mx[:, 0]).clamp(min=0)
        self.b["r"][j, k], self.b["ang"][j, k], self.read[j, k] = r, a, False
        self.e[j, k] = torch.randn(len(at), K, device=DEV) * s["noise"]

    def state(self):
        v = (self.dB + self.pk[..., None] + self.e).clamp(min=0)
        self.b["obs"], self.b["val"] = self.read.float(), v * self.read
        return self.b

    def served(self):
        """Is the strongest reading so far, noise included, within 1 dB of the best beam?"""
        x = torch.where(self.read, self.dB + self.e, -999.).argmax(-1, keepdim=True)
        return (self.dB.gather(2, x)[..., 0] >= -1) & self.read.any(-1)

    def step(self, z, s):
        """Read the next beam, sometimes a random one; drop finished users."""
        t = torch.where(self.read, -1e9, z.detach())
        x = t.argmax(-1)
        e = torch.rand(x.shape, device=DEV)
        x = torch.where(e < .08, torch.randint(0, K, x.shape, device=DEV), torch.where(e < .3, (t - torch.log(-torch.log(torch.rand_like(t).clamp(1e-6, 1 - 1e-6)))).argmax(-1), x))
        self.read.scatter_(2, x[..., None], True)
        n = self.read.sum(-1)
        good = self.served()
        u = torch.rand(n.shape, device=DEV)
        end = (good & (u < .12)) | (good & (torch.sigmoid(s.detach()) < .03) & (u < .5)) | (n > 90)
        end = end.cpu().numpy()
        self.age += 1
        for j in range(self.T):
            if self.age[j] >= self.life:
                self.age[j] = 0
                self.tower(j)
            elif end[j].any():
                self.users(j, np.flatnonzero(end[j]))


def losses(z, s, G):
    good, read = G.dB >= -1, G.read
    done = G.served()
    lp = torch.log_softmax(torch.where(read, -1e9, z), -1)
    hit = -torch.logsumexp(torch.where(good & ~read, lp, -1e9), -1)
    Y = torch.where(read, 0., torch.exp(G.dB * .5))
    Y = Y / Y.sum(-1, keepdim=True).clamp(min=1e-6)
    ce = -(Y * lp.clamp(min=-50)).sum(-1)
    o = (~done).float()
    w = o * (good & ~read).any(-1).float()
    rank = (torch.where(w > 0, hit + .3 * ce, 0.)).sum() / w.sum().clamp(min=1)
    n = read.sum(-1)
    e = torch.nn.functional.binary_cross_entropy_with_logits(s, o, reduction="none") * (n > 0)
    return rank, e.sum() / (n > 0).sum().clamp(min=1), done.float().mean(), n.float().mean()


def main(name, seed, steps, use, blind, T=8, q=24, lr=1e-3, c=48):
    CK.mkdir(exist_ok=True)
    torch.manual_seed(seed)
    D = pool(use)
    G = Play(D, T, q, np.random.default_rng(seed), noisy="clean" not in name)
    net = Search(c=c, blind=blind).to(DEV).train()
    op = torch.optim.AdamW(net.parameters(), lr, weight_decay=1e-2)
    sc = torch.optim.lr_scheduler.OneCycleLR(op, lr, steps, pct_start=.05)
    ema = {k: v.detach().clone() for k, v in net.state_dict().items()}
    t0, run = time.time(), []
    for i in range(steps):
        z, s = net(G.state())
        a, e, dn, n = losses(z, s, G)
        op.zero_grad()
        (a + e).backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1)
        op.step(), sc.step()
        if i % 10 == 0:
            for k, v in net.state_dict().items():
                ema[k].lerp_(v.detach(), .02) if v.is_floating_point() else None
        G.step(z, s)
        if i % 50 == 0:
            run.append([x.item() for x in (a, e, dn, n)])
        if i % 1000 == 999 or i == 99:
            print(name, seed, i + 1, "rank %.3f stop %.3f found %.2f reads %.1f" % tuple(np.mean(run[-20:], 0)), f"{time.time() - t0:.0f} s", flush=True)
    torch.save({k: v.cpu() for k, v in ema.items()}, CK / f"{name}_{seed}.pt")


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), int(a[3]), a[4], "blind" in a[5:])

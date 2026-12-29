"""PROTOCOL.md. python3 g58.py train <seed> <steps> | sim <seeds> | net"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / d) for d in ("G57", "G33", "G30", "G28")]
import g57 as N  # noqa: E402
import train64 as Q  # noqa: E402

DEV, K, CK = Q.DEV, 64, H.parents[1] / "Sim/out/g28_models"


def model(name, new=False):
    m = Q.Search(nf=2)
    w = torch.load(CK / f"{name}.pt", weights_only=True)
    if new:  # two new inputs at the end of the first layer, zero at the start
        a = torch.zeros_like(m.inp.weight)
        a[:, :-2] = w["inp.weight"]
        w["inp.weight"] = a
    m.load_state_dict(w)
    return m.to(DEV)


pairs = lambda x: x.float().reshape(*x.shape[:2], K // 2, 2)  # noqa: E731


class Batch(Q.Play):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.pend = torch.zeros_like(self.read)
        self.goal = self.size(torch.zeros(self.T, self.q, device=DEV))

    def size(self, n):
        first, later = torch.randint(3, 10, n.shape, device=DEV), torch.randint(2, 7, n.shape, device=DEV)
        return torch.where(n == 0, first, later)

    def users(self, j, at):
        super().users(j, at)
        if hasattr(self, "pend"):
            k = torch.from_numpy(at).to(DEV)
            self.pend[j, k] = False
            self.goal[j, k] = torch.randint(3, 10, (len(at),), device=DEV)

    def step(self, z, s, good, asked):
        """asked: users whose answers are all in; they may end. All others, and those who go on, choose one more beam."""
        n, u = self.read.sum(-1), torch.rand(good.shape, device=DEV)
        end = asked & (n > 0) & ((good & (u < .5)) | (good & (torch.sigmoid(s.detach()) < .03) & (u < .9)) | (n > 40))
        t = torch.where(self.read | self.pend, -1e9, z.detach())
        e = torch.rand(t.shape[:2], device=DEV)
        x = torch.where(e < .05, torch.randint(0, K, e.shape, device=DEV), torch.where(e < .2, (t - torch.log(-torch.log(torch.rand_like(t).clamp(1e-6, 1 - 1e-6)))).argmax(-1), t.argmax(-1)))
        self.pend.scatter_(2, x[..., None], True)
        self.pend &= ~self.read
        full = self.pend.sum(-1) >= self.goal
        self.read = torch.where(full[..., None], self.read | self.pend, self.read)
        self.pend = torch.where(full[..., None], False, self.pend)
        self.goal = torch.where(full, self.size(self.read.sum(-1)), self.goal)
        self.age += 1
        end = end.cpu().numpy()
        for j in range(self.T):
            if self.age[j] >= self.life:
                self.age[j] = 0
                self.tower(j)
            elif end[j].any():
                self.users(j, np.flatnonzero(end[j]))


def losses(z, s, y, G):
    good, read, pend = G.dB >= -1, G.read, G.pend
    used, n = read | pend, read.sum(-1)
    asked = ~pend.any(-1)
    done = G.served(y.detach())
    lp = torch.log_softmax(torch.where(used, -1e9, z), -1)
    hit = -torch.logsumexp(torch.where(good & ~used, lp, -1e9), -1)
    Y = torch.where(used, 0., torch.exp(G.dB * .5))
    ce = -(Y / Y.sum(-1, keepdim=True).clamp(min=1e-6) * lp.clamp(min=-50)).sum(-1)
    w = (~(good & used).any(-1)).float()
    rank = (w * (hit + .3 * ce)).sum() / w.sum().clamp(min=1)
    o, q = (~done).float(), (asked & (n > 0)).float()
    e = (nn.functional.binary_cross_entropy_with_logits(s, o, reduction="none") * q).sum() / q.sum().clamp(min=1)
    seen = (good & read).any(-1)
    v = q * torch.where(seen, 1., .1)
    h = -torch.logsumexp(torch.where(good, torch.log_softmax(y, -1), -1e9), -1).clamp(min=-50)
    return rank, e, (v * h).sum() / v.sum().clamp(min=1), done, asked


def train(seed, steps, T=8, q=24, lr=6e-4):
    torch.manual_seed(1000 + seed)
    G = Batch([Q.D.raw(n) for n in Q.D.names(False)], T, q, np.random.default_rng([58, seed]))
    net = model(f"g33_{seed}", True).train()
    op = torch.optim.AdamW(net.parameters(), lr, weight_decay=1e-2)
    sc = torch.optim.lr_scheduler.OneCycleLR(op, lr, steps, pct_start=.1)
    ema, t0, run = {k: v.detach().clone() for k, v in net.state_dict().items()}, time.time(), []
    for i in range(steps):
        z, s, y = net(G.state(), pairs(G.pend))
        a, e, h, done, asked = losses(z, s, y, G)
        op.zero_grad()
        (a + e + h).backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1)
        op.step(), sc.step()
        if i % 10 == 0:
            for k, v in net.state_dict().items():
                if v.is_floating_point():
                    ema[k].lerp_(v.detach(), .02)
        if i % 50 == 0:
            run.append([x.item() for x in (a, e, h, G.read.sum(-1).float().mean())])
            assert np.isfinite(run[-1]).all(), "training diverged"
        G.step(z, s, done, asked)
        if i % 1000 == 999 or i == 99:
            print(seed, i + 1, "rank %.3f stop %.3f choice %.3f reads %.1f" % tuple(np.mean(run[-20:], 0)), f"{time.time() - t0:.0f} s", flush=True)
    torch.save({k: v.cpu() for k, v in ema.items()}, CK / f"g58_{seed}.pt")


def full(net, b, dB, V, a, c):
    read, L, S, n = torch.zeros_like(dB, dtype=torch.bool), [], [], 0
    with torch.no_grad():
        while True:
            q, pend = dict(b, obs=read.float(), val=V * read), torch.zeros_like(read)
            z, s, y = net(q, pairs(pend))
            if n:
                L.append(-dB.gather(2, y.argmax(-1, keepdim=True))[..., 0]), S.append(s)
            k = c if n else a
            if n + k > N.T:
                return torch.stack(L, -1).cpu().numpy(), torch.stack(S, -1).cpu().numpy().astype(float)
            for i in range(k):
                if i:
                    z = net(q, pairs(pend))[0]
                pend = pend.scatter(-1, torch.where(read | pend, -1e9, z).argmax(-1, keepdim=True), True)
            read, n = read | pend, n + k


def sim(seeds):
    _, pack, g36, h = N.nets()
    old = [N.nets()[0][int(s)] for s in seeds]
    X = N.simtask()
    U = [len(t["r"]) for t in X]
    P = [pack(t | {k: t[k][np.r_[np.arange(u), np.zeros(59 - u, int)]] for k in ("r", "a", "V", "dB")}) for t, u in zip(X, U)]
    B = [N.stack(P[i:i + 15]) for i in range(0, len(P), 15)]
    A, C = (4, 5, 6, 7, 8), (2, 4, 6)
    R = np.zeros((len(seeds), 2, len(A), len(C), len(N.CS), 3))
    for r, s in enumerate(seeds):
        m = model(f"g58_{s}").eval()
        for i, a in enumerate(A):
            for j, c in enumerate(C):
                for v, f in enumerate((lambda x: full(m, *x, a, c), lambda x: N.full(old[r], g36, h, *x, a, c))):
                    o = [f(x) for x in B]
                    cut = lambda k: [w[:u] for w, u in zip(np.concatenate([x[k] for x in o]), U)]  # noqa: E731
                    R[r, v, i, j] = N.cost(cut(0), cut(1), N.counts(a, c))
    np.savez(H / f"sim_{seeds}.npz", R=R)
    out = {}
    for v, nm in enumerate(("trained on batches", "old rule")):
        M = R[:, v].mean(0)
        Z = M[..., 1] + 14 * M[..., 2]
        i, j, k = np.unravel_index(Z.argmin(), Z.shape)
        out[nm] = dict(a=A[i], b=C[j], c=N.CS[k], cost=round(float(Z.min()), 2), sim=M[i, j, k].round(3).tolist())
        print(nm, out[nm], "| by first size", dict(zip(A, Z.min((1, 2)).round(2).tolist())), "| runs", [round(float((R[r, v, i, j, k] @ [0, 1, 14])), 2) for r in range(len(seeds))], flush=True)
    json.dump(out, open(H / f"sim_{seeds}.json", "w"), indent=1)


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "train":
        train(int(sys.argv[2]), int(sys.argv[3]))
    if sys.argv[1] == "sim":
        sim(sys.argv[2])
    print(sys.argv[1:], round(time.time() - t0), "s")

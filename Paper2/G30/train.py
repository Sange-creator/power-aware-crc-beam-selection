"""SIMULATED. python3 train.py <name> <seed> <steps> <dev|final> : self-play of ../G28/train.py with noise and a chosen served beam."""
import importlib.util
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

H = Path(__file__).resolve().parent
sys.path.insert(1, str(H.parent / "G28"))
sp = importlib.util.spec_from_file_location("train28", H.parent / "G28/train.py")
t28 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(t28)
from net import DEV, K, Search  # noqa: E402

CK = t28.CK


class Play(t28.Play):
    def tower(self, j):
        if "noise" not in self.b:
            self.b["noise"] = torch.zeros(self.T, device=DEV)
        super().tower(j)  # draws a noise level that is replaced here
        s = self.sl[j]
        s["noise"] = 0. if self.g.random() < .2 else float(self.g.uniform(0, 1.2))
        self.b["noise"][j] = s["noise"]
        self.e[j] = torch.randn(self.q, K, device=DEV) * s["noise"]

    def step(self, z, s, y):
        self.y = y.detach()
        super().step(z, s)

    def served(self):
        return (self.dB.gather(2, self.y.argmax(-1, keepdim=True))[..., 0] >= -1) & self.read.any(-1)


def losses(z, s, y, G):
    G.y = y.detach()
    rank, stop, dn, n = t28.losses(z, s, G)
    c = G.read.sum(-1)
    lp = torch.log_softmax(y, -1)
    seen = ((G.dB >= -1) & G.read).any(-1) & (c > 0)  # a good beam has been read: choose it
    hit = -torch.logsumexp(torch.where(G.dB >= -1, lp, -1e9), -1).clamp(min=-50)
    w = seen.float() + .1 * ((c > 0) & ~seen).float()
    return rank, stop, (w * hit).sum() / w.sum().clamp(min=1), dn, n


def main(name, seed, steps, use, T=8, q=24, lr=1e-3):
    CK.mkdir(exist_ok=True)
    torch.manual_seed(seed)
    G = Play(t28.pool(use), T, q, np.random.default_rng(seed))
    net = Search().to(DEV).train()
    op = torch.optim.AdamW(net.parameters(), lr, weight_decay=1e-2)
    sc = torch.optim.lr_scheduler.OneCycleLR(op, lr, steps, pct_start=.05)
    ema = {k: v.detach().clone() for k, v in net.state_dict().items()}
    t0, run = time.time(), []
    for i in range(steps):
        z, s, y = net(G.state())
        a, e, h, dn, n = losses(z, s, y, G)
        op.zero_grad()
        (a + e + h).backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1)
        op.step(), sc.step()
        if i % 10 == 0:
            for k, v in net.state_dict().items():
                ema[k].lerp_(v.detach(), .02) if v.is_floating_point() else None
        G.step(z, s, y)
        if i % 50 == 0:
            run.append([x.item() for x in (a, e, h, dn, n)])
            assert np.isfinite(run[-1]).all(), "training diverged"
        if i % 1000 == 999 or i == 99:
            print(name, seed, i + 1, "rank %.3f stop %.3f choice %.3f found %.2f reads %.1f" % tuple(np.mean(run[-20:], 0)), f"{time.time() - t0:.0f} s", flush=True)
            torch.save(dict(ema={k: v.cpu() for k, v in ema.items()}, step=i + 1), CK / f"{name}_{seed}.part")  # survives a stop
    torch.save({k: v.cpu() for k, v in ema.items()}, CK / f"{name}_{seed}.pt")


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), int(a[3]), a[4])

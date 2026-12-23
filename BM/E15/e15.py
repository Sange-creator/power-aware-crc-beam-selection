"""E15: GRU on GPS and beam-power windows, random-window and whole-drive splits. MEASURED dev data.
Run: python3 BM/E15/e15.py SCENARIO [--epochs N]"""
import sys
from pathlib import Path

import numpy as np
import torch
from torch import nn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E11"))
import stage2 as s2  # noqa: E402

torch.set_num_threads(1)
T = 20
s = int(sys.argv[1])
if s not in s2.DEV:
    raise SystemExit("dev scenarios only")
EP = int(sys.argv[3]) if len(sys.argv) > 3 else 40


class Net(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.g, self.o = nn.GRU(d, 128, batch_first=True), nn.Sequential(nn.Dropout(.1), nn.Linear(128, 64))

    def forward(self, x):
        return self.o(self.g(x)[0][:, -1])


def windows(X, seq):
    """Last T steps of the same drive, left-padded with zeros."""
    W = np.zeros((len(X), T, X.shape[1]), np.float32)
    start = np.r_[0, np.flatnonzero(np.diff(seq)) + 1]
    first = start[np.searchsorted(start, np.arange(len(X)), "right") - 1]
    for i in range(len(X)):
        a = max(first[i], i - T + 1)
        W[i, T - (i - a + 1):] = X[a:i + 1]
    return W


def fit(W, y, tr, va, te, seed):
    torch.manual_seed(seed)
    n = Net(W.shape[2])
    op = torch.optim.Adam(n.parameters(), 2e-3, weight_decay=1e-5)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(op, EP)
    X, Y, best = torch.tensor(W), torch.tensor(y), (-1, 0)
    acc = lambda k: (n(X[k]).argmax(1) == Y[k]).float().mean().item()  # noqa: E731
    for _ in range(EP):
        n.train()
        for b in torch.tensor(tr)[torch.randperm(len(tr))].split(64):
            x = X[b].clone()
            x[..., :2] += .02 * torch.randn_like(x[..., :2])
            op.zero_grad()
            nn.functional.cross_entropy(n(x), Y[b]).backward()
            op.step()
        sch.step()
        n.eval()
        with torch.no_grad():
            best = max(best, (acc(va), acc(te)))
    return best[1]


xy, P, seq = s2.load(s)
y = P.argmax(1)
g = 2 * (xy - xy.min(0)) / (xy.max(0) - xy.min(0)) - 1
p = 4 * (P / P.max(1, keepdims=True)) - 2
now = windows(np.c_[g, p], seq)
past = now.copy()
past[:, -1, 2:] = 0
W = {"G": now[:, :, :2], "PAST": past, "NOW": now}
ids, out = np.unique(seq), []
for split in ("random", "drives"):
    r = {k: [] for k in W}
    for seed in range(2):
        rng = np.random.default_rng(seed)
        u = rng.permutation(len(y)) / len(y) if split == "random" else (rng.permutation(len(ids)) / len(ids))[np.searchsorted(ids, seq)]
        tr, va, te = (np.flatnonzero(m) for m in (u < .6, (u >= .6) & (u < .8), u >= .8))
        for k in W:
            r[k].append(fit(W[k], y, tr, va, te, seed))
    out.append(f"scenario {s} {split:6s} " + "  ".join(f"{k} {np.mean(v):.3f}" for k, v in r.items()))
print("\n".join(out))
(HERE / f"out_{s}.txt").write_text("\n".join(out) + "\n")

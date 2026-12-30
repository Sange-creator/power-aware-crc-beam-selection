"""G36 search in padded groups of splits. Save served loss before thresholding."""

from pathlib import Path
import sys
import time
import numpy as np
import torch

H = Path(__file__).resolve().parent
P = H.parent
sys.path[1:1] = [str(P / d) for d in ("G63", "G38", "G45", "G40", "G48")]
import g63, g38, g45, g40, g48, g36

g63.mirror()
g48.H = H
models, pack, _ = g36.world(64)
start = time.time()


def prepare(t, n, size):
    length = len(t["r"])
    ix = np.arange(size) % length
    x, d, v = pack(t | {k: t[k][ix] for k in ("r", "a", "V", "dB")})
    if n < 25:
        for key in ("cr", "cang", "cd", "cpk"):
            x[key] = x[key][:, torch.arange(25) % n]
        x["m"][:, n:] = 0
    return x, d, v


@torch.no_grad()
def search(model, x, d, v, b):
    rule = g36.rule(64) if b == 4 else g36.OLD
    read = torch.zeros_like(d, dtype=torch.bool)
    losses = []
    scores = []
    for i in range(48 // b + 1):
        z, s, y = model(dict(x, obs=read.float(), val=v * read))
        if i:
            losses.append(d.gather(2, y.argmax(-1, keepdim=True))[..., 0])
            scores.append(torch.sigmoid(s))
        if i * b < 48:
            read = g36.choose(
                torch.softmax(torch.where(read, -1e9, z), -1), read, b, rule
            )
    return torch.stack(losses, -1).cpu().numpy(), torch.stack(scores, -1).cpu().numpy()


def play(name, nets, b=4, n=25):
    for g in g63.C:
        target = H / f"trace_{name}_{g}.npz"
        if target.exists():
            continue
        tasks = [g40.task(g, j, n)[0] for j in range(100)]
        rows = {}
        plays = []
        size = max(len(t["r"]) for t in tasks)
        for j in range(0, 100, 20):
            group = tasks[j : j + 20]
            xs, ds, vs = zip(*(prepare(t, n, size) for t in group))
            x = {k: torch.cat([v[k] for v in xs]) for k in xs[0]}
            loss, prob = map(
                np.stack,
                zip(*(search(m, x, torch.cat(ds), torch.cat(vs), b) for m in nets)),
            )
            for i, t in enumerate(group):
                d, p = loss[:, i, : len(t["r"])], prob[:, i, : len(t["r"])]
                rows[f"ok{j + i}"] = d >= -1
                rows[f"p{j + i}"] = p
                if name in ("net4", "net1"):
                    plays.append(
                        np.stack(
                            [g48.served(g40.D, a, q, 0.05, b) for a, q in zip(d, p)]
                        )
                    )
        if plays:
            g48.save(name, g, plays)
        np.savez(target, **rows)
        print(name, g, round(time.time() - start), flush=True)


g63.S7.H, g63.S7.SITES = H, g63.C
g63.S7.ordernet()
for b in (4, 1):
    play(f"net{b}", models, b)
for n in g40.NC:
    play(f"net_{n}", models, n=n)
for v in g38.V.OF[64]:
    play("64_" + v, [g38.V.load(64, v, r) for r in g38.runs(64, v)])
g45.variants()
for v in g45.SHOWN:
    play("64_" + v, [g38.V.load(64, v, r) for r in g38.runs(64, v)])

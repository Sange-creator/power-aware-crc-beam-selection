"""Replay the frozen G63 search; only the calibration labels change."""

import sys, time
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent
P = H.parent
sys.path[1:1] = [str(P / d) for d in ("G63", "G48", "G27")]
import g63, g36

Q, G, M = g63.Q, g63.G, g63.g37
g63.mirror()
S = Q.SITES
levels = (0.1, 0.05, 0.02, 0.01)
start = time.monotonic()


def tasks(g, arm):
    if arm == "sim":
        return [(t, None) for t in M.sim()]
    if arm == "mixed":
        return [M.D.measured(g, M.src(g), j) for j in range(100)]
    return [
        (Q.g44.task(g, *x), np.full(len(x[2]), 1 / len(x[2])))
        for j in range(Q.g44.draws(g))
        for x in Q.sets(g, j)
    ]


def score(d, p, b, cut):
    return M.logodds(p) - cut * b * np.arange(1, d.shape[-1] + 1)


def evaluate(d, p, w, b, cut, limits):
    s = score(d, p, b, cut)
    out = []
    for i, tol in enumerate((1.0, 0.5)):
        c = np.sort(np.where(d[:19] < -tol, s[:19], np.inf).min(1))
        thresholds = [c[1], c[0], *limits[i]]
        stop = s[19:, None, :] < np.array(thresholds)[None, :, None]
        first = stop.argmax(-1)
        n = np.where(stop.any(-1), b * (first + 1), 64)
        loss = np.where(n == 64, 0, -np.take_along_axis(d[19:], first, 1))
        out.append(np.stack([w @ (loss > tol), w @ n, w @ (loss > 0.5)], -1))
    return np.array(out)


def save(name, g, arm, values):
    target = H / f"{name}_{arm}_{g}.npy"
    temp = target.with_suffix(".partial.npy")
    np.save(temp, np.array(values))
    temp.replace(target)
    print(name, arm, g, round(time.monotonic() - start), flush=True)


def network():
    import torch

    models, pack, _ = g36.world(64)

    @torch.no_grad()
    def grouped(group, b):
        size = max(len(t["r"]) for t, w in group)
        batch = []
        for t, w in group:
            ix = np.arange(size) % len(t["r"])
            batch.append(pack(t | {k: t[k][ix] for k in ("r", "a", "V", "dB")}))
        x = {k: torch.cat([v[0][k] for v in batch]) for k in batch[0][0]}
        d, v = [torch.cat([a[i] for a in batch]) for i in (1, 2)]
        for m in models:
            read = torch.zeros_like(d, dtype=torch.bool)
            loss, prob = [], []
            for i in range(48 // b + 1):
                z, s, y = m(dict(x, obs=read.float(), val=v * read))
                if i:
                    loss.append(d.gather(2, y.argmax(-1, keepdim=True))[..., 0])
                    prob.append(torch.sigmoid(s))
                if i * b < 48:
                    read = g36.choose(
                        torch.softmax(torch.where(read, -1e9, z), -1),
                        read,
                        b,
                        rule if b == 4 else g36.OLD,
                    )
            yield (
                torch.stack(loss, -1).cpu().numpy(),
                torch.stack(prob, -1).cpu().numpy(),
            )

    rule = g36.rule(64)
    for b, arm in [(4, "sim"), (4, "order")]:
        for g in ["dev"] if arm == "sim" else S:
            name = f"net{b}"
            target = H / f"{name}_{arm}_{g}.npy"
            if target.exists():
                if arm == "sim":
                    limits = np.load(target)
                continue
            data = tasks(g, arm)
            step = max(1, 2400 // max(len(t["r"]) for t, w in data))
            result = [[] for _ in models]
            for j in range(0, len(data), step):
                group = data[j : j + step]
                for r, (db, pr) in enumerate(grouped(group, b)):
                    for (t, w), d, p in zip(group, db, pr):
                        d, p = d[: len(t["r"])], p[: len(t["r"])]
                        if arm == "sim":
                            result[r].append(low(d, p, 0.05))
                        else:
                            result[r].append(
                                evaluate(
                                    d, p, w, b, 0.05, limits[r] if b == 4 else [[], []]
                                )
                            )
            if arm == "sim":
                limits = np.array([thresholds(a) for a in result])
                save(name, g, arm, limits)
            else:
                save(name, g, arm, np.mean(result, 0))


def low(d, p, cut):
    s = score(d, p, 4, cut)
    return np.stack([np.where(d < -tol, s, np.inf).min(1) for tol in (1.0, 0.5)])


def thresholds(a):
    return np.array([[Q.level(row, q) for q in levels] for row in np.concatenate(a, 1)])


if __name__ == "__main__":
    network()

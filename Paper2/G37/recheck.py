"""Plain loops, every fifth split: misses and readings of the 4-per-round searches with the local and the copied threshold."""
import math
import numpy as np
import g37
from g37 import D, SITES, src
cut = {"net4": .05, "gp4": g37.json.load(open(g37.P2 / "G35/cut64.json"))["gp"]}
T = np.load("table.npz")
for k in cut:
    z = np.load(f"trace_{k}_sim.npz")
    out = []
    for g in SITES:
        y, tot = np.load(f"trace_{k}_{g}.npz"), []
        for j in range(0, 100, 5):
            w = D.measured(g, src(g), j)[1]
            for r in range(len(y["ok0"])):
                ok, p, lam2 = y[f"ok{j}"][r], y[f"p{j}"][r], g37.simlam(z, r, cut[k], 4)
                sc = lambda u, i: math.log(min(max(float(p[u, i]), 1e-6), 1 - 1e-6) / (1 - min(max(float(p[u, i]), 1e-6), 1 - 1e-6))) - cut[k] * 4 * (i + 1)  # noqa: E731
                C = sorted(min([sc(u, i) for i in range(12) if not ok[u, i]], default=math.inf) for u in range(19))
                a = [0.] * 3
                for u in range(19, len(ok)):
                    for lam, q in ((C[1], 0), (lam2, 2)):
                        i = next((i for i in range(12) if sc(u, i) < lam), None)
                        a[q] += w[u - 19] * (i is not None and not ok[u, i])
                        if q == 0:
                            a[1] += w[u - 19] * (64 if i is None else 4 * (i + 1))
                tot.append(a)
        out.append(np.mean(tot, 0))
    o = np.array(out)
    o = np.r_[o[:5], o[5:].mean(0, keepdims=True)]
    m = T[k].mean(1)
    print(k, "plain loops, 20 splits: readings", o[:, 1].mean().round(2), "misses", (100 * o[:, 0]).round(1), "copied", (100 * o[:, 2]).round(1), "| table, 100 splits:", m[:, 0, 1].mean().round(2), (100 * m[:, 0, 0]).round(1), (100 * m[:, 2, 0]).round(1))

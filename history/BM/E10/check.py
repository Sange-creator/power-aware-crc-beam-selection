"""E10 cross-check with plain loops (checks 2 and 4): one network, tower E, sigma 0.2 and 0.5, arm R.
Recomputes K and true miss for C0, C1 and C2, and splits C0's misses into the part theory covers (score above K) and
the rest (requests that a full sweep also misses, counted when the rule falls back to reading everything).
Only the network training, the noise draws and the split design are shared with e10.py. Run: python3 BM/E10/check.py"""
import numpy as np
import torch

import e10
from e10 import HERE, L9, N, SEED, SPL, e1, e8

NAME, PAT, g = "8/3 2x128 best", "8/3", "E"
torch.set_num_threads(4)
P, sc, key = e8.tower(g)
B, nonB = L9.grid(PAT)
nets = [L9.train(L9.sources(g), B, "2x128", "best", 0, s) for s in L9.SEEDS]
z = np.load(HERE / "scores" / f"{g}_8-3.npz")
li, gi, thr = list(z["names"]).index(NAME), e1.TOWERS.index(g), 10 ** 0.1
out = [f"{NAME}, tower {g}, arm R"]
for sd in (0.2, 0.5):
    si = e10.SIG.index(sd)
    W = [e10.noisy(P, sd, gi, si, d) for d in range(10)]
    miss, score = [], {"C0": [], "C1": [], "C2": []}
    for d in range(10):
        order = L9.order_of(sum(L9.predict(nets, W[d], B)), nonB)
        md, sd_ = [], {r: [] for r in score}
        for i in range(len(P)):
            best = max(B, key=lambda b: W[d][i, b])
            pick = [best]
            for b in order[i]:
                if W[d][i, b] > W[d][i, best]:
                    best = b
                pick.append(best)
            for r, R in (("C0", P[i]), ("C1", W[d][i]), ("C2", W[(d + 3) % 10][i])):
                bad = [R[b] * thr < max(R) for b in pick]
                sd_[r].append(max([k + 1 for k, x in enumerate(bad) if x], default=0))
                if r == "C0":
                    md.append(bad)
        miss.append(np.array(md))
        for r in score:
            score[r].append(np.array(sd_[r]))
    drives, M = np.unique(key), len(nonB)
    tot = {r: [0, 0, 0, 0] for r in score}
    for s in range(SPL):
        cal, te = e1.designs(key, None, drives, None, np.random.default_rng([SEED + s, gi, 0]), "R")[1][N]
        for ri, r in enumerate(score):
            K = max(score[r][s % 10][cal])  # largest score: the conformal quantile for n = 49, target 0.02
            t = (s + 6) % 10
            a = tot[r]
            a[0] += miss[t][te, min(K, M)].sum()
            a[1] += (score["C0"][t][te] > K).sum()
            a[2] += len(te)
            a[3] += min(K, M) == z["K"][li, si, ri, 0, 0, 0, s]
    r1 = z["T"][0].astype(float)
    for ri, r in enumerate(score):
        k = z["K"][li, si, ri, 0, 0, 0].astype(int)
        X = z["C"][li, si, (np.arange(SPL) + 6) % 10, 0, k] * r1
        a = tot[r]
        out.append(f"sigma {sd} {r}: loop miss {a[0] / a[2]:.5f}, e10 {X.sum() / (r1 @ z['cnt']).sum():.5f}; K equal in {a[3]} of {SPL} splits"
                   + (f"; share with score above K (what theory bounds by 0.02) {a[1] / a[2]:.4f}, full sweep misses {miss[0][:, -1].mean():.4f}" if r == "C0" else ""))
(HERE / "check.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))

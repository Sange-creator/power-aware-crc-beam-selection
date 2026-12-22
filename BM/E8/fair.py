"""E8 post-gate fairness check (EXPLORATORY): untuned network on shifted grids. Rules: PROTOCOL.md section 5."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

import numpy as np
import torch

import e8
from e8 import ALPHA, HERE, N, THR, e1

SP = 300


def job(g):
    torch.set_num_threads(1)
    P, sc, key = e8.tower(g)
    drives, thr = np.unique(key), P.max(1) * THR
    src = np.concatenate([e8.tower(h)[0] for h in e1.TOWERS if h != g])
    des = [e1.designs(key, None, drives, None, np.random.default_rng([146_000 + s, e1.TOWERS.index(g)]), "R")[1][N] for s in range(SP)]
    w = np.zeros(len(P))
    for _, te in des:
        w[te] += 1
    w /= w.sum()
    sim = [(n, float(w @ (v < thr)), float(w @ k)) for n, v, k in e8.searches(P)]
    sm, sr = np.array([x[1] for x in sim]), np.array([x[2] for x in sim])
    L = []
    for st, off in ((8, 0), (6, 1), (8, 3), (10, 1), (12, 3)):
        B = np.arange(off, 64, st)
        nonB = np.setdiff1d(np.arange(64), B)
        X, Xt = e1.inputs(src, None, B, False), torch.tensor(e1.inputs(P, None, B, False))
        S = {}
        for sd in e1.MODEL_SEEDS:
            net = e1.pretrain(X, src.argmax(1), sd)
            with torch.no_grad():
                o = np.argsort(-net(Xt).numpy()[:, nonB], 1, kind="stable")
            S[sd] = e1.scores(e1.served_curve(P, B, nonB, o), thr)
        m = r = n = 0
        for s, (cal, te) in enumerate(des):
            k = e1.conf_K(S[s % 3][cal], ALPHA, len(nonB))
            m, r, n = m + (S[s % 3][te] > k).sum(), r + (len(B) + k) * len(te), n + len(te)
        um, ur = m / n, r / n
        i = e8.best(sm, sr, um)
        fk = [np.mean([w @ (S[sd] > k) for sd in S]) for k in range(13)]
        L.append(f"{g} grid {st}/{off} ({len(B)} beams): conformal miss {um:.4f} readings {ur:.2f}; best simple {sim[i][0]} {sr[i]:.2f}; "
                 f"saving {sr[i] - ur:+.2f} | fixed K miss (simple best) at readings " + ", ".join(
                     f"{len(B) + k}: {fk[k]:.4f} ({sm[sr <= len(B) + k + 1e-9].min():.4f})" for k in (1, 2, 3, 4, 6)))
    return L


if __name__ == "__main__":
    with ProcessPoolExecutor(3, mp_context=get_context("spawn")) as ex:
        L = [x for r in ex.map(job, e1.TOWERS) for x in r]
    t = "EXPLORATORY post-gate fairness check, MEASURED DEV.\n" + "\n".join(L) + "\n"
    (HERE / "fair.txt").write_text(t)
    print(t)

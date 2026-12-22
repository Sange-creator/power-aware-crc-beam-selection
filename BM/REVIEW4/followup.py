"""Review 4, S6 and S7. Rules: BM/REVIEW4/PROTOCOL.md. EXPLORATORY, MEASURED dev data.
Run: python3 BM/REVIEW4/followup.py"""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

import numpy as np
import torch

import stress
from stress import HERE, L9, e1, e8


def all_starts(P):
    """E8's family (window, side, interp, halving) for every grid start."""
    J, r = np.arange(64)[None], np.arange(len(P))
    for s in range(2, 17):
        for off in range(s):
            G = np.arange(off, 64, s)
            nonG = np.setdiff1d(np.arange(64), G)
            grid = np.isin(np.arange(64), G)[None]
            b0 = G[P[:, G].argmax(1)]
            for h in range(s + 1):
                m = grid | (np.abs(J - b0[:, None]) <= h)
                yield f"s{s}o{off}-win{h}", np.where(m, P, 0).max(1), m.sum(1)
            for kind, o in (("side", e1.geo_order(P, G, nonG)), ("interp", e8.interp_order(P, G, nonG))):
                cm = e1.served_curve(P, G, nonG, o)
                for k in range(1, 13):
                    yield f"s{s}o{off}-{kind}{k}", cm[:, k], np.full(len(P), len(G) + k)
            m, h = np.repeat(grid, len(P), 0), -(-s // 2)
            while True:
                b = np.where(m, P, 0).argmax(1)
                for d in (-h, h):
                    ok = (b + d >= 0) & (b + d < 64)
                    m[r[ok], (b + d)[ok]] = True
                if h == 1:
                    break
                h = -(-h // 2)
            yield f"s{s}o{off}-halving", np.where(m, P, 0).max(1), m.sum(1)


def s6(g):
    P, _, key = e8.tower(g)
    drives, thr, w = np.unique(key), P.max(1) * e8.THR, np.zeros(len(P))
    for s in range(e8.SPL):
        w[e1.designs(key, None, drives, None, np.random.default_rng([e8.SEED + s, e1.TOWERS.index(g), 0]), "R")[1][e8.N][1]] += 1
    w /= w.sum()
    X = {n: (float(w @ (v < thr)), float(w @ k)) for n, v, k in all_starts(P)}
    for n, v, k in e8.searches(P):  # the two-start family is contained in this one, with equal values
        assert np.allclose(X[n], (w @ (v < thr), w @ k)), n
    return g, X


def s7(g):
    torch.set_num_threads(1)
    P = e8.tower(g)[0]
    B = L9.grid("8/3")[0]
    src = L9.sources(g)
    nets = [L9.train(src, B, "3x512", "all", 1, s, seq=True) for s in L9.SEEDS]
    first = L9.seq_order
    rng = np.random.default_rng([151_000, e1.TOWERS.index(g)])
    L = {}
    for sd in (0, 0.3, 0.5):
        for _ in range(3 if sd else 1):
            V = P * 10 ** (rng.normal(0, sd, P.shape) / 10) if sd else P
            R, M = torch.tensor(V), torch.zeros(len(P), 64, dtype=torch.bool)
            M[:, B] = True
            q = [np.tile(B, (len(P), 1))]
            with torch.no_grad():
                for _ in range(3):
                    j = sum(n(L9.seq_input(R, M)) for n in nets).masked_fill(M, -torch.inf).argmax(1)
                    M[torch.arange(len(P)), j] = True
                    q.append(j.numpy()[:, None])
            q = np.concatenate(q, 1)
            if not sd:
                z = np.load(L9.OUT / f"{g}_SEQ_8-3_3x512.npz")["SEQ 8/3 aug"][:, :3]
                same = (z == q[:, 8:]).mean()
            L.setdefault(("SEQ 11", sd), []).append((stress.serve(P, V, q) > 1).mean())
            L.setdefault(("interp 13", sd), []).append((stress.serve(P, V, stress.interp(V, 1)) > 1).mean())
    return [f"S7 {g} {n}: miss at noise 0/0.3/0.5 dB " + " / ".join(f"{np.mean(L[n, s]):.4f}" for s in (0, .3, .5))
            for n in ("SEQ 11", "interp 13")] + [f"S7 {g}: retrained network repeats {same:.4f} of the saved reads"]


if __name__ == "__main__":
    with ProcessPoolExecutor(3, mp_context=get_context("spawn")) as ex:
        b = [ex.submit(s7, g) for g in e1.TOWERS]
        a = [ex.submit(s6, g) for g in e1.TOWERS]
        X = dict(f.result() for f in a)
        L = [x for f in b for x in f.result()]
    N = list(X["A"])
    for g in X:
        for lim in (0.02, 0.01):
            t = sorted((r, m, n) for n, (m, r) in X[g].items() if m <= lim)
            L.append(f"S6 {g}: {len(N)} searches, target {lim}: fewest readings {t[0][0]:.2f} ({t[0][2]}, miss {t[0][1]:.4f}); next {t[1][2]} {t[1][0]:.2f}, {t[2][2]} {t[2][0]:.2f}")
    for lim in (0.02, 0.01):
        t = sorted((max(X[g][n][1] for g in X), max(X[g][n][0] for g in X), n) for n in N if max(X[g][n][0] for g in X) <= lim)
        L.append(f"S6 one search for all three towers, target {lim}: " + "; ".join(f"{n} {r:.2f} readings, worst miss {m:.4f}" for r, m, n in t[:5]))
    for g in X:
        o = [h for h in X if h != g]
        t = sorted((sum(X[h][n][1] for h in o) / 2, max(X[h][n][0] for h in o), n) for n in N if max(X[h][n][0] for h in o) <= 0.02)[0]
        L.append(f"S6 chosen on {o}, used at {g}: {t[2]} miss {X[g][t[2]][0]:.4f} readings {X[g][t[2]][1]:.2f}")
    t = "Review 4 follow-up. EXPLORATORY, MEASURED dev data.\n" + "\n".join(L) + "\n"
    (HERE / "followup.txt").write_text(t)
    print(t)

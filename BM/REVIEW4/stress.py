"""Review 4 stress tests. Rules: BM/REVIEW4/PROTOCOL.md. EXPLORATORY; College Ave post hoc, descriptive.
Run: python3 BM/REVIEW4/stress.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E9"))
import learners as L9  # noqa: E402
from learners import e1, e8  # noqa: E402

R1 = 10 ** -0.1


def interp(V, start, k=2, stride=6):
    """Beams read by the interpolation search when it sees readings V."""
    G = np.arange(start, 64, stride)
    nonG = np.setdiff1d(np.arange(64), G)
    return np.concatenate([np.tile(G, (len(V), 1)), nonG[e8.interp_order(V, G, nonG)[:, :k]]], 1)


def serve(P, V, read):
    """Serve the beam that looks best in V among those read; judge it on P. Returns loss in dB."""
    r = np.arange(len(P))
    b = read[r, np.take_along_axis(V, read, 1).argmax(1)]
    return 10 * np.log10(P.max(1) / P[r, b])


def dev(g):
    torch.set_num_threads(1)
    P, sc, key = e8.tower(g)
    drives, L, r = np.unique(key), [], len(P)
    L.append(f"S1 {g}: miss by grid start 0-5: " + " ".join(f"{(serve(P, P, interp(P, s)) > 1).mean():.4f}" for s in range(6)))
    src = L9.sources(g)
    nets = {"E8 network, 10 readings": ("8/0", [L9.train(src, L9.grid("8/0")[0], "2x128", "best", 0, s) for s in L9.SEEDS], 2),
            "augmented network, 12 readings": ("6/1", [L9.train(src, L9.grid("6/1")[0], "2x128", "soft", 1, s) for s in L9.SEEDS], 1)}

    def reads(V):
        d = {"full sweep, 64 readings": np.tile(np.arange(64), (r, 1)), "interpolation, 13 readings": interp(V, 1)}
        for n, (p, ns, k) in nets.items():
            B, nonB = L9.grid(p)
            d[n] = np.concatenate([np.tile(B, (r, 1)), L9.order_of(sum(L9.predict(ns, V, B)), nonB)[:, :k].astype(int)], 1)
        return d
    rng = np.random.default_rng([150_000, e1.TOWERS.index(g)])
    T = {}
    for sd in (0, 0.3, 0.5):
        for _ in range(5 if sd else 1):
            V = P * 10 ** (rng.normal(0, sd, P.shape) / 10) if sd else P
            for n, q in reads(V).items():
                T.setdefault((n, sd), []).append(serve(P, V, q))
    for n in dict.fromkeys(k[0] for k in T):
        L.append(f"S2 {g} {n}: miss at noise 0/0.3/0.5 dB: " + " / ".join(f"{(np.array(T[n, s]) > 1).mean():.4f}" for s in (0, .3, .5))
                 + f"; S4 mean loss (no noise) {T[n, 0][0].mean():.3f} dB, 2 dB miss {(T[n, 0][0] > 2).mean():.4f}")
        m = np.array([(T[n, 0][0][key == d] > 1).sum() for d in drives])
        if m.sum():
            L.append(f"S3 {g} {n}: {m.sum()} misses in {len(P)} samples, from {(m > 0).sum()} of {len(drives)} drives; worst 3 hold {np.sort(m)[-3:].sum() / m.sum():.0%}")
    ok, x = P >= P.max(1, keepdims=True) * R1, []
    for s in range(200):
        cal, te = e1.designs(key, None, drives, None, np.random.default_rng([e8.SEED + s, e1.TOWERS.index(g), 0]), "R")[1][49]
        left, ch = ok[cal].copy(), []
        for _ in range(13):
            # most newly covered sweeps; ties: covers most sweeps overall, then the beam farthest from those chosen
            far = np.array([min([abs(j - c) for c in ch], default=0) for j in range(64)])
            j = np.lexsort((-far, -ok[cal].sum(0), -left.sum(0)))
            j = next(b for b in j if b not in ch)
            ch.append(int(j))
            left[left[:, j]] = False
        x.append([(~ok[te][:, ch].any(1)).sum(), len(te)])
    x = np.array(x).sum(0)
    L.append(f"S5 {g}: 13 fixed beams chosen from 49 local sweeps: miss {x[0] / x[1]:.4f}")
    return L


def college():
    sys.path.insert(0, str(HERE.parent / "E4"))
    import e4
    L = []
    for g in ("CA1", "CA2"):
        P = np.asarray(e4.ca_tower(g)["power"], float)
        L.append(f"S1 {g} (post hoc): miss by grid start 0-5: " + " ".join(f"{(serve(P, P, interp(P, s)) > 1).mean():.4f}" for s in range(6)))
    return L


if __name__ == "__main__":
    with ProcessPoolExecutor(3, mp_context=get_context("spawn")) as ex:
        c = ex.submit(college)
        L = [x for r in ex.map(dev, e1.TOWERS) for x in r] + c.result()
    us, cut = 8.92, 3
    L.append(f"S4 airtime: {cut} readings = {cut * us:.0f} us = {cut * us / 20000:.2%} of a 20 ms period; 13 readings {13 * us / 20000:.2%}; 64 readings {64 * us / 20000:.2%}")
    t = "Review 4 stress tests. EXPLORATORY, MEASURED. College Ave post hoc, descriptive.\n" + "\n".join(sorted(L)) + "\n"
    (HERE / "stress.txt").write_text(t)
    print(t)

"""SIMULATED. S2 gate and S3 city curve (PROTOCOL.md; frozen recipe in ROUNDS.md: average of seeds 0, 1, 2).
  python3 s2.py train <model> <seed> <number of cities> <steps>
  python3 s2.py eval <model>            gate on San Francisco and Columbus, 15 cities
  python3 s2.py curve <model>           by number of training cities, and without the map"""
import sys
import time

import numpy as np

import s1
import torch
import models as M
from r3 import Mean

ALL = tuple(c for c in s1.CITIES if c not in s1.VAL)
ORDER = [ALL[i] for i in np.random.default_rng(4).permutation(len(ALL))]  # nested city sets
CAP = 43  # from the dev cities


def get(nm, tag):
    net = s1.make(nm)
    net.load_state_dict(torch.load(s1.CK / f"s2_{nm}_{tag}.pt", weights_only=True))
    return net.to(M.DEV).eval()


def group(nm, nc):
    return Mean([get(nm, f"{nc}_{s}") for s in (0, 1, 2)]).eval()


def boot(x, y):
    """Saving of x against y (towers x splits of readings), interval from resampling towers."""
    g = np.random.default_rng(0).integers(0, len(x), (5000, len(x)))
    a, b = x.mean(1), y.mean(1)
    return 1 - a.mean() / b.mean(), *np.percentile(1 - a[g].mean(1) / b[g].mean(1), [2.5, 97.5])


def main():
    nm = sys.argv[2]
    if sys.argv[1] == "train":
        seed, nc, steps = map(int, sys.argv[3:6])
        t = time.time()
        torch.manual_seed(seed)
        net = M.train(s1.make(nm), [M.load(c, i) for c in ORDER[:nc] for i in range(3)], steps, seed=seed, T=8, n=32, log=500)
        torch.save(net.cpu().state_dict(), s1.CK / f"s2_{nm}_{nc}_{seed}.pt")
        print(nm, seed, nc, ORDER[:nc], round(time.time() - t), "s", flush=True)
        return
    curve = sys.argv[1] == "curve"
    if curve:
        nets = {f"Ray {c} cities": group(nm, c) for c in (3, 6, 10, 15)} | {"Ray 15 no map": group(nm + "-nomap", 15)}
    else:
        nets = {"Ray2 average": group(nm, 15)}
    r, _ = s1.evaluate(s1.VAL, nets, n=40 if curve else 100, cap=CAP, seed=2)
    L = [f"{'S3 cities' if curve else 'S2 gate'} {nm}. SIMULATED. {s1.VAL}"] + s1.show(r, s1.VAL)
    if not curve:
        T = [(c, i) for c in s1.VAL for i in range(3)]
        rd = lambda m, nc, j=1, tw=T: np.stack([np.mean([r[t, k, nc][:, j] for k in m], 0) for t in tw])  # noqa: E731
        ours, ok = list(nets), {}
        for nc in s1.CTX:
            for c in s1.VAL:
                tw = [t for t in T if t[0] == c]
                x, f = rd(ours, nc, 1, tw), rd(["Free search"], -1, 1, tw)
                rv = min(("Point", "Lookup", "Hybrid"), key=lambda k: rd([k], nc, 1, tw).mean())
                y, ms = rd([rv], nc, 1, tw), rd(ours, nc, 0, tw)
                se = ms.std() / np.sqrt(ms.size)
                ok[nc, c] = 1 - x.mean() / f.mean(), 1 - x.mean() / y.mean(), ms.mean() <= .1 + 2 * se
                L.append(f"{nc:2d} sweeps {c:13s} saving vs free {ok[nc, c][0]:+.1%}; vs {rv} {ok[nc, c][1]:+.1%}; miss {ms.mean():.3f} (limit {.1 + 2 * se:.3f}); seeds {[round(float(rd([k], nc, 1, tw).mean()), 1) for k in ours]}")
            best = min(("Point", "Lookup", "Hybrid"), key=lambda k: rd([k], nc).mean())
            x, y = rd(ours, nc), rd([best], nc)
            L.append(f"{nc:2d} sweeps all six towers vs {best}: {'%+.1f%% [%+.1f%%, %+.1f%%]' % tuple(100 * v for v in boot(x, y))}; fewer at {(x.mean(1) < y.mean(1)).sum()}/6; vs free {'%+.1f%% [%+.1f%%, %+.1f%%]' % tuple(100 * v for v in boot(x, rd(['Free search'], -1)))}")
            ok[nc, "n"] = (x.mean(1) < y.mean(1)).sum()
        p2 = lambda nc: all(ok[nc, c][1] >= .1 for c in s1.VAL) and ok[nc, "n"] >= 5  # noqa: E731
        L.append(f"P1 {all(ok[25, c][0] >= .3 for c in s1.VAL)}  P2 {p2(25)}  P3 {all(ok[25, c][2] for c in s1.VAL)}  P4 {p2(6)}")
    (s1.H / ("s3.txt" if curve else "s2.txt")).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

"""Exploratory, after the result: other sizes of the second look in T1. Stored Nepal searches (G31), 1 dB, 4 per round. python3 sens.py"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import stress

I = [np.arange(9), np.arange(9, 12), np.arange(12, 15), np.arange(15, 18)]


def job(a):
    stress.T1, stress.R = a[0], 20
    return stress.table(("A2", 1., 1., 4, ["BeamCount", "rival", *stress.NET], a[1], 0))


if __name__ == "__main__":
    L = ["Exploratory. 1 dB, 4 per round, Nepal. Beams kept x extra readings: network (mean of 3) | best rival at its best cut; saving; share where the certified fallback is used"]
    with ProcessPoolExecutor(3) as ex:
        for t in ((1, 0), (4, 4), (8, 4), (8, 8), (16, 8), (16, 16)):
            X = np.stack(list(ex.map(job, [(t, j) for j in range(18)])))
            m = np.mean([X[i].mean(0) for i in I], 0)
            n, (q, c) = m[2:5, 3].mean(0), np.unravel_index(m[:2, :, 0].argmin(), (2, 5))
            v = m[q, c]
            L.append(f"{t[0]:2d} x {t[1]:2d} ({256 + t[0] * t[1]} readings): {n[0]:6.1f} ({n[1]:.4f}) | {v[0]:6.1f} ({v[1]:.4f}); saving {1 - n[0] / v[0]:.1%}; certified {n[3]:.3f}; T1 alone for everyone {m[-1, 0, 0]:.1f} ({m[-1, 0, 1]:.4f})")
            print(L[-1], flush=True)
    open("sens.txt", "w").write("\n".join(L) + "\n")

"""Plain loops, own noise, none of the scoring code of g41.py. Readings and true misses with labels (16, 16), noisy context, cut 0.1, first network and GP-EI."""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
CITY = ("g9_nairobi", "g9_prague", "g9_dhaka", "sanfrancisco", "columbus")


def one(a):
    c, tw, s = a
    D = np.load(H.parent / f"G28/matched/{CITY[c]}_{tw}_0.5.npz")["db"].astype(float)
    g, out = np.random.default_rng([99, c, tw]), []
    for name in ("net0", "gp"):
        z, rows = np.load(H / f"trace_{name}_{c}_{tw}_{s}_noisy.npz"), []
        for j in range(8):
            U = []
            for u in range(D.shape[1]):
                d = D[j, u]
                scan = [x + s * g.normal() for x in d]
                order = sorted(range(256), key=lambda b: -scan[b])
                bf = max(order[:8], key=lambda b: d[b] + s / math.sqrt(8) * g.normal())
                path, chance = [int(b) for b in z["b"][j, u]], z["p"][j, u].astype(float)
                again = {b: d[b] + s / 4 * g.normal() for b in set(order[:16]) | set(path) | {bf}}
                top = max(again.values())
                score = [math.log(min(max(q, 1e-6), 1 - 1e-6) / (1 - min(max(q, 1e-6), 1 - 1e-6))) - .1 * 4 * (i + 1) for i, q in enumerate(chance)]
                fails = [v for v, b in zip(score, path) if again[b] < top - 1]
                U.append((score, [d[b] < max(d) - 1 for b in path], min(fails, default=math.inf), again[bf] < top - 1, d[bf] < max(d) - 1))
            for _ in range(30):
                p = g.permutation(len(U))
                ca, te = [U[i] for i in p[:19]], [U[i] for i in p[19:]]
                m = 0 if g.random() < .002 / .05 else 1
                bad = sum(x[3] for x in ca)
                if bad > m:  # certified fallback, about 1,150 readings at 1 dB, 640 at 0.5 dB, no miss
                    rows.append((1150 if s == 1 else 640, 0))
                    continue
                lam = sorted(x[2] for x in ca if not x[3])[m - bad]
                r = f = 0
                for x in te:
                    k = next((i for i, v in enumerate(x[0]) if v < lam), None)
                    r += 392 if k is None else 4 * (k + 1)
                    f += x[4] if k is None else x[1][k]
                rows.append((r / len(te), f / len(te)))
        out.append(np.mean(rows, 0))
    return out


if __name__ == "__main__":
    for s in (1., .5):
        with ProcessPoolExecutor(4) as ex:
            R = np.array(list(ex.map(one, [(c, tw, s) for c in range(5) for tw in range(3)])))
        for i, n in enumerate(("net run 0", "GP-EI, cut .1")):
            print(s, "dB", n, "readings", R[:, i, 0].mean().round(1), "misses", R[:, i, 1].mean().round(4))

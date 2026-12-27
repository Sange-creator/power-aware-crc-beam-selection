"""G39 and G40 again with plain loops, no shared scoring code. 20 of 100 splits; subsets of 9 drawn anew."""
import math
import sys

import numpy as np

sys.path[1:1] = ["../G37"]
import g37  # loader of the test weights only

SITES = ("A", "B", "E", "F", "H", "C1", "C2")
CUT = dict(net=.05, gp=0., ei=0.)


def score(p, price):
    return [math.log(min(max(float(x), 1e-6), 1 - 1e-6) / (1 - min(max(float(x), 1e-6), 1 - 1e-6))) - price * (i + 1) for i, x in enumerate(p)]


def run(files, price, nine):
    g, S = np.random.default_rng(77), []
    for site in SITES:
        z = np.load(files % site)
        R = []
        for j in range(0, 100, 5):
            w = g37.D.measured(site, g37.src(site), j)[1]
            for r in range(len(z["ok0"]) if z["ok0"].ndim == 3 else 1):
                ok, p = (z[f"ok{j}"][r], z[f"p{j}"][r]) if z["ok0"].ndim == 3 else (z[f"ok{j}"], z[f"p{j}"])  # G39 files have no run axis
                s = [score(x, price) for x in p]
                C = [min([v for v, o in zip(a, b) if not o], default=math.inf) for a, b in zip(s[:19], ok[:19])]
                for _ in range(5 if nine else 1):
                    lam = min(C[i] for i in g.permutation(19)[:9]) if nine else sorted(C)[1]
                    m = n = 0.
                    for u in range(19, len(ok)):
                        k = next((i for i, x in enumerate(s[u]) if x < lam), None)
                        n += w[u - 19] * (64 if k is None else 4 * (k + 1))
                        m += w[u - 19] * (0 if k is None else not ok[u][k])
                    R.append((n, m))
        S.append(np.mean(R, 0))
    S = S[:5] + [(S[5] + S[6]) / 2]
    return np.mean(S, 0)


print("MEASURED readings (misses), mean of six sites, 20 splits")
a = run("../G39/trace_ei4_%s.npz", 0., False)
print(f"G39 GP-EI 25 + 19: {a[0]:.2f} ({a[1]:.3f})")
for nc in (3, 6, 12, 25):
    for nine in (False, True):
        print(f"{nc:2d} + {9 if nine else 19:2d}", " ".join(f"{k} {a[0]:.2f} ({a[1]:.3f})" for k in ("net", "gp", "ei") for a in [run(f"trace_{k}_{nc}_%s.npz", CUT[k] * 4, nine)]), flush=True)

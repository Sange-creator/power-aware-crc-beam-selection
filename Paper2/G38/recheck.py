"""Scores again with plain loops, no shared scoring code. MEASURED part: 10 of 100 splits, all sites. SIMULATED part: 1 dB, first tower of each city, 8 splits, 4 new draws of 19 users, allowance 1 only."""
import math
import sys

import numpy as np

sys.path[1:1] = ["../G37"]
import g37  # loader of the test weights only

SITES = ("A", "B", "E", "F", "H", "C1", "C2")


def user(ok, p, price):
    """score per round"""
    q = [min(max(float(x), 1e-6), 1 - 1e-6) for x in p]
    return [math.log(x / (1 - x)) - price * (i + 1) for i, x in enumerate(q)]


def fail(ok, s):
    return min([v for v, o in zip(s, ok) if not o], default=math.inf)


print("MEASURED readings (misses), mean of six sites, 10 splits, runs 0 1 2")
for v in ("full", "nomatch", "noattn", "plain"):
    out = []
    for r in range(3):
        S = []
        for g in SITES:
            z = np.load(f"../G37/trace_net4_{g}.npz" if v == "full" else f"trace_64_{v}_{g}.npz")
            R = []
            for j in range(0, 100, 10):
                w = g37.D.measured(g, g37.src(g), j)[1]
                ok, p = z[f"ok{j}"][r], z[f"p{j}"][r]
                s = [user(a, b, .05 * 4) for a, b in zip(ok, p)]
                lam = sorted(fail(a, b) for a, b in zip(ok[:19], s[:19]))[1]
                m = n = 0.
                for u in range(19, len(ok)):
                    k = next((i for i, x in enumerate(s[u]) if x < lam), None)
                    n += w[u - 19] * (64 if k is None else 4 * (k + 1))
                    m += w[u - 19] * (0 if k is None else not ok[u][k])
                R.append((n, m))
            S.append(np.mean(R, 0))
        S = S[:5] + [(S[5] + S[6]) / 2]
        out.append(np.mean(S, 0))
    print(f"{v:8s}", " ".join(f"{a:.2f} ({b:.3f})" for a, b in out), "mean", round(float(np.mean([a for a, _ in out])), 2))

print("SIMULATED 1 dB, 256 beams, 5 towers: readings if a search that never stops costs 72 + 320, fallback failures left out")
g = np.random.default_rng(5)
P = [[g.permutation(400) for _ in range(4)] for _ in range(8)]
for nm, f in [(f"full {k}", f"../G36/trace_dev_v3_{k}_%d_0_1.0.npz") for k in range(3)] + [(f"{v} 0", f"trace_256_{v}_0_%d_0_1.0.npz") for v in ("clean", "withheld", "strongest")]:
    A = []
    for c in range(5):
        z = np.load(f % c)
        ok, p = z["ok"], z["p"]
        for j in range(8):
            s = [user(a, b, .4) for a, b in zip(ok[j], p[j])]
            C = [fail(a, b) for a, b in zip(ok[j], s)]
            for o in P[j]:
                o = [u for u in o if u < len(C)]
                lam = sorted(C[u] for u in o[:19])[1]
                n = m = 0
                for u in o[19:]:
                    k = next((i for i, x in enumerate(s[u]) if x < lam), None)
                    n += 392 if k is None else 4 * (k + 1)
                    m += 0 if k is None else not ok[j][u][k]
                A.append((n / len(o[19:]), m / len(o[19:])))
    a = np.mean(A, 0)
    print(f"{nm:12s} {a[0]:.1f} ({a[1]:.3f})")

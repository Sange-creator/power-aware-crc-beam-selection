"""The shortcut of lazy() must give the same misses, readings and rounds as full play (site A, 4 per round)."""
import sys
import numpy as np
import g37
a, b = np.load(sys.argv[1]), np.load("trace_net4_A.npz")
z = np.load("trace_net4_sim.npz")
lam = [g37.simlam(z, r, .05, 4) for r in range(3)]
d = 0
for j in range(100):
    for r in range(3):
        for x, y in zip(g37.stop3(a[f"ok{j}"][r], a[f"p{j}"][r], .05, 4, lam[r]), g37.stop3(b[f"ok{j}"][r], b[f"p{j}"][r], .05, 4, lam[r])):
            d += sum(np.abs(u.astype(float) - v).sum() for u, v in zip(x, y))
print("site A, 100 splits, 3 runs, 3 rules: total difference", d)

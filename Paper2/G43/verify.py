"""Sanity: g43's network path on the RANDOM splits must reproduce the stored G37 result. First 4 splits of site F."""
import sys, numpy as np
import g43
from g43 import D, g37, P2
sys.path[1:1] = [str(P2 / "G36")]
import g36
N, pack, _ = g36.world(64); rule = g36.rule(64)
z = np.load(P2 / "G37/trace_net4_F.npz"); g43.M.split6 = g43._random
for s in range(4):
    t, w = D.measured("F", g37.src("F"), s)
    a = [[(v * w).sum() for v in D.stop(*g37.lazy(g36, m, *pack(t), 4, rule, .05, -np.inf), .05, 4)] for m in N]
    b = [[(v * w).sum() for v in D.stop(z[f"ok{s}"][r], z[f"p{s}"][r], .05, 4)] for r in range(3)]
    print(s, np.abs(np.array(a) - b).max().round(6), np.round(np.mean(a, 0), 3))

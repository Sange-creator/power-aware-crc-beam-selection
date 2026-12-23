"""SIMULATED. Mirror reflections that only Sionna finds: did DeepMIMO ever bounce off that spot of wall? New York, tower 0."""
import os
import sys
import numpy as np
from scipy.spatial import cKDTree
sys.argv = ["x", "trace", "A", "0"]
import g7
os.chdir(g7.ROOT / "data/deepmimo")
import deepmimo as dm
import sionna.rt as rt
d = dm.load("city_0_newyork_28")[0]
tx, rx, yaw, u = g7.users(d, 0)
it, los = np.asarray(d["inter"], float)[u], np.asarray(d["los"])[u] == 1
p = np.asarray(d["power"], float)[u]
k = ~los & ~np.isnan(p).all(1)
u, it = u[k], it[k]
q = np.random.default_rng(1).permutation(len(u))[:200]
u, it = u[q], it[q]
has = np.array([[c == c and set(str(int(c))) == {"1"} for c in r] for r in it]).any(1)
ip = np.asarray(d["inter_pos"], float).reshape(-1, 3)
ip = ip[~np.isnan(ip).any(1)]
tree = cKDTree(np.unique(ip[ip[:, 2] > .5].round(1), axis=0)[:, :2])
sc = g7.scene_of(g7.outlines(d), g7.OUT / "scene_diag")
rows = []
for i in range(0, len(u), 25):
    for kk in list(sc.transmitters) + list(sc.receivers):
        sc.remove(kk)
    sc.add(rt.Transmitter("tx", position=[float(v) for v in tx]))
    for j, r in enumerate(rx[u[i:i + 25]]):
        sc.add(rt.Receiver(f"r{j}", position=[float(r[0]), float(r[1]), 2.]))
    P = rt.PathSolver()(sc, max_depth=3, los=False, specular_reflection=True, diffuse_reflection=False, refraction=False, seed=1)
    n = len(sc.receivers)
    v = np.array(P.valid).reshape(n, -1)
    a = np.abs(np.array(P.a[0]) + 1j * np.array(P.a[1])).reshape(n, -1) * v
    V, I = np.array(P.vertices).reshape(-1, n, v.shape[1], 3), np.array(P.interactions).reshape(-1, n, v.shape[1])
    for j in range(n):
        if a.shape[1] and a[j].max() > 0:
            b = a[j].argmax()
            w = [x[:2] for x, c in zip(V[:, j, b], I[:, j, b]) if c and x[2] > .5]
            rows.append((has[i + j], max([tree.query(x)[0] for x in w], default=0), len(w)))
R = np.array(rows, float)
print(f"blocked users {len(u)}: mirror path in DeepMIMO {has.mean():.2f}, in Sionna {len(R) / len(u):.2f}")
for nm, m in (("both", R[:, 0] == 1), ("only Sionna", R[:, 0] == 0)):
    print(f"{nm}: {m.sum()} users; farthest wall bounce from any DeepMIMO bounce point: median {np.median(R[m, 1]):.2f} m, more than 1 m {(R[m, 1] > 1).mean():.2f}")

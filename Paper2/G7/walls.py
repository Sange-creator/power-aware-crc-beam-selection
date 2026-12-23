"""SIMULATED. Do DeepMIMO's bounce points lie on the building outlines stored in its scene file? New York, tower 0."""
import os
import sys
import numpy as np
import shapely
sys.argv = ["x", "trace", "A", "0"]
import g7
os.chdir(g7.ROOT / "data/deepmimo")
import deepmimo as dm
d = dm.load("city_0_newyork_28")[0]
ip, it = np.asarray(d["inter_pos"], float), np.asarray(d["inter"], float)
print("bounce points", ip.shape)
B = g7.outlines(d)
E = shapely.union_all([h.boundary for h, _ in B])
flat = [shapely.convex_hull(shapely.multipoints(np.asarray(b.vertices)[:, :2])) for b in d.scene.objects if b.label == "buildings" and np.ptp(np.asarray(b.vertices)[:, 2]) <= .5]
F = shapely.union_all([h.boundary for h in flat if h.area > 1])
for nm, k in (("scattering", 3), ("reflection", 1)):
    m = it == k
    q = ip[:, :, 0][m]
    q = q[~np.isnan(q).any(1)]
    q = np.unique(q.round(2), axis=0)
    up = q[q[:, 2] > .3]
    x = np.random.default_rng(0).permutation(up)[:20000]
    pt = shapely.points(x[:, :2])
    a, b = shapely.distance(pt, E), shapely.distance(pt, F)
    print(f"{nm}: {len(q)} points, above ground {len(up) / max(len(q), 1):.2f}; within 0.3 m of a stored wall {(a < .3).mean():.3f}, 1 m {(a < 1).mean():.3f}; on the edge of a zero-height object instead {((a >= .3) & (b < .3)).mean():.3f}; height 50/99%: {np.percentile(x[:, 2], [50, 99]).round(1)}")
    ins = np.array([shapely.contains_xy(h.buffer(-.5), x[:, 0], x[:, 1]) for h, _ in B]).any(0)
    print("   strictly inside a stored outline:", ins.mean().round(3))
    np.save(g7.OUT / f"pts_{nm}.npy", x)

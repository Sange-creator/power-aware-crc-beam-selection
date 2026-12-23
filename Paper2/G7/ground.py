"""SIMULATED. Which surfaces and materials does DeepMIMO scatter from? New York, tower 0."""
import os
import sys
from collections import Counter
import numpy as np
import shapely
sys.argv = ["x", "trace", "A", "0"]
import g7
os.chdir(g7.ROOT / "data/deepmimo")
import deepmimo as dm
d = dm.load("city_0_newyork_28")[0]
print(Counter((o.label, o.name, tuple(sorted({f.material_idx for f in o.faces})), "tall" if np.ptp(np.asarray(o.vertices)[:, 2]) > .5 else f"flat z {np.asarray(o.vertices)[:, 2].mean():.2f}") for o in d.scene.objects).most_common(12))
ip, it, p = np.asarray(d["inter_pos"], float), np.asarray(d["inter"], float), np.asarray(d["power"], float)
n = (~np.isnan(it)).sum(1)
s = np.nan_to_num(it, nan=0).astype(int)
last = np.array([len(str(v)) for v in s.ravel()]).reshape(s.shape) - 1
q = np.take_along_axis(ip, last[:, :, None, None].repeat(3, 3), 2)[:, :, 0]
sc = s % 10 == 3
z = q[..., 2]
w = 10 ** (np.nan_to_num(p, nan=-300) / 10)
los = np.asarray(d["los"]) == 1
for nm, k in (("visible", los), ("blocked", ~los & (n > 0))):
    g, b = sc & (z < .3) & k[:, None], sc & (z >= .3) & k[:, None]
    print(nm, "share of scattered power from the ground, median user:", np.round(np.nanmedian((w * g).sum(1)[k] / np.maximum((w * (g | b)).sum(1)[k], 1e-40)), 3), "; users whose strongest path is ground scattering", ((np.where(p == p, p, -1e9).argmax(1) == np.where(g, np.where(p == p, p, -1e9), -1e9).argmax(1)) & g.any(1))[k].mean().round(3))
print("ground scatter z:", np.percentile(z[sc & (z < .3)], [0, 50, 100]).round(3), "paths per user", np.percentile(n[n > 0], [10, 50, 90]))
G = q[sc & (z < .3)]
x = np.unique(G.round(1), axis=0)[:20000]
flat = [(shapely.convex_hull(shapely.multipoints(np.asarray(o.vertices)[:, :2])), o.name) for o in d.scene.objects if np.ptp(np.asarray(o.vertices)[:, 2]) <= .5]
print("ground points inside a flat 'building' object:", np.any([shapely.contains_xy(h, x[:, 0], x[:, 1]) for h, nm in flat if h.area < 5e4 and h.area > 1], 0).mean().round(3))

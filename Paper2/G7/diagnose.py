"""SIMULATED. Which path types carry the power in each simulator, 150 users of tower 0."""
import os
import sys
from collections import Counter
import numpy as np
sys.argv = ["x", "trace", "A", "0"]
import g7
os.chdir(g7.ROOT / "data/deepmimo")
import deepmimo as dm
import sionna.rt as rt
d = dm.load("city_0_newyork_28")[0]
tx, rx, yaw, u = g7.users(d, 0)
p = np.asarray(d["power"], float)[u]
u = np.random.default_rng(0).permutation(u[~np.isnan(p).all(1)])[:150]
p, it, los = np.asarray(d["power"], float)[u], np.asarray(d["inter"], float)[u], np.asarray(d["los"])[u] == 1
blk = ~los
b = np.nanargmax(p, 1)
r = np.arange(len(u))
code = [str(int(x)) if x >= 0 else "?" for x in np.nan_to_num(it[r, b], nan=-1)]
print("interaction codes: 0 LoS, 1 reflection, 2 diffraction, 3 scattering (read as a chain of digits)")
print("DeepMIMO strongest path, blocked:", Counter(c for c, k in zip(code, blk) if k).most_common(10))
db = lambda x: 10 * np.log10(np.maximum(x, 1e-30))
def bytype(kind):
    m = np.array([[str(int(c))[-1] == kind if c == c and c >= 0 else False for c in row] for row in it])
    q = np.where(m & ~np.isnan(p), 10 ** (np.nan_to_num(p, nan=-300) / 10), 0)
    return db(q.max(1)), db(q.sum(1)), (q > 0).sum(1)
DD = {n: bytype(k) for n, k in (("reflection", "1"), ("diffraction", "2"), ("scattering", "3"))}
sc = g7.scene_of(g7.outlines(d), g7.OUT / "scene_diag")
def one(**kw):
    o = []
    for i in range(0, len(u), 25):
        a = np.abs(g7.paths(sc, tx, rx[u[i:i + 25]], los=False, max_num_paths_per_src=4_000_000, **kw)[0]) ** 2
        o += [(x.max(initial=0), x.sum(), (x > 0).sum()) for x in a]
    o = np.array(o)
    return db(o[:, 0]), db(o[:, 1]), o[:, 2]
SS = {"reflection": one(max_depth=3, specular_reflection=True, diffuse_reflection=False),
      "diffraction": one(max_depth=1, specular_reflection=False, diffuse_reflection=False, diffraction=True),
      "scattering": one(max_depth=3, specular_reflection=False, diffuse_reflection=True, samples_per_src=100_000)}
for g, k in (("visible", los), ("blocked", blk)):
    for n in SS:
        f = lambda X, j: (X[n][2][k] > 0).mean() if j < 0 else np.median(X[n][j][k & (X[n][2] > 0)])  # noqa: E731
        print(f"{g:8s} {n:12s} users with it {f(DD, -1):.2f} / {f(SS, -1):.2f}; strongest path dB {f(DD, 0):7.1f} / {f(SS, 0):7.1f}; summed power {f(DD, 1):7.1f} / {f(SS, 1):7.1f}   (DeepMIMO / Sionna)")
dl = np.linalg.norm(rx[u] - tx, axis=1)[los]
print("visible: DeepMIMO direct path minus free space at 28 GHz:", np.round(np.percentile(np.nanmax(p[los], 1) - 20 * np.log10(299792458 / 28e9 / (4 * np.pi * dl)), [10, 50, 90]), 1), "dB")

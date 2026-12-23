"""SIMULATED, descriptive, after the marks were applied. 200 blocked users of tower 0, true footprints: Sionna against itself and variants."""
import os
import sys
import numpy as np
sys.argv = ["x", "trace", "B", "0"]
import g7
import osm
z = np.load(g7.OUT / "B0.npz")
db = lambda x: 10 * np.log10(np.maximum(x, 1e-30))
D, P = z["D"], z["P"]
on = [db(x.max(1)) > np.median(db(x.max(1))[x.max(1) > 0]) - 25 for x in (D, P)]
k = np.random.default_rng(0).permutation(np.flatnonzero(on[0] & on[1] & ~z["los"] & ~z["dlos"]))[:200]
D, rx, tx = D[k].astype(float), z["world"][k], z["tx"]
os.chdir(g7.ROOT / "data/deepmimo")
import deepmimo as dm
d = dm.load("city_0_newyork_28")[0]
yaw = g7.users(d, 0)[2]
sc = g7.scene_of(osm.buildings(), g7.OUT / "scene_rep")
def run(seed=1, rays=100_000, diff=True, top=None):
    o = []
    for i in range(0, len(k), 20):
        q = rx[i:i + 20]
        A = g7.paths(sc, tx, q, max_depth=3, los=True, specular_reflection=True, diffuse_reflection=False, diffraction=diff, samples_per_src=1_000_000, seed=seed)
        B = g7.paths(sc, tx, q, max_depth=3, los=False, specular_reflection=False, diffuse_reflection=True, samples_per_src=rays, max_num_paths_per_src=4_000_000, seed=seed)
        a, az, el = (np.hstack([x, y]) for x, y in zip(A[:3], B[:3]))
        n = min(top or 200, a.shape[1])
        j = np.argpartition(-np.abs(a), n - 1, 1)[:, :n]
        o.append(g7.beams(*(np.take_along_axis(x, j, 1) for x in (a, az, el)), yaw))
    return np.vstack(o)
r = np.arange(len(k))
hit = lambda ref, s: (ref[r, s.argmax(1)] >= ref.max(1) * 10 ** -.1).mean()  # noqa: E731
base = run()
for nm, kw in (("other random numbers", dict(seed=2)), ("no diffraction", dict(diff=False)), ("25 strongest paths only", dict(top=25)), ("both", dict(diff=False, top=25))):
    v = run(**kw)
    print(f"{nm:26s} within 1 dB in DeepMIMO {hit(D, v):.3f}; agrees with the standard Sionna run {hit(base, v):.3f}", flush=True)
print(f"{'standard':26s} within 1 dB in DeepMIMO {hit(D, base):.3f}")

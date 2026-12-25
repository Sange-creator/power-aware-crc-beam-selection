"""MEASURED. PROTOCOL.md (a). python3 jack.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G22"))
import lag as K  # noqa: E402

G, Q, C = K.G, K.Q, K.Q.C
M, NS = 10, 400
_site, _dev, _part = G.site, C.dev, {}


def site(g):
    """'A~3': tower A without the third group of drives."""
    if "~" not in g:
        return _site(g)
    if g not in _part:
        t, k = _site(g.split("~")[0]), int(g.split("~")[1])
        n = t["d"].max() + 1
        out = np.random.default_rng(2700).permutation(n)[k::M]
        i = np.flatnonzero(~np.isin(t["d"], out))
        p = {a: v[i] if isinstance(v, np.ndarray) else v for a, v in t.items()}
        p["d"] = np.unique(p["d"], return_inverse=True)[1]
        _part[g] = p
    return _part[g]


G.site = site
C.dev = lambda *d: _dev(*[x.split("~")[0] for x in d])
for g in list(K.OF):
    for k in range(M):
        Q.OF[f"{g}~{k}"] = K.OF[g]


def job(a):
    return Q.job(a)[[3, 4, 6, 7]]


if __name__ == "__main__":
    T, Z = [t for v in K.SITE.values() for t in v], {}
    with ProcessPoolExecutor(4) as ex:
        for g in T:
            for k in range(M):
                Z[f"{g}~{k}"] = np.array(list(ex.map(job, [(f"{g}~{k}", s) for s in range(NS)], chunksize=20)))
            print(g, "done", flush=True)
    np.savez_compressed(H / "jack.npz", **Z)

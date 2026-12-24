"""MEASURED. Added after rebuild.py missed 5% at two cells: both codes on identical splits, and the spread over splits.
python3 same.py"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import rebuild as R

sys.path.insert(0, str(R.H.parent / "G22"))
import lag as K  # noqa: E402

G = K.G


def job(a):
    g, s = a
    t = G.site(g)
    c, ca, te, w = K.X.R.split6(g, 1301, s)
    X = np.stack([t["r"] * np.cos(np.radians(t["a"])), t["r"] * np.sin(np.radians(t["a"]))], 1)
    o = []
    for f in (lambda i: R.lookup(X[i], X[c], t["P"][c]), lambda i: R.BITREV):
        S = [(lambda m: m[-1] + 2 if len(m) else 1)(np.flatnonzero(R.search(t["P"][i], f(i))[0])) for i in ca]
        k = int(sorted(S)[17])
        r = [R.search(t["P"][i], f(i)) for i in te]
        o.append((sum(v * m[k - 1] for v, (m, _) in zip(w, r)), sum(v * n[k - 1] for v, (_, n) in zip(w, r))))
    return o


if __name__ == "__main__":
    L, z = ["MEASURED. Rebuilt search on the splits of the paper (first 25) against the stored results; spread over splits"], np.load(K.H / "results.npz")
    with ProcessPoolExecutor(4) as ex:
        for g in ("A", "B", "E", "F", "H", "C1", "C2"):
            q = z[f"split_{g}"]
            m = np.array(list(ex.map(job, [(g, s) for s in range(25)])))
            d = np.abs(m - q[:25][:, [6, 4]]).max((0, 1))
            L.append(f"   {g}: largest difference in one split: misses {d[0]:.4f}, readings {d[1]:.4f} | all 100 splits: standard error of the mean, Lookup {q[:, 6, 1].std(ddof=1) / 10:.2f}, fixed order {q[:, 4, 1].std(ddof=1) / 10:.2f}")
            print(L[-1], flush=True)
    (R.H / "same.txt").write_text("\n".join(L) + "\n")

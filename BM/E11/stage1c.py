"""E11 stage 1c (EXPLORATORY): is the position model's error a per-drive offset, and of what kind?
Out-of-drive kNN beam map; the offset is fitted on the first half of each drive and judged on the second half.
MEASURED dev data. Run: python3 BM/E11/stage1c.py"""
import numpy as np
from scipy.spatial import cKDTree

from stage1 import HERE, e1

L = ["E11 stage 1c. EXPLORATORY, MEASURED dev data. Judged on the second half of every drive with >= 8 samples."]


def heading(xy):
    v = np.gradient(xy, axis=0)
    n = np.linalg.norm(v, axis=1, keepdims=True)
    return v / np.maximum(n, 1e-9)


for s in (1, 2, 3, 4, 7):
    xy, P, seq = (np.asarray(v, float) for v in e1.guarded_load(s))
    db = 10 * np.log10(P / P.max(1, keepdims=True))
    y, ids = P.argmax(1), np.unique(seq)
    dirs = {i: np.sign((xy[seq == i][-1] - xy[seq == i][0]) @ np.linalg.svd(xy - xy.mean(0), full_matrices=False)[2][0]) for i in ids}
    R, E, D = {}, [], []

    def add(n, pred, k):
        p = np.clip(np.rint(pred), 0, 63).astype(int)
        R.setdefault(n, []).append(np.c_[p == y[k], abs(p - y[k]) <= 2, db[k, p] >= -1, db[k, p] >= -3])
    for i in ids:
        k = np.flatnonzero(seq == i)
        if len(k) < 8:
            continue
        o = seq != i
        T = cKDTree(xy[o])
        f = lambda q, K=9: np.median(y[o][T.query(q, K)[1]], 1)  # noqa: E731,B023
        same = np.isin(seq, [j for j in ids if j != i and dirs[j] == dirs[i]])
        base, h = f(xy[k]), heading(xy[k])
        a, b = np.arange(len(k)) < len(k) // 2, np.arange(len(k)) >= len(k) // 2
        e = y[k] - base
        E += list(e)
        D += [i] * len(k)
        add("position only", base[b], k[b])
        if same.sum() > 30:
            add("position, same direction only", np.median(y[same][cKDTree(xy[same]).query(xy[k[b]], 9)[1]], 1), k[b])
        add("+ beam offset, first half", (base + np.median(e[a]))[b], k[b])
        add("+ beam offset, 1 sweep mid-drive", (base + e[a][-1])[b], k[b])
        add("last known beam held", np.full(b.sum(), y[k][a][-1]), k[b])
        g = np.arange(-10, 10.1, .5)
        c = [np.abs(y[k][a] - f(xy[k[a]] + m * h[a])).mean() for m in g]
        add("+ shift along the road, first half", f(xy[k[b]] + g[int(np.argmin(c))] * h[b]), k[b])
    E, D = np.array(E), np.array(D)
    u, c = np.unique(D, return_inverse=True)
    n = np.bincount(c)
    mu = np.bincount(c, E) / n
    msb, msw = (n * (mu - E.mean()) ** 2).sum() / (len(u) - 1), ((E - mu[c]) ** 2).sum() / (len(E) - len(u))
    n0 = (len(E) - (n ** 2).sum() / len(E)) / (len(u) - 1)
    L.append(f"scenario {s}: {len(u)} drives; directions {np.unique(list(dirs.values()), return_counts=True)}; residual sd {E.std():.2f} beams, share between drives (ICC) {(msb - msw) / (msb + (n0 - 1) * msw):.2f}")
    for nme, v in R.items():
        v = np.concatenate(v)
        L.append(f"   {nme:36s} top-1 {v[:, 0].mean():.3f}  within 2 beams {v[:, 1].mean():.3f}  within 1 dB {v[:, 2].mean():.3f}  within 3 dB {v[:, 3].mean():.3f}  (n {len(v)})")
(HERE / "stage1c.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))

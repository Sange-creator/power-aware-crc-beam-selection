"""E11 stage 1b (EXPLORATORY): agreement of the best-beam label between DIFFERENT drives at the same position,
next to a k-nearest-neighbour position model. MEASURED dev data. Run: python3 BM/E11/stage1b.py"""
import numpy as np
from scipy.spatial import cKDTree

from stage1 import HERE, e1

EDGE = (0, .05, .1, .2, .3, .5, .75, 1)
L = ["E11 stage 1b. EXPLORATORY, MEASURED dev data. Pairs of samples by distance in metres."]
for s in (1, 2, 3, 4, 7):
    xy, P, seq = (np.asarray(v, float) for v in e1.guarded_load(s))
    y, db = P.argmax(1), 10 * np.log10(P / P.max(1, keepdims=True))
    nn = cKDTree(xy)
    q = nn.query_pairs(EDGE[-1], output_type="ndarray")
    d = np.hypot(*(xy[q[:, 0]] - xy[q[:, 1]]).T)
    cross = seq[q[:, 0]] != seq[q[:, 1]]
    L.append(f"scenario {s}: {len(P)} samples, {len(np.unique(seq))} drives, median range {np.median(np.hypot(*xy.T)):.0f} m")
    for nm, m in (("other drive", cross), ("same drive", ~cross)):
        t = []
        for a, b in zip(EDGE, EDGE[1:]):
            k = q[m & (d >= a) & (d < b)]
            if len(k) >= 30:
                i, j = k.T
                r = np.concatenate([db[j, y[i]], db[i, y[j]]])
                t.append(f"{a}-{b}: {(y[i] == y[j]).mean():.3f}, <=2 beams {(abs(y[i] - y[j]) <= 2).mean():.2f}, 1 dB {(r >= -1).mean():.3f}, 3 dB {(r >= -3).mean():.3f} (n {len(k)})")
        L.append(f"   {nm}: " + " | ".join(t))
    rng = np.random.default_rng(0)
    for split in ("random", "drives"):
        for K in (1, 5, 15):
            acc, w1, n = 0, 0, 0
            u = rng.integers(0, 5, len(P)) if split == "random" else rng.permutation(np.arange(seq.max() + 1) % 5)[seq.astype(int)]
            for f in range(5):
                tr, te = np.flatnonzero(u != f), np.flatnonzero(u == f)
                nb = cKDTree(xy[tr]).query(xy[te], K)[1].reshape(len(te), K)
                vote = np.array([np.bincount(v, minlength=64) for v in y[tr][nb]]) + 1e-3 * np.exp(db[tr][nb].mean(1) / 5)
                h = vote.argmax(1)
                acc, w1, n = acc + (h == y[te]).sum(), w1 + (db[te, h] >= -1).sum(), n + len(te)
            L.append(f"   kNN position, {split} split, k={K}: top-1 {acc / n:.3f}, within 1 dB {w1 / n:.3f}")
(HERE / "stage1b.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))

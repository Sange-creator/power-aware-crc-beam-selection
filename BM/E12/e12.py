"""E12: label ceiling with every s-th beam kept. MEASURED DeepSense. Rules: PROTOCOL.md. Run: python3 BM/E12/e12.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E11"))
import retest as rt  # noqa: E402
import stage1 as s1  # noqa: E402
import stage2 as s2  # noqa: E402

S = (1, 2, 4, 8)


def knn(xy, Y, seq, ok):
    """Majority vote, 4 folds of whole drives; best of 4 neighbour counts. Mean over starting beams."""
    ids = np.unique(seq)
    f = np.random.default_rng(0).permutation(len(ids))[np.searchsorted(ids, seq)] % 4
    best = 0
    for K in (5, 9, 15, 25):
        h = np.zeros(Y.shape, int)
        for q in range(4):
            tr, te = np.flatnonzero(f != q), np.flatnonzero(f == q)
            nb = cKDTree(xy[tr]).query(xy[te], K)[1]
            for o in range(Y.shape[1]):
                v = np.zeros((len(te), 64), int)
                np.add.at(v, (np.repeat(np.arange(len(te)), K), Y[tr, o][nb].ravel()), 1)
                h[te, o] = v.argmax(1)
        best = max(best, (h == Y)[ok].mean())
    return best


def one(s):
    xy, P, seq = s2.load(s)
    db = 10 * np.log10(P)
    nb = rt.neighbours(xy, seq, .25)
    ep, _ = s1.episodes(xy, seq)
    st = s1.runs(ep, 2)
    L, R = [f"scenario {s}"], {}
    for t in S:
        Y = np.stack([o + t * P[:, o::t].argmax(1) for o in range(t)], 1)
        top = np.stack([db[:, o::t].max(1) for o in range(t)], 1)
        gap = np.concatenate([-np.diff(np.sort(db[:, o::t], 1)[:, -2:], axis=1).ravel() * -1 for o in range(t)])
        A, d = s2.pair_table(lambda i, k: (Y[k] == Y[i]).mean(1), nb, seq)
        W, _ = s2.pair_table(lambda i, k: (db[np.ix_(k, Y[i])] >= top[k] - 1).mean(1), nb, seq)
        m, lo, hi = s2.two_sided(A, d)
        w = s2.two_sided(W, d)[0]
        k = knn(xy, Y, seq, np.isfinite(A).any(1))
        R[t] = m ** .5, lo ** .5, hi ** .5, k, m, w
        L.append(f"  {64 // t:2d} beams: R2 {m:.3f}; ceiling {m ** .5:.3f} [{lo ** .5:.3f},{hi ** .5:.3f}]; position model {k:.3f}; 90% set floor {rt.size_floor(m, 2, .1):.2f}"
                 f"; named beam within 1 dB for another drive {w:.3f}; runner-up gap median {np.median(gap):.2f} dB; power given up {(db.max(1)[:, None] - top).mean():.2f} dB"
                 + (f"; stopped cars agree {(Y[st] == Y[st + 1]).mean():.3f} (n {len(st)})" if len(st) >= 200 else ""))
    return L, R


if __name__ == "__main__":
    sc = s2.DEV + s2.FROZEN
    with ProcessPoolExecutor(4) as ex:
        o = list(ex.map(one, sc))
    L = ["E12. MEASURED. Mean over all starting beams."] + [x for l, _ in o for x in l]
    R = [r for _, r in o]
    L += [f"Q1 ceiling rises 64 -> 16 beams: {sum(r[4][0] > r[1][0] for r in R)}/11",
          f"Q2 upper end below 0.95 at 16 beams: {sum(r[4][2] < .95 for r in R)}/11 (need 9)",
          f"Q3 position model below upper end: {sum(all(r[t][3] < r[t][2] for t in S) for r in R)}/11",
          f"Q4 within-1-dB minus agreement >= 0.05 at 16 beams: {sum(r[4][5] - r[4][4] >= .05 for r in R)}/11 (need 9)"]
    (HERE / "e12.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

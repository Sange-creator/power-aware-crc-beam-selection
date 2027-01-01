"""E11 stage 1d (EXPLORATORY): the retest limits next to real position models. MEASURED dev data.
Run: python3 BM/E11/stage1d.py"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.spatial import cKDTree

import retest as rt
from stage1 import HERE, e1

TOL, KS, REP, ALPHA = (1, 3), (5, 9, 15, 25), 40, 0.1


def probs(xy, y, q, K):
    """Position-only beam probabilities: distance-weighted votes of K neighbours, smeared over nearby beams."""
    d, j = cKDTree(xy).query(q, K)
    w = np.exp(-(d / 1.0) ** 2) + 1e-3
    v = np.zeros((len(q), 64))
    np.add.at(v, (np.repeat(np.arange(len(q)), K), y[j].ravel()), w.ravel())
    k = np.exp(-.5 * (np.subtract.outer(np.arange(64), np.arange(64)) / 1.0) ** 2)
    v = v @ k + 1e-4
    return v / v.sum(1, keepdims=True)


def models(xy, y, db, seq, ok, rng):
    """Best of the K choices, chosen with hindsight: whole drives held out; split conformal 90% sets on the named beam."""
    ids, out = np.unique(seq), {K: [] for K in KS}
    for _ in range(REP):
        g = dict(zip(rng.permutation(ids), np.arange(len(ids)) % 4))
        f = np.array([g[s] for s in seq])
        tr, ca, te = f < 2, f == 2, (f == 3) & ok
        for K in KS:
            pc, pt = probs(xy[tr], y[tr], xy[ca], K), probs(xy[tr], y[tr], xy[te], K)
            s = np.sort(pc[np.arange(ca.sum()), y[ca]])
            t = s[max(int(np.floor(ALPHA * (len(s) + 1))) - 1, 0)]
            C, r = pt >= t, np.arange(te.sum())
            h = pt.argmax(1)
            out[K].append([te.sum(), (h == y[te]).sum(), (db[te][r, h] < -1).sum(), (db[te][r, h] < -3).sum(), C[r, y[te]].sum(), C.sum()])
    o = {K: np.array(v).sum(0) for K, v in out.items()}
    o = {K: v[1:] / v[0] for K, v in o.items()}
    return max(v[0] for v in o.values()), min(v[1] for v in o.values()), min(v[2] for v in o.values()), *min(((v[4], v[3]) for v in o.values()))


def analyse(name, xy, P, seq, radii=(.1, .25, .5)):
    y, db = P.argmax(1), 10 * np.log10(P / P.max(1, keepdims=True))
    L = [f"{name}: {len(P)} samples, {len(np.unique(seq))} drives"]
    for r in radii:
        nb, rng = rt.neighbours(xy, seq, r), np.random.default_rng(0)
        R = {m: rt.boot(rt.agree(y, nb, m), seq) for m in (2, 3, 4)}
        cov = np.mean([len(g) >= 1 for g in nb])
        L.append(f"  r={r} m: anchors {cov:.2f}; R2 {R[2][0]:.3f} [{R[2][1]:.3f},{R[2][2]:.3f}] R3 {R[3][0]:.3f} R4 {R[4][0]:.3f}"
                 f" | top-1 limit {min(R[m][0] ** (1 / m) for m in R):.3f} (from R2 {R[2][0] ** .5:.3f} [{R[2][1] ** .5:.3f},{R[2][2] ** .5:.3f}])"
                 f" | 90% set floor {max(rt.size_floor(R[m][0], m, ALPHA) for m in R):.2f} (from R2 {rt.size_floor(R[2][0], 2, ALPHA):.2f})")
        for x in TOL:
            D = [np.nanmean(rt.disjoint(db >= -x, nb, k, rng)) for k in (1, 2, 3)]
            L.append(f"      within {x} dB, least miss of any position-only list of k beams: " + ", ".join(f"k={k} {v / (k + 1):.4f}" for k, v in zip((1, 2, 3), D)))
        if r == .25:
            a = models(xy, y, db, seq, np.array([len(g) >= 1 for g in nb]), np.random.default_rng(1))
            L.append(f"      best kNN on the same anchors: top-1 {a[0]:.3f}, 1 dB miss {a[1]:.3f}, 3 dB miss {a[2]:.3f}; conformal 90% set size {a[3]:.2f} (coverage {a[4]:.3f})")
    return L


def one(s):
    xy, P, seq = (np.asarray(v, float) for v in e1.guarded_load(s))
    return analyse(f"scenario {s}", xy, P, seq)


if __name__ == "__main__":
    rt.self_check()
    with ProcessPoolExecutor(4) as ex:
        L = ["E11 stage 1d. EXPLORATORY, MEASURED dev data."] + [x for v in ex.map(one, (1, 2, 3, 4, 7)) for x in v]
    (HERE / "stage1d.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

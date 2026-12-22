"""E11 retest converse: model-free limits from passes of different drives over the same place. Library used by both stages.

Same place: samples of different drives within r metres. Every anchor sample with enough neighbouring drives has equal
weight, and every drive near an anchor has equal weight.
  R_m   chance that the anchor and m-1 other drives name the same best beam = E[sum_y p_y(x)^m]
  top-1 <= R_m^(1/m)                                        (any model that sees only the position)
  E|C|  >= ((1-a)^m / R_m)^(1/(m-1))                        (any beam set, also of varying size, with coverage 1-a)
  miss of any k-beam list >= P(k+1 drives have pairwise disjoint good sets) / (k+1)      (good: within x dB)"""
import itertools

import numpy as np
from scipy.spatial import cKDTree


def neighbours(xy, seq, r):
    """For every sample: list of arrays, the samples of each OTHER drive within r."""
    out = []
    for i, n in enumerate(cKDTree(xy).query_ball_point(xy, r)):
        n = np.array(n)
        n = n[seq[n] != seq[i]]
        out.append([n[seq[n] == d] for d in np.unique(seq[n])])
    return out


def agree(y, nb, m):
    """Per anchor: chance that m-1 distinct other drives all share the anchor's label (nan if too few drives)."""
    v = np.full(len(y), np.nan)
    for i, g in enumerate(nb):
        if len(g) >= m - 1:
            e = np.zeros(m)  # elementary symmetric polynomials of the per-drive agreement
            e[0] = 1
            for k in g:
                a = (y[k] == y[i]).mean()
                e[1:] += a * e[:-1].copy()
            v[i] = e[m - 1] / np.prod([(len(g) - j) / (j + 1) for j in range(m - 1)])
    return v


def disjoint(good, nb, k, rng, reps=20):
    """Per anchor: chance that the anchor and k other drives have pairwise disjoint good sets."""
    v = np.full(len(good), np.nan)
    for i, g in enumerate(nb):
        if len(g) >= k:
            c = 0
            for _ in range(reps):
                q = good[[i] + [rng.choice(g[j]) for j in rng.permutation(len(g))[:k]]]
                c += q.sum(0).max() <= 1
            v[i] = c / reps
    return v


def boot(v, seq, B=1000, seed=0):
    """Mean over anchors and a drive bootstrap interval."""
    ok = np.isfinite(v)
    u, c = np.unique(seq[ok], return_inverse=True)
    s, n = np.bincount(c, v[ok]), np.bincount(c)
    w = np.random.default_rng(seed).multinomial(len(u), np.full(len(u), 1 / len(u)), B)
    return v[ok].mean(), *np.percentile(w @ s / (w @ n), [2.5, 97.5])


def size_floor(R, m, a):
    return ((1 - a) ** m / R) ** (1 / (m - 1))


def self_check():
    rng = np.random.default_rng(0)
    p = rng.dirichlet(np.full(8, .4), 40)  # 40 places, 8 beams, 30 drives
    place, seq = np.tile(np.arange(40), 30), np.repeat(np.arange(30), 40)
    y = np.array([rng.choice(8, p=p[c]) for c in place])
    nb = neighbours(np.c_[place * 10., place * 0.], seq, .1)
    s = -np.sort(-p, 1)
    for m in (2, 3, 4):
        R = np.nanmean(agree(y, nb, m))
        assert abs(R - (p ** m).sum(1).mean()) < .04
        T = (p ** m).sum(1).mean()
        assert s[:, 0].mean() <= T ** (1 / m) + 1e-12
        for a in (.1, .3):  # the best possible sets (largest probabilities first, one threshold) respect the floor
            q = np.sort(s.ravel())[::-1]
            n = np.searchsorted(np.cumsum(q) / 40, 1 - a) + 1
            assert n / 40 + 1 / 40 >= size_floor(T, m, a)
    # brute force of the disjoint-set bound: best single beam at each place
    G = np.array([[rng.random(8) < p[c] for c in range(40)] for _ in range(400)])
    G[..., 0] |= ~G.any(2)
    miss = 1 - G.mean(0).max(1).mean()
    dis = np.mean([(~(G[a] & G[b]).any(1)).mean() for a, b in itertools.combinations(range(40), 2)])
    assert miss >= dis / 2 - .01


if __name__ == "__main__":
    self_check()
    print("ok")

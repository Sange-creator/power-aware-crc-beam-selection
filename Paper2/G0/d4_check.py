"""G0-a numerical check of the D4 sketch (D4_SKETCH.md, committed before this code).

Part S: SYNTHETIC single-path ULA (1 dB read noise, floor 25 dB below peak).
Part D: SIMULATED DeepMIMO beams from the G0-c pilot (New York, Phoenix).
Run: python3 Paper2/G0/d4_check.py
"""
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import headroom as hr  # noqa: E402

ALPHA, GOOD = 0.10, 10 ** -0.1
SPAN = 60.0
SIGMAS = (1, 2, 5, 10, 20)
COARSE = [(s, r) for s in (1, 2, 3, 4, 6, 8, 12, 16) for r in (0, 1, 2, 3, 4, 6, 8)]
RNG = np.random.default_rng(0)


def beam_angles(K):
    return np.linspace(-SPAN, SPAN, K)


def touch_matrix(K, N):
    u = np.sin(np.deg2rad(beam_angles(K)))
    return np.abs(u[:, None] - u[None, :]) <= 2 / N  # [read j, good g]


def lp_bound(masses, a=ALPHA):
    """masses: (n, K) upper bounds on P(read j touches a good window | X). Valid lower bound on E[T]:
    take items in global descending order until mean covered mass reaches 1-a (fractional last item)."""
    n = masses.shape[0]
    m = np.sort(masses.ravel())[::-1]
    c = np.cumsum(m) / n
    i = np.searchsorted(c, 1 - a)
    if i >= len(m):
        return np.inf
    prev = c[i - 1] if i else 0.0
    return (i + (1 - a - prev) / (c[i] - prev)) / n


def free_bound(G, T):
    """Model-free: one mass vector for all requests (empirical marginal)."""
    touch = (G.astype(float) @ T.T.astype(float)) > 0  # (n, K): read j touches some good beam's window
    m = touch.mean(0)
    return lp_bound(m[None, :])


def search_obs(Pobs, Ptrue, s, r, climb=False):
    """Coarse grid every s-th beam, then +-r around best observed (or hill-climb). Success judged on true power."""
    n, K = Pobs.shape
    C = np.arange(0, K, s)
    read = np.zeros((n, K), bool)
    read[:, C] = True
    rows = np.arange(n)
    b = C[Pobs[:, C].argmax(1)]
    if climb:
        cur = b.copy()
        for _ in range(K):
            moved = np.zeros(n, bool)
            for d in (-1, 1):
                j = np.clip(cur + d, 0, K - 1)
                read[rows, j] = True
                better = Pobs[rows, j] > Pobs[rows, cur]
                cur = np.where(better & ~moved, j, cur)
                moved |= better
            if not moved.any():
                break
    else:
        for o in range(-r, r + 1):
            j = b + o
            ok = (j >= 0) & (j < K)
            read[rows[ok], j[ok]] = True
    best = np.where(read, Pobs, -np.inf).argmax(1)
    succ = Ptrue[rows, best] >= Ptrue.max(1) * GOOD
    return succ, read.sum(1)


def best_search(Pobs, Ptrue, cal, test):
    """Fewest-readings structure (incl. hill-climb) with cal miss <= alpha; test miss and readings."""
    cands = []
    for s in sorted({s for s, _ in COARSE}):
        for r in [None] + sorted({r for _, r in COARSE}):
            sc, rd = search_obs(Pobs[cal], Ptrue[cal], s, r or 0, climb=r is None)
            if (~sc).mean() <= ALPHA:
                cands.append((rd.mean(), s, r))
    rd_, s, r = min(cands, key=lambda c: (c[0], c[1]))
    sc, rd = search_obs(Pobs[test], Ptrue[test], s, r or 0, climb=r is None)
    return float((~sc).mean()), float(rd.mean()), (s, "climb" if r is None else r)


def window_intervals(K, N):
    """For read j: the interval of true directions theta (deg) whose good set j touches (single path), by fine grid."""
    th = np.linspace(-SPAN, SPAN, 24001)
    P = single_path(th, K, N, noise=False)
    G = P >= P.max(1, keepdims=True) * GOOD
    T = touch_matrix(K, N)
    tj = (G.astype(np.float32) @ T.T.astype(np.float32)) > 0  # (grid, K)
    lo = np.array([th[tj[:, j]].min() if tj[:, j].any() else np.nan for j in range(K)])
    hi = np.array([th[tj[:, j]].max() if tj[:, j].any() else np.nan for j in range(K)])
    return lo - 0.005, hi + 0.005


def single_path(theta, K, N, noise=True, rng=RNG):
    u = np.sin(np.deg2rad(beam_angles(K)))
    x = u[None, :] - np.sin(np.deg2rad(theta))[:, None]
    P = np.abs(hr.array_gain(x, N)) ** 2
    P = P + N * 10 ** -2.5
    if noise:
        return P * 10 ** (rng.normal(0, 1.0, P.shape) / 10)
    return P


def part_s(lines):
    lines.append("PART S — SYNTHETIC single path, 1 dB read noise, floor -25 dB, theta* ~ U(-60, 60) deg, alpha 0.10")
    res = {}
    for N in (16, 32, 64):
        K = 4 * N
        n = 6000
        th = RNG.uniform(-SPAN, SPAN, n)
        Ptrue = single_path(th, K, N, noise=False)
        Pobs = Ptrue * 10 ** (RNG.normal(0, 1.0, Ptrue.shape) / 10)
        G = Ptrue >= Ptrue.max(1, keepdims=True) * GOOD
        T = touch_matrix(K, N)
        cal, test = np.arange(0, n // 2), np.arange(n // 2, n)
        bf = free_bound(G, T)
        miss, rd, st = best_search(Pobs, Ptrue, cal, test)
        res[N, "free"] = (bf, rd)
        lines.append(f"  N={N} K={K}: model-free bound {bf:6.2f} | best search {rd:6.2f} (miss {miss:.3f}, {st}) | ratio {rd / bf:.2f}")
        lo, hi = window_intervals(K, N)
        for sg in SIGMAS:
            thh = th + RNG.normal(0, sg, n)
            Z = norm.cdf((SPAN - thh) / sg) - norm.cdf((-SPAN - thh) / sg)
            m = (norm.cdf((np.minimum(hi, SPAN)[None] - thh[:, None]) / sg)
                 - norm.cdf((np.maximum(lo, -SPAN)[None] - thh[:, None]) / sg)) / Z[:, None]
            m = np.nan_to_num(np.clip(m, 0, 1))
            bm = lp_bound(m)
            # calibrated list ranked by predictive mass (large n_cal: intrinsic gap) and n_cal = 19
            order = np.argsort(-m, 1, kind="stable")
            g = np.take_along_axis(G, order, 1)
            S = g.argmax(1) + 1
            q = hr.quantile(S[cal], ALPHA)
            lmiss, lrd = float((S[test] > q).mean()), float(q)
            q19 = [hr.quantile(S[RNG.choice(cal, 19, replace=False)], ALPHA) for _ in range(200)]
            r19 = float(np.mean(q19))
            res[N, sg] = (bm, lrd)
            lines.append(f"    sigma {sg:>2} deg: model bound {bm:6.2f} | calibrated list (n_cal 3000) {lrd:6.1f} miss {lmiss:.3f} "
                         f"| n_cal 19 mean {r19:6.1f} | ratio {lrd / bm:.2f} | list/coarse {lrd / rd:.2f}")
    return res


def part_d(lines):
    lines.append("\nPART D — SIMULATED DeepMIMO (G0-c beams, main noise floor); all users; cal/test halves")
    res = {}
    for K, N in hr.REGIMES.items():
        T = touch_matrix(K, N)
        b = beam_angles(K)
        for city in hr.CITIES:
            for i in range(3):
                P, xy, los = hr.load_site(city, i, K, "main")
                n = len(P)
                perm = RNG.permutation(n)
                cal, test = perm[: n // 2], perm[n // 2:]
                G = P >= P.max(1, keepdims=True) * GOOD
                bf = free_bound(G[test], T)
                miss, rd, st = best_search(P, P, cal, test)
                row = [bf, rd]
                fr = []
                for sg in SIGMAS:
                    thh = b[P.argmax(1)] + RNG.normal(0, sg, n)
                    pred = -np.abs(b[None, :] - thh[:, None])
                    S = hr.first_good_rank(P, pred)
                    q = hr.quantile(S[cal], ALPHA)
                    fr.append(q / rd)
                res[K, city, i] = (bf, rd, fr)
                lines.append(f"  R{K} {city[7:]} bs{i}: free bound {bf:6.2f} | best search {rd:6.1f} (miss {miss:.3f}, {st}) "
                             f"| P4 {'OK' if rd >= bf else 'VIOLATED'} | list/coarse by sigma {dict(zip(SIGMAS, np.round(fr, 2)))}")
    return res


def main():
    t0 = time.time()
    lines = ["D4 numerical check (see D4_SKETCH.md). Bounds are valid lower bounds on mean readings under A1."]
    s = part_s(lines)
    d = part_d(lines)
    lines.append("\nVERDICTS (rules fixed in D4_SKETCH.md)")
    ratio = max(s[N, "free"][1] / s[N, "free"][0] for N in (16, 32, 64))
    ratio_m = max(s[N, sg][1] / s[N, sg][0] for N in (16, 32, 64) for sg in SIGMAS)
    lines.append(f"Kill rule (synthetic best search / bound <= 3): model-free max ratio {ratio:.2f}; model max ratio {ratio_m:.2f} -> "
                 + ("PASS" if max(ratio, ratio_m) <= 3 else "FAIL"))
    viol = [k for k, v in d.items() if v[1] < v[0]] + [N for N in (16, 32, 64) if s[N, "free"][1] < s[N, "free"][0]]
    lines.append(f"P4 (no search beats the bound): {'PASS' if not viol else 'FAIL ' + str(viol)}")
    cs = [s[N, 'free'][1] for N in (16, 32, 64)]
    lines.append(f"P1 synthetic coarse readings N=16/32/64: {np.round(cs, 1)} (growth {cs[1] / cs[0]:.2f}x, {cs[2] / cs[1]:.2f}x)")
    for sg in SIGMAS:
        fs = [s[N, sg][1] / s[N, 'free'][1] for N in (16, 32, 64)]
        fd = [np.mean([d[K, c, i][2][SIGMAS.index(sg)] for c in hr.CITIES for i in range(3)]) for K in hr.REGIMES]
        lines.append(f"P2 sigma {sg:>2} deg: list/coarse synthetic N=16/32/64 {np.round(fs, 2)} | DeepMIMO K=64/128/256 {np.round(fd, 2)}")
    lines.append(f"\nRuntime {time.time() - t0:.0f} s")
    text = "\n".join(lines) + "\n"
    (HERE / "d4_check.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()

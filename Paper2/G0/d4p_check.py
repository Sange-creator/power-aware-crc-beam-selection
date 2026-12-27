"""G0-a D4' check (pre-registered in D4_SKETCH.md section 6, commit 80d94f1, before this code).

SYNTHETIC single path (1 dB read noise, floor -25 dB) and SIMULATED DeepMIMO beams (G0-c).
Run: python3 Paper2/G0/d4p_check.py
"""
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d4_check as d4  # noqa: E402
import headroom as hr  # noqa: E402

ALPHA, GOOD, SPAN = 0.10, 10 ** -0.1, 60.0
SIGMAS = (1, 2, 5, 10, 20)
STRIDES = (2, 4, 6, 8, 12)
N_SUB = 600
RNG = np.random.default_rng(1)


# ------------------------------------------------------------------ bound B'
def intervals(K, N):
    """Lengths (deg) of I_j (touch) and I^G_j (direct hit) for each read j, single-path model, 0.005 deg grid."""
    th = np.linspace(-SPAN, SPAN, 24001)
    P = d4.single_path(th, K, N, noise=False)
    G = P >= P.max(1, keepdims=True) * GOOD
    T = d4.touch_matrix(K, N)
    touch = (G.astype(np.float32) @ T.T.astype(np.float32)) > 0
    step = th[1] - th[0]
    return touch.sum(0) * step, G.sum(0) * step


def hpd_gauss(L, thh, sg):
    """Max truncated-Gaussian mass of an interval of length L inside [-60, 60] (centred interval, clipped)."""
    L = np.minimum(L, 2 * SPAN)
    a = np.clip(thh[:, None] - L[None, :] / 2, -SPAN, SPAN - L[None, :])
    Z = norm.cdf((SPAN - thh) / sg) - norm.cdf((-SPAN - thh) / sg)
    return (norm.cdf((a + L[None, :] - thh[:, None]) / sg) - norm.cdf((a - thh[:, None]) / sg)) / Z[:, None]


def hpd_hist(L, theta_samples, bw=0.5):
    """HPD mass for an empirical density (histogram, bin bw deg): top bins until measure L."""
    h, _ = np.histogram(theta_samples, bins=np.arange(-SPAN, SPAN + bw, bw))
    p = np.sort(h / h.sum())[::-1]
    c = np.r_[0, np.cumsum(p)]
    nb = np.minimum(L / bw, len(p))
    i = np.floor(nb).astype(int)
    return np.minimum(1, c[i] + (nb - i) * np.r_[p, 0][i])


def success_curve(F, H):
    """S(t), t = 0..K: min(1, F(t), H(t) + F(t-1)); F, H given for t = 0..K (column 0 = 0)."""
    S = np.minimum(1, np.minimum(F, H + np.c_[np.zeros(len(F)), F[:, :-1]]))
    S[:, 0] = 0
    return np.maximum.accumulate(S, 1)


def lp_budget(S, a=ALPHA):
    """min E[t] s.t. E[S(t)] >= 1-a with randomized budgets: global steepest-slope allocation on concave hulls."""
    n, T1 = S.shape
    segs = []
    for row in S:
        hull = [0]
        for t in range(1, T1):
            while len(hull) >= 2:
                t1, t2 = hull[-2], hull[-1]
                if (row[t2] - row[t1]) * (t - t1) <= (row[t] - row[t1]) * (t2 - t1):
                    hull.pop()
                else:
                    break
            hull.append(t)
        for t1, t2 in zip(hull[:-1], hull[1:]):
            dS = row[t2] - row[t1]
            if dS > 0:
                segs.append((dS / (t2 - t1), t2 - t1, dS))
    segs.sort(key=lambda x: -x[0])
    need, cost = (1 - a) * n, 0.0
    for slope, dt, dS in segs:
        if dS >= need:
            return (cost + dt * need / dS) / n
        need -= dS
        cost += dt
    return np.inf


def bound_model(K, N, thh, sg, lenI, lenG):
    Lt = np.r_[0, np.cumsum(np.sort(lenI)[::-1])]
    LG = np.r_[0, np.cumsum(np.sort(lenG)[::-1])]
    F = hpd_gauss(Lt, thh, sg)
    H = hpd_gauss(LG, thh, sg)
    return lp_budget(success_curve(F, H))


def bound_free(lenI, lenG, hpd):
    Lt = np.r_[0, np.cumsum(np.sort(lenI)[::-1])]
    LG = np.r_[0, np.cumsum(np.sort(lenG)[::-1])]
    return lp_budget(success_curve(hpd(Lt)[None], hpd(LG)[None]))


# ------------------------------------------------------------------ guided adaptive search
def climb_ends(Pobs):
    """Steepest-ascent end beam from every start beam: (n, K)."""
    n, K = Pobs.shape
    cur = np.tile(np.arange(K), (n, 1))
    rows = np.arange(n)[:, None]
    for _ in range(K):
        cand = np.stack([cur, np.clip(cur - 1, 0, K - 1), np.clip(cur + 1, 0, K - 1)], -1)  # ties keep cur
        val = Pobs[rows[..., None], cand]
        nxt = np.take_along_axis(cand, val.argmax(-1)[..., None], -1)[..., 0]
        if (nxt == cur).all():
            break
        cur = nxt
    return cur


def guided_table(Pobs, Ptrue, c0, s):
    """For k = 1..M probes: success and readings of probe-then-climb. Returns succ, reads (n, M)."""
    n, K = Pobs.shape
    offs = [0]
    m = 1
    while len(offs) < 2 * (K // s) + 2:
        offs += [m * s, -m * s]
        m += 1
    offs = np.array(offs)
    probes = c0[:, None] + offs[None, :]
    valid = (probes >= 0) & (probes < K)
    M = int(valid.sum(1).min())
    # compact valid probes per row, keep first M
    order = np.argsort(~valid, axis=1, kind="stable")
    probes = np.take_along_axis(probes, order, 1)[:, :M]
    rows = np.arange(n)
    ends = climb_ends(Pobs)
    good = Ptrue >= Ptrue.max(1, keepdims=True) * GOOD
    pv = Pobs[rows[:, None], probes]
    best_pos = np.zeros(n, int)
    succ = np.zeros((n, M), bool)
    reads = np.zeros((n, M), int)
    for k in range(M):
        if k:
            best_pos = np.where(pv[:, k] > pv[rows, best_pos], k, best_pos)
        b = probes[rows, best_pos]
        e = ends[rows, b]
        lo = np.maximum(np.minimum(b, e) - 1, 0)
        hi = np.minimum(np.maximum(b, e) + 1, K - 1)
        inside = ((probes[:, :k + 1] >= lo[:, None]) & (probes[:, :k + 1] <= hi[:, None])).sum(1)
        reads[:, k] = (k + 1) + (hi - lo + 1) - inside
        succ[:, k] = good[rows, e]
    return succ, reads


def guided(Pobs, Ptrue, c0, cal, test, n_cal_draws=200):
    best = None
    for s in STRIDES:
        succ, reads = guided_table(Pobs, Ptrue, c0, s)
        ks = hr.kstar(succ)
        q = hr.quantile(ks[cal], ALPHA)
        crd = reads[cal, int(q) - 1].mean() if np.isfinite(q) else Pobs.shape[1]
        if best is None or crd < best[0]:
            best = (crd, s, succ, reads, ks)
    _, s, succ, reads, ks = best
    K = Pobs.shape[1]
    q = hr.quantile(ks[cal], ALPHA)
    if np.isfinite(q):
        miss, rd = float((~succ[test, int(q) - 1]).mean()), float(reads[test, int(q) - 1].mean())
    else:
        miss, rd = 0.0, float(K)
    r19 = []
    for _ in range(n_cal_draws):
        q19 = hr.quantile(ks[RNG.choice(cal, 19, replace=False)], ALPHA)
        r19.append(reads[test, int(q19) - 1].mean() if np.isfinite(q19) else K)
    return miss, rd, float(np.mean(r19)), s


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    L = ["D4' check (pre-registered, D4_SKETCH.md section 6). SYNTHETIC part then SIMULATED DeepMIMO part. alpha 0.10."]
    cells, valid_fail = [], []
    p2 = {}
    for N in (16, 32, 64):
        K = 4 * N
        n = 6000
        th = RNG.uniform(-SPAN, SPAN, n)
        Ptrue = d4.single_path(th, K, N, noise=False)
        Pobs = Ptrue * 10 ** (RNG.normal(0, 1.0, Ptrue.shape) / 10)
        G = Ptrue >= Ptrue.max(1, keepdims=True) * GOOD
        cal, test = np.arange(n // 2), np.arange(n // 2, n)
        lenI, lenG = intervals(K, N)
        bf = bound_free(lenI, lenG, lambda x: np.minimum(1, x / (2 * SPAN)))
        _, crd, cst = d4.best_search(Pobs, Ptrue, cal, test)
        gm, grd, g19, gs = guided(Pobs, Ptrue, np.full(n, K // 2), cal, test)
        best_free = min(crd, grd)
        cells.append((f"N{N} free", grd / bf))
        if min(crd, grd) < bf:
            valid_fail.append(f"N{N} free")
        L.append(f"\nN={N} K={K}: model-free B' {bf:6.2f} | coarse/climb {crd:6.1f} {cst} | guided {grd:6.1f} (miss {gm:.3f}, s={gs}, "
                 f"n_cal19 {g19:6.1f}) | guided/B' {grd / bf:.2f}")
        b = d4.beam_angles(K)
        sub = test[:N_SUB]
        for sg in SIGMAS:
            thh = th + RNG.normal(0, sg, n)
            bm = bound_model(K, N, thh[sub], sg, lenI, lenG)
            c0 = np.abs(b[None, :] - thh[:, None]).argmin(1)
            gm, grd, g19, gs = guided(Pobs, Ptrue, c0, cal, test)
            # list ranked by predictive (beam distance to theta-hat), as in d4_check
            S = hr.first_good_rank(Ptrue, -np.abs(b[None, :] - thh[:, None]))
            lrd = hr.quantile(S[cal], ALPHA)
            cells.append((f"N{N} s{sg}", grd / bm))
            if min(grd, lrd) < bm:
                valid_fail.append(f"N{N} s{sg}")
            p2[N, sg] = (grd / best_free, lrd / best_free)
            L.append(f"  sigma {sg:>2}: B' {bm:6.2f} | guided {grd:6.1f} (miss {gm:.3f}, s={gs}, n_cal19 {g19:6.1f}) | list {lrd:6.1f} "
                     f"| guided/B' {grd / bm:.2f} | guided/coarse {grd / best_free:.2f} list/coarse {lrd / best_free:.2f}")
    L.append("\nDeepMIMO (SIMULATED) model-free validity: B' with empirical best-beam-angle density vs best model-free search")
    for K, N in hr.REGIMES.items():
        lenI, lenG = intervals(K, N)
        b = d4.beam_angles(K)
        for city in hr.CITIES:
            for i in range(3):
                P, _, _ = hr.load_site(city, i, K, "main")
                n = len(P)
                perm = RNG.permutation(n)
                cal, test = perm[: n // 2], perm[n // 2:]
                thb = b[P[test].argmax(1)]
                bf = bound_free(lenI, lenG, lambda x: hpd_hist(x, thb))
                _, crd, cst = d4.best_search(P, P, cal, test)
                gm, grd, _, gs = guided(P, P, np.full(n, K // 2), cal, test, n_cal_draws=0)
                ok = min(crd, grd) >= bf
                if not ok:
                    valid_fail.append(f"DM R{K} {city} bs{i}")
                L.append(f"  R{K} {city[7:]} bs{i}: B' {bf:5.2f} | coarse/climb {crd:5.1f} | guided {grd:5.1f} | {'OK' if ok else 'VIOLATED'}")
    worst = max(cells, key=lambda c: c[1])
    L.append("\nVERDICTS")
    L.append(f"Kill rule (guided <= 3 x B' in every synthetic cell): worst {worst[0]} ratio {worst[1]:.2f} -> "
             + ("PASS" if worst[1] <= 3 else "FAIL"))
    L.append("  all ratios: " + ", ".join(f"{c}:{r:.2f}" for c, r in cells))
    L.append(f"P4' validity: {'PASS' if not valid_fail else 'FAIL ' + str(valid_fail)}")
    rise_g = p2[64, 5][0] - p2[16, 5][0]
    rise_l = p2[64, 5][1] - p2[16, 5][1]
    L.append(f"P2' (sigma 5, guided/coarse rise N16->64 < 0.15): guided {p2[16, 5][0]:.2f}->{p2[64, 5][0]:.2f} (rise {rise_g:+.2f}); "
             f"list {p2[16, 5][1]:.2f}->{p2[64, 5][1]:.2f} (rise {rise_l:+.2f}) -> {'HOLDS' if rise_g < 0.15 else 'DOES NOT HOLD'}")
    L.append(f"\nRuntime {time.time() - t0:.0f} s")
    text = "\n".join(L) + "\n"
    (HERE / "d4p_check.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()

"""G2-c: the product certificate (PC) at a new tower from K source towers (one per city) and n local sweeps.

SIMULATED DATA (DeepMIMO v4, Remcom, 28 GHz; 17 train cities x 3 towers = 51 towers). Nothing MEASURED here.
Binding protocol: Paper2/G2/PROTOCOL_G2c.md (committed 7162b6f, before this code). PC rule, staircase bound and
default (r, k) table: Paper2/G2/theory_pc.md sections 1-2.

Primary targets: the 27 fresh towers (Los Angeles, Miami, San Diego, Dallas, Austin, Fort Worth, Charlotte,
Indianapolis, Denver). Descriptive targets: the 24 G2-a towers. Sources: one random tower in each of K distinct
cities other than the target's city (drawn from all 16 other train cities). No test city, DeepSense or College Ave
file is opened.

Run:  python3 Paper2/G2/g2c.py 2>&1 | tee Paper2/G2/g2c_run.log      (system python3, numpy + pandas)
Outputs (Paper2/G2/): g2c_results.csv.gz, g2c_summary.txt.
"""
import math
import resource
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import g2a  # noqa: E402  (helpers: first_good_rank, lookup, binom_cdf, M1, M2 reference, SC-PAC pieces)

G2A_CITIES = g2a.CITY_DIRS  # 8 cities seen in G2-a (descriptive targets)
FRESH_CITIES = ("city_1_losangeles_28", "city_6_miami_28", "city_7_sandiego_28", "city_8_dallas_28",
                "city_10_austin_28", "city_12_fortworth_28", "city_14_charlotte_28", "city_15_indianapolis_28",
                "city_18_denver_28")  # 9 cities downloaded for G2 (primary targets)
CITY_DIRS = G2A_CITIES + FRESH_CITIES
GOOD, NOISE_DB, TILE = g2a.GOOD, g2a.NOISE_DB, g2a.TILE
N_FIT = 6
NS = (0, 5, 9, 19)
N_CAL = max(NS)
KS = (1, 2, 4, 8, 16)
ALPHA, DELTA = 0.1, 0.1
EPSS = (0.1, 0.05)
R = 50
BOOT = 1000
BEAMS = (64, 256)
METRICS = ("area", "user")
SEED = 20261222
NAMES = {"PC": "product certificate", "M1": "local split conformal", "M2": "local-PAC (Vovk)",
         "M3": "borrowed pooled", "DU": "multi-env (Duchi) per-site", "M6": "SC-PAC (K=16)", "M8": "oracle (ref)"}
METHODS = ("PC", "M1", "M2", "M3", "DU", "M6", "M8")

# Default (r, k) table, PROTOCOL_G2c.md section 4 = theory_pc.md section 2. None = "64" (output all beams).
# A pair is (r, k); k = None means "-" (no local term). Value: (pairs, failure bound as printed in the table).
D = None
TABLE = {
    0.1: {1: {0: D, 5: D, 9: ([(1, 1)], .067), 19: ([(0, 2)], .083)},
          2: {0: D, 5: D, 9: ([(1, 1)], .089), 19: ([(0, 2)], .083)},
          4: {0: D, 5: ([(4, 1)], .066), 9: ([(2, 1)], .081), 19: ([(0, 2)], .083)},
          8: {0: D, 5: ([(7, 1)], .073), 9: ([(3, 1)], .089), 19: ([(0, 2), (8, 3)], .100)},
          16: {0: ([(16, None)], .059), 5: ([(12, 1)], .096), 9: ([(5, 1)], .095), 19: ([(8, 1), (10, 3)], .099)}},
    0.05: {1: {0: D, 5: D, 9: D, 19: ([(1, 2)], .099)},
           2: {0: D, 5: D, 9: ([(2, 1)], .077), 19: ([(0, 1), (2, 2)], .097)},
           4: {0: D, 5: ([(4, 1)], .089), 9: ([(3, 1)], .093), 19: ([(1, 1), (3, 2)], .098)},
           8: {0: D, 5: ([(7, 1)], .099), 9: ([(6, 1)], .077), 19: ([(3, 1), (5, 2)], .098)},
           16: {0: ([(16, None)], .059), 5: ([(14, 1)], .078), 9: ([(10, 1)], .095), 19: ([(7, 1), (9, 2)], .099)}},
}


def ceil_(x):
    return int(math.ceil(x - 1e-9))


# ------------------------------------------------------------------ PC theory pieces
def b_k(k, n, beta):
    """b_k = P(Bin(n, beta) <= k-1); k = None ('-', no local term) -> 1."""
    if k is None or k >= n + 1:
        return 1.0
    return sum(math.comb(n, i) * beta ** i * (1 - beta) ** (n - i) for i in range(0, k))


def staircase_bound(pairs, K, n, beta):
    """theory_pc.md section 2: (1/(K+1)) sum_{R=0..K} b_{kbar(R)}, kbar(R) = max k over pairs with r <= R
    ('-' counts as n+1); a term is 0 if no pair has r <= R."""
    tot = 0.0
    for Rr in range(K + 1):
        ks = [(n + 1 if k is None else k) for (r, k) in pairs if r <= Rr]
        if ks:
            tot += b_k(max(ks), n, beta)
    return tot / (K + 1)


def pc_lambda(pairs, q_sorted, x, M):
    """lambda = min over pairs of max(q_(r), X_(n-k+1)), q_(0) := 1, X_(0) := 1; pairs None -> M."""
    if pairs is None:
        return M
    n = len(x)
    xs = np.sort(x)
    best = M
    for r, k in pairs:
        qa = 1 if r == 0 else int(q_sorted[r - 1])
        if k is None or n - k + 1 <= 0:
            xa = 1
        else:
            xa = int(xs[n - k])  # (n-k+1)-th smallest = k-th largest
        best = min(best, max(qa, xa))
    return best


def m2_fast(x, M, beta, cdf):
    """local-PAC (Vovk): smallest lambda with P(Bin(n,beta) <= #{X_i > lambda}) <= delta, else M.
    cdf[k] = P(Bin(n, beta) <= k). k* = largest k with cdf[k] <= delta; need #{X > lambda} <= k*."""
    n = len(x)
    ok = np.flatnonzero(cdf <= DELTA + 1e-15)
    if n == 0 or len(ok) == 0:
        return M
    ks = int(ok[-1])
    if ks >= n:
        return 1
    return max(1, int(np.sort(x)[n - ks - 1]))


def m1_local(x, M):
    return g2a.m1_local_conformal(np.asarray(x), M)


# ------------------------------------------------------------------ per-tower pipeline
def weighted_miss(s, idx, tile, M, metric):
    """miss curve m(l) = weighted fraction of users in idx with score > l, l = 1..M; area or user weights."""
    si = s[idx]
    if metric == "area":
        ti = tile[idx]
        c = np.bincount(ti)
        T = int((c > 0).sum())
        w = 1.0 / (T * c[ti])
    else:
        w = np.full(len(idx), 1.0 / len(idx))
    h = np.bincount(si, weights=w, minlength=M + 1)[1:]
    m = 1.0 - np.cumsum(h)
    m[-1] = 0.0
    return np.clip(m, 0.0, 1.0)


def qmin(miss, thr):
    return int(np.flatnonzero(miss <= thr + 1e-12)[0] + 1)


def process_tower(cd, bs, ti, store):
    z = np.load(ROOT / "Sim/out/deepmimo" / cd / f"g1_bs{bs}_beams.npz")
    P256 = z["power"].astype(np.float64)
    xy_all = z["xy"].astype(np.float64)
    zero = P256.max(1) == 0
    keep = ~zero
    xy = xy_all[keep]
    t = np.floor(xy / TILE).astype(np.int64)
    _, tile = np.unique(t, axis=0, return_inverse=True)
    tile = tile.ravel()
    N = int(keep.sum())
    G, Pn = {}, {}
    P64 = P256.reshape(len(P256), 64, 4).max(2)
    for nb, P in ((64, P64), (256, P256)):
        P = P + np.median(P.max(1)) * 10 ** (NOISE_DB / 10)  # as g2a / Paper2/G0/headroom.py (all users)
        P = P[keep]
        pmax = P.max(1, keepdims=True)
        G[nb] = P >= pmax * GOOD
        Pn[nb] = P / pmax
    del P256, P64
    info = dict(city=cd.split("_")[2], bs=bs, users_file=len(xy_all), dropped_no_path=int(zero.sum()), users=N,
                tiles=int(tile.max() + 1))
    for r in range(R):
        rng = np.random.default_rng([SEED, 1, ti, r])
        # fit: 6 distinct uniform tiles, one uniform user each (as g2a.draw_sweeps)
        perm = rng.permutation(N)
        _, first = np.unique(tile[perm], return_index=True)
        units = perm[first]
        units = units[rng.permutation(len(units))]
        fit = units[:N_FIT]
        Fmask = np.ones(N, bool)
        Fmask[fit] = False
        Fidx = np.flatnonzero(Fmask)
        # area design: i.i.d. uniform frame tile (with replacement), then uniform frame user in it
        order = Fidx[np.argsort(tile[Fidx], kind="stable")]
        tl, start, cnt = np.unique(tile[order], return_index=True, return_counts=True)
        kt = rng.integers(len(tl), size=N_CAL)
        cal_area = order[start[kt] + (rng.random(N_CAL) * cnt[kt]).astype(np.int64)]
        assert (tile[cal_area] == tl[kt]).all()
        # user design (secondary metric): SRSWOR of frame users (theory_pc.md section 1 recommendation)
        cal_user = rng.choice(Fidx, N_CAL, replace=False)
        cals = {"area": cal_area, "user": cal_user}
        for nb in BEAMS:
            s = g2a.first_good_rank(G[nb], g2a.lookup(xy[fit], Pn[nb][fit], xy))
            for met in METRICS:
                S = store[(nb, met)]
                mf = weighted_miss(s, Fidx, tile, nb, met)
                S["F"][ti, r] = 1.0 - mf
                for e_i, eps in enumerate(EPSS):
                    S["q"][ti, r, e_i] = qmin(mf, ALPHA + eps)
                cal = cals[met]
                S["X"][ti, r] = s[cal]
                for ni, n in enumerate(NS):
                    msk = Fmask.copy()
                    msk[cal[:n]] = False
                    mc = weighted_miss(s, np.flatnonzero(msk), tile, nb, met)
                    S["mc"][ti, r, ni] = mc
                    S["orc"][ti, r, ni] = qmin(mc, ALPHA)
    return info


# ------------------------------------------------------------------ SC-PAC (M6), g2a code on the area metric
def m6_scpac(Fsrc_all, mc_src, X_src, x_t, n, M, eps, rng):
    K = len(Fsrc_all)
    K1 = K // 3
    p = rng.permutation(K)
    I1, I2 = p[:K1], p[K1:]
    F0, c = g2a.est_prior(Fsrc_all[I1], M)
    lam_t = g2a.lam_grid(g2a.ecdf_scores(x_t, M)[None], n, F0, c, M)[0]
    Floc = np.array([g2a.ecdf_scores(X_src[j], M) for j in I2])
    lam_src = g2a.lam_grid(Floc, n, F0, c, M)
    _, crit = g2a.certify(lam_src, mc_src[I2], ALPHA + eps)
    return g2a.scpac_from_crit(crit, lam_t, DELTA, M)


# ------------------------------------------------------------------ evaluation
def run_eval(store, towers, targets, cdfs):
    cols = {k: [] for k in ("beams", "metric", "eps", "t", "rep", "n", "K", "method", "lam", "miss", "oracle")}

    def add(nb, met, eps, t, r, n, K, m, lam, mc, orc):
        cols["beams"].append(nb); cols["metric"].append(met); cols["eps"].append(eps); cols["t"].append(t)
        cols["rep"].append(r); cols["n"].append(n); cols["K"].append(K); cols["method"].append(m)
        cols["lam"].append(lam); cols["miss"].append(mc[lam - 1]); cols["oracle"].append(orc)

    city_of = np.array([T["ci"] for T in towers])
    by_city = {c: np.flatnonzero(city_of == c) for c in range(len(CITY_DIRS))}
    for t in targets:
        others = [c for c in range(len(CITY_DIRS)) if c != city_of[t]]
        for r in range(R):
            srcs = {}
            for K in KS:
                rs = np.random.default_rng([SEED, 5, t, r, K])
                cs = rs.choice(others, K, replace=False)
                srcs[K] = np.array([by_city[c][rs.integers(len(by_city[c]))] for c in cs])
            for nb in BEAMS:
                for met in METRICS:
                    S = store[(nb, met)]
                    x19 = S["X"][t, r]
                    for e_i, eps in enumerate(EPSS):
                        beta = ALPHA + eps
                        for ni, n in enumerate(NS):
                            x = x19[:n]
                            mc = S["mc"][t, r, ni]
                            orc = int(S["orc"][t, r, ni])
                            add(nb, met, eps, t, r, n, -1, "M1", m1_local(x, nb), mc, orc)
                            add(nb, met, eps, t, r, n, -1, "M2", m2_fast(x, nb, beta, cdfs[(n, eps)]), mc, orc)
                            add(nb, met, eps, t, r, n, -1, "M8", orc, mc, orc)
                        for K in KS:
                            src = srcs[K]
                            qs = np.sort(S["q"][src, r, e_i])
                            F3 = S["F"][src, r].mean(0)
                            lam3 = int(min(np.searchsorted(F3, 1 - ALPHA - 1e-12, side="left") + 1, nb))
                            rdu = ceil_((1 - DELTA) * (K + 1))
                            lamdu = nb if rdu > K else int(qs[rdu - 1])
                            for ni, n in enumerate(NS):
                                x = x19[:n]
                                mc = S["mc"][t, r, ni]
                                orc = int(S["orc"][t, r, ni])
                                cell = TABLE[eps][K][n]
                                lampc = pc_lambda(None if cell is None else cell[0], qs, x, nb)
                                add(nb, met, eps, t, r, n, K, "PC", lampc, mc, orc)
                                add(nb, met, eps, t, r, n, K, "M3", lam3, mc, orc)
                                add(nb, met, eps, t, r, n, K, "DU", lamdu, mc, orc)
                                if K == 16:
                                    rng6 = np.random.default_rng([SEED, 6, t, r, n, nb, METRICS.index(met), e_i])
                                    lam6 = m6_scpac(S["F"][src, r], S["mc"][src, r, ni], S["X"][src, r, :n], x, n,
                                                    nb, eps, rng6)
                                    add(nb, met, eps, t, r, n, K, "M6", lam6, mc, orc)
    a = pd.DataFrame(cols)
    for c in ("beams", "t", "rep", "n", "K", "lam", "oracle"):
        a[c] = a[c].astype(np.int32)
    return a


def boot_cells(df, keys, n_city, seed=7):
    """per cell: V, SE(V), mean miss, SE(miss) by city-cluster bootstrap (BOOT resamples of the cities present)."""
    out = {}
    rng = np.random.default_rng(seed)
    for key, x in df.groupby(keys, sort=False):
        ci = x["ci"].to_numpy()
        cities = np.unique(ci)
        cm = {c: i for i, c in enumerate(cities)}
        cidx = np.array([cm[c] for c in ci])
        nc = len(cities)
        cnt = np.bincount(cidx, minlength=nc).astype(float)
        sv = np.bincount(cidx, weights=x["viol"].to_numpy(float), minlength=nc)
        sm = np.bincount(cidx, weights=x["miss"].to_numpy(float), minlength=nc)
        W = np.stack([np.bincount(rng.integers(nc, size=nc), minlength=nc) for _ in range(BOOT)]).astype(float)
        den = W @ cnt
        out[key] = dict(V=sv.sum() / cnt.sum(), seV=((W @ sv) / den).std(ddof=1), miss=sm.sum() / cnt.sum(),
                        seM=((W @ sm) / den).std(ddof=1), lam=x["lam"].mean(), triv=x["trivial"].mean(),
                        ratio=(x["lam"] / x["oracle"]).mean(), rows=len(x))
    return out


# ------------------------------------------------------------------ self-checks
def table_checks():
    lines = []
    for eps in EPSS:
        beta = ALPHA + eps
        for K in KS:
            for n in NS:
                cell = TABLE[eps][K][n]
                if cell is None:
                    # '64': no single (r, k) pair is valid at delta (otherwise the table would not say 64)
                    best = min(staircase_bound([(r, k)], K, n, beta) for r in range(0, K + 1)
                               for k in list(range(1, n + 1)) + [None] if not (r == 0 and k is None))
                    assert best > DELTA, (eps, K, n, best)
                    continue
                pairs, bnd = cell
                v = staircase_bound(pairs, K, n, beta)
                assert abs(v - bnd) <= 0.0005 + 1e-9, (eps, K, n, pairs, v, bnd)
                assert v <= DELTA + 1e-12, (eps, K, n, v)
                for r, k in pairs:  # every default k <= ceil(n beta) (tile-design conjecture region)
                    assert k is None or k <= math.ceil(n * beta - 1e-9), (eps, K, n, r, k)
                if len(pairs) == 1:  # single pair: staircase = b_k (K+1-r)/(K+1)
                    r, k = pairs[0]
                    assert abs(v - b_k(k, n, beta) * (K + 1 - r) / (K + 1)) < 1e-12
                lines.append(f"  eps={eps} K={K:2d} n={n:2d} {pairs} bound recomputed {v:.4f} (table {bnd:.3f})")
    # spot values from theory_pc.md
    assert abs(staircase_bound([(16, None)], 16, 0, 0.2) - 1 / 17) < 1e-12
    assert abs(b_k(1, 9, 0.2) - 0.8 ** 9) < 1e-12
    return lines


def m2_checks():
    # binomial cdf vs independent computation; M2 trivial iff (1-beta)^n > delta; fast == g2a reference
    for n in (5, 9, 11, 19):
        for beta in (0.2, 0.15):
            for k in range(n + 1):
                ref = sum(math.comb(n, i) * beta ** i * (1 - beta) ** (n - i) for i in range(k + 1))
                assert abs(g2a.binom_cdf(k, n, beta) - ref) < 1e-12
    assert min(n for n in range(1, 100) if 0.8 ** n <= 0.1) == 11
    assert min(n for n in range(1, 100) if 0.85 ** n <= 0.1) == 15
    rng = np.random.default_rng(1)
    for _ in range(3000):
        n = int(rng.choice(NS + (11, 15, 30)))
        M = int(rng.choice((64, 256)))
        eps = float(rng.choice(EPSS))
        x = rng.integers(1, M + 1, n)
        if rng.random() < 0.3:
            x = np.minimum(x, 3)
        cdf = np.array([g2a.binom_cdf(k, n, ALPHA + eps) for k in range(n + 1)])
        assert m2_fast(x, M, ALPHA + eps, cdf) == g2a.m2_local_pac(x, M, eps), (n, M, eps, x)
    for n in (0, 5, 9, 10):
        cdf = np.array([g2a.binom_cdf(k, n, 0.2) for k in range(n + 1)])
        assert m2_fast(np.ones(n, int), 64, 0.2, cdf) == 64
    # PC rule unit checks
    assert pc_lambda([(16, None)], np.arange(1, 17), np.array([], int), 64) == 16
    assert pc_lambda([(0, 2)], np.array([5]), np.array([3, 9, 7, 1]), 64) == 7
    assert pc_lambda([(1, 1)], np.array([20]), np.array([3, 9]), 64) == 20
    assert pc_lambda([(1, 1)], np.array([2]), np.array([3, 9]), 64) == 9
    assert pc_lambda([(0, 2), (8, 3)], np.arange(10, 18), np.array([1, 2, 30, 40]), 64) == min(30, max(17, 2))
    assert pc_lambda(None, np.arange(5), np.arange(5), 64) == 64


def synth_tower(rng, mu, s_sd=0.5):
    """theory_pc.md synthetic tiled tower: S = clip(ceil(exp(mu + e_tile + s Z)), 1, 64), log-normal tile sizes,
    tile effect SD 0.4 (plus a positive size-rank link: big tiles worse), N ~ U[800, 3000], 6 fit users removed."""
    N = int(rng.integers(800, 3001))
    sizes = []
    while sum(sizes) < N:
        sizes.append(int(np.ceil(rng.lognormal(np.log(15), 1.0))))
    sizes = np.array(sizes)
    sizes[-1] -= sizes.sum() - N
    sizes = sizes[sizes > 0]
    tile = np.repeat(np.arange(len(sizes)), sizes)
    ls = np.log(sizes)
    e = rng.normal(0, 0.4, len(sizes)) + 0.3 * (ls - ls.mean()) / (ls.std() + 1e-9)
    S = np.clip(np.ceil(np.exp(mu + e[tile] + s_sd * rng.standard_normal(N))), 1, 64).astype(np.int64)
    # 6 fit users from 6 distinct tiles (removed from the frame)
    perm = rng.permutation(N)
    _, first = np.unique(tile[perm], return_index=True)
    fit = rng.permutation(perm[first])[:N_FIT]
    keep = np.ones(N, bool)
    keep[fit] = False
    S, tile = S[keep], tile[keep]
    _, tile = np.unique(tile, return_inverse=True)
    W = weighted_miss(S, np.arange(len(S)), tile, 64, "area")
    order = np.argsort(tile, kind="stable")
    _, start, cnt = np.unique(tile[order], return_index=True, return_counts=True)
    return dict(S=S, W=W, order=order, start=start, cnt=cnt)


def synth_check(lines):
    """Area-design PC on synthetic towers: exchangeable towers (drawn without replacement from a synthetic pool),
    iid-tile calibration sweeps, frame area miss. Assert V <= bound + 3 SE in every checked cell."""
    rng = np.random.default_rng([SEED, 9])
    cells = [(0.1, 1, 9), (0.1, 2, 9), (0.1, 16, 9), (0.1, 8, 19), (0.1, 16, 19), (0.1, 4, 5), (0.1, 16, 0),
             (0.05, 2, 19), (0.05, 16, 9)]
    ndraw = 4000
    for tau in (0.5, 1.0):
        pool = [synth_tower(rng, rng.normal(2.5, tau)) for _ in range(600)]
        q = {eps: np.array([qmin(T["W"], ALPHA + eps) for T in pool]) for eps in EPSS}
        for eps, K, n in cells:
            pairs, bnd = TABLE[eps][K][n]
            beta = ALPHA + eps
            fails, lens = 0, 0
            for _ in range(ndraw):
                idx = rng.choice(len(pool), K + 1, replace=False)
                T = pool[idx[0]]
                qs = np.sort(q[eps][idx[1:]])
                kt = rng.integers(len(T["start"]), size=n)
                u = T["order"][T["start"][kt] + (rng.random(n) * T["cnt"][kt]).astype(np.int64)]
                lam = pc_lambda(pairs, qs, T["S"][u], 64)
                fails += T["W"][lam - 1] > beta + 1e-12
                lens += lam
            V = fails / ndraw
            se = math.sqrt(max(V * (1 - V), 1e-4) / ndraw)
            ok = V <= bnd + 3 * se
            lines.append(f"  synthetic tau={tau} eps={eps} K={K:2d} n={n:2d}: V={V:.3f} (SE {se:.3f}) vs bound "
                         f"{bnd:.3f}; mean list {lens / ndraw:.1f} -> {'ok' if ok else 'VIOLATION'}")
            assert ok, lines[-1]


# ------------------------------------------------------------------ exploratory diagnostics (added AFTER looking)
def diagnostics(store, towers, targets, nb=64, met="area"):
    """EXPLORATORY (written after seeing C1 fail; not pre-registered, no pass/fail). Splits PC failure into the
    two factors of Theorem PC-W, using the same source draws as run_eval:
      source factor  P(R_t >= r), R_t = #{j: q_j < q_t}       theory (K+1-r)/(K+1) under exchangeability
      local factor   P(C <= k-1), C = #{i: X_i >= q_t}         theory <= b_k under the iid-tile design
    and reports V against the frame miss W_t (what the theorem certifies) next to the protocol's non-sweep miss."""
    S = store[(nb, met)]
    city_of = np.array([T["ci"] for T in towers])
    by_city = {c: np.flatnonzero(city_of == c) for c in range(len(CITY_DIRS))}
    lines = []
    for e_i, eps in enumerate(EPSS):
        beta = ALPHA + eps
        for K in KS:
            Rt, Cn, vf, vn = [], {n: [] for n in NS}, {n: [] for n in NS}, {n: [] for n in NS}
            for t in targets:
                others = [c for c in range(len(CITY_DIRS)) if c != city_of[t]]
                for r in range(R):
                    for KK in KS:  # replay the run_eval stream exactly
                        rs = np.random.default_rng([SEED, 5, t, r, KK])
                        cs = rs.choice(others, KK, replace=False)
                        src = np.array([by_city[c][rs.integers(len(by_city[c]))] for c in cs])
                        if KK == K:
                            break
                    qt = S["q"][t, r, e_i]
                    qs = np.sort(S["q"][src, r, e_i])
                    Rt.append(int((qs < qt).sum()))
                    for ni, n in enumerate(NS):
                        x = S["X"][t, r, :n]
                        Cn[n].append(int((x >= qt).sum()))
                        cell = TABLE[eps][K][n]
                        lam = pc_lambda(None if cell is None else cell[0], qs, x, nb)
                        vf[n].append(S["mc"][t, r, 0][lam - 1] > beta + 1e-12)
                        vn[n].append(S["mc"][t, r, ni][lam - 1] > beta + 1e-12)
            Rt = np.array(Rt)
            for n in NS:
                cell = TABLE[eps][K][n]
                if cell is None:
                    continue
                pairs, bnd = cell
                C = np.array(Cn[n])
                txt = (f"  eps={eps} K={K:2d} n={n:2d} {str(pairs):18s} bound {bnd:.3f}  V(non-sweep, protocol) "
                       f"{np.mean(vn[n]):.3f}  V(frame W_t) {np.mean(vf[n]):.3f}")
                if len(pairs) == 1:
                    r0, k0 = pairs[0]
                    sf = np.mean(Rt >= r0) if r0 > 0 else 1.0
                    lf = np.mean(C <= k0 - 1) if k0 is not None else 1.0
                    txt += (f" | source P(R>={r0}) {sf:.3f} (theory {(K + 1 - r0) / (K + 1):.3f}); local "
                            f"P(C<={'-' if k0 is None else k0 - 1}) {lf:.3f} (b_k {b_k(k0, n, beta):.3f})")
                lines.append(txt)
            hist = np.bincount(Rt, minlength=K + 1) / len(Rt)
            lines.append(f"  eps={eps} K={K:2d} distribution of R_t (theory uniform {1 / (K + 1):.3f} each): "
                         + " ".join(f"{h:.3f}" for h in hist))
    # target vs source difficulty by tower group
    q = S["q"][:, :, 0].mean(1)
    grp = np.array([T["set"] for T in towers])
    lines.append(f"  mean q_j (eps=0.1, frame area 80% quantile) by tower group: fresh27 {q[grp == 'fresh27'].mean():.1f}"
                 f", g2a24 {q[grp == 'g2a24'].mean():.1f}")
    return lines


# ------------------------------------------------------------------ formatting
def fmt_cells(res, prefix, eps, title, ks_methods=("PC", "M3", "DU"), with_bound=True):
    lines = [title, "  method K   n   mean miss (SE)   V=P(m>b) (SE)  bound   mean list  trivial  list/oracle"]
    order = [("M1", -1), ("M2", -1), ("M8", -1)] + [(m, K) for m in ks_methods for K in KS] + [("M6", 16)]
    for m, K in order:
        for n in NS:
            key = prefix + (eps, m, K, n)
            if key not in res:
                continue
            c = res[key]
            b = ""
            if m == "PC" and with_bound:
                cell = TABLE[eps][K][n]
                b = "  64 " if cell is None else f"{cell[1]:.3f}"
            else:
                b = "  -  "
            lines.append(f"  {m:3s} {K:3d} {n:3d}   {c['miss']:.3f} ({c['seM']:.3f})    {c['V']:.3f} ({c['seV']:.3f})"
                         f"   {b}   {c['lam']:6.1f}    {c['triv']:.2f}     {c['ratio']:.2f}")
    return "\n".join(lines)


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    out = ["G2-c results. SIMULATED (DeepMIMO v4, 28 GHz; 17 train cities x 3 towers = 51). Nothing MEASURED here.",
           "Protocol: Paper2/G2/PROTOCOL_G2c.md (committed 7162b6f before this code); PC rule: theory_pc.md s1-2.",
           f"alpha={ALPHA}, delta={DELTA}, beta=alpha+eps; V = P(target area miss > beta) over targets x reps; "
           f"SE = city-cluster bootstrap ({BOOT}). R={R} reps per target; K source cities, one random tower each.", ""]
    out.append("SELF-CHECKS")
    tl = table_checks()
    out.append("  PC default table: every bound recomputed from b_k / staircase formula matches the protocol table "
               "(|diff| <= 0.0005); every '64' cell has no valid single pair; every k <= ceil(n beta).")
    out += tl
    m2_checks()
    out.append("  M2: binomial cdf matches direct sum; trivial iff (1-beta)^n > delta (n_min 11 at beta=.2, 15 at .15);"
               " fast M2 == g2a.m2_local_pac on 3000 random inputs; PC rule unit checks passed.")
    ts = time.time()
    sl = []
    synth_check(sl)
    out.append(f"  Synthetic area-design PC check (SIMULATED synthetic towers, {time.time() - ts:.0f}s):")
    out += sl
    out.append("")
    print("\n".join(out), flush=True)

    store = {}
    nT = len(CITY_DIRS) * 3
    for nb in BEAMS:
        for met in METRICS:
            store[(nb, met)] = dict(F=np.zeros((nT, R, nb)), q=np.zeros((nT, R, len(EPSS)), np.int32),
                                    X=np.zeros((nT, R, N_CAL), np.int32), mc=np.zeros((nT, R, len(NS), nb)),
                                    orc=np.zeros((nT, R, len(NS)), np.int32))
    towers = []
    for ci, cd in enumerate(CITY_DIRS):
        for bs in range(3):
            ti = len(towers)
            info = process_tower(cd, bs, ti, store)
            info["ci"] = ci
            info["set"] = "fresh27" if cd in FRESH_CITIES else "g2a24"
            towers.append(info)
            print(f"tower {ti:2d} {info['city']:13s} bs{bs} users {info['users']:6d} ({time.time() - t0:.0f}s)",
                  flush=True)
    tw = pd.DataFrame(towers)
    out.append("Towers (users with zero power in all beams = no path in front half-plane, dropped):")
    out.append(tw[["city", "bs", "set", "users_file", "dropped_no_path", "users", "tiles"]].to_string(index=False))
    out.append("")

    cdfs = {(n, eps): np.array([g2a.binom_cdf(k, n, ALPHA + eps) for k in range(n + 1)]) for n in NS for eps in EPSS}
    t1 = time.time()
    a = run_eval(store, towers, list(range(nT)), cdfs)
    print(f"evaluation done: {len(a)} rows ({time.time() - t1:.0f}s)", flush=True)
    a["viol"] = (a["miss"] > ALPHA + a["eps"] + 1e-12).astype(np.int8)
    a["trivial"] = (a["lam"] == a["beams"]).astype(np.int8)
    a["ci"] = tw["ci"].to_numpy()[a["t"].to_numpy()]
    a["city"] = tw["city"].to_numpy()[a["t"].to_numpy()]
    a["bs"] = tw["bs"].to_numpy()[a["t"].to_numpy()]
    a["targets"] = tw["set"].to_numpy()[a["t"].to_numpy()]

    keys = ["targets", "beams", "metric", "eps", "method", "K", "n"]
    t1 = time.time()
    res = boot_cells(a, keys, None)
    print(f"bootstrap done ({time.time() - t1:.0f}s)", flush=True)
    P = ("fresh27", 64, "area")
    g = lambda eps, m, K, n, f: res[P + (eps, m, K, n)][f]

    out.append(fmt_cells(res, P, 0.1, "PRIMARY: 27 fresh towers, 64 beams, area metric, lookup ranker, eps=0.1 "
                                      "(beta=0.2). M1/M2/M8 do not use sources (K=-1)."))
    out.append("")
    out.append(fmt_cells(res, P, 0.05, "PRIMARY: 27 fresh towers, 64 beams, area metric, eps=0.05 (beta=0.15)"))
    out.append("")

    # ---------------- hypotheses (PROTOCOL_G2c.md section 6)
    hyp = []
    parts, c1 = [], True
    for eps in EPSS:
        for K in KS:
            for n in NS:
                cell = TABLE[eps][K][n]
                if cell is None:
                    continue
                V, se = g(eps, "PC", K, n, "V"), g(eps, "PC", K, n, "seV")
                ok = V <= cell[1] + 2 * se
                c1 &= ok
                parts.append(f"e{eps}/K{K}/n{n}: {V:.3f}<={cell[1] + 2 * se:.3f}{'' if ok else ' FAIL'}")
    hyp.append(("C1", c1, "V(PC) <= bound + 2SE in every non-64 cell: " + "; ".join(parts)))
    parts, c2, c2_e1 = [], True, True
    for eps in EPSS:
        for K in KS:
            for n in NS:
                if TABLE[eps][K][n] is None:
                    continue
                tv = g(eps, "PC", K, n, "triv")
                ok = tv <= 0.10
                c2 &= ok
                if eps == 0.1:
                    c2_e1 &= ok
                parts.append(f"e{eps}/K{K}/n{n}: {tv:.2f}{'' if ok else ' FAIL'}")
    hyp.append(("C2", c2, "trivial fraction(PC) <= 0.10 in every non-64 cell (both eps; eps=0.1 cells only: "
                          f"{'PASS' if c2_e1 else 'FAIL'}): " + "; ".join(parts)))
    lpc, l6, ldu = g(0.1, "PC", 16, 9, "lam"), g(0.1, "M6", 16, 9, "lam"), g(0.1, "DU", 16, 9, "lam")
    c3a = lpc <= min(l6, ldu) - 2
    c3b_parts, c3b = [], True
    for K in KS:
        lp, l2 = g(0.1, "PC", K, 19, "lam"), g(0.1, "M2", -1, 19, "lam")
        ok = lp <= l2 + 1
        c3b &= ok
        c3b_parts.append(f"K={K}: {lp:.1f} vs {l2 + 1:.1f}{'' if ok else ' FAIL'}")
    c3 = c3a and c3b
    hyp.append(("C3", c3, f"(a) K=16,n=9: list(PC)={lpc:.1f} <= min(M6={l6:.1f}, DU={ldu:.1f})-2 = "
                          f"{min(l6, ldu) - 2:.1f}: {'ok' if c3a else 'FAIL'}; (b) n=19 list(PC) <= list(M2)+1: "
                + ", ".join(c3b_parts) + f": {'ok' if c3b else 'FAIL'}"))
    c4_parts, c4 = [], True
    for K in (1, 2):
        d = g(0.1, "PC", K, 9, "lam") - g(0.1, "M1", -1, 9, "lam")
        c4 &= d <= 10
        c4_parts.append(f"K={K}: list(PC)={g(0.1, 'PC', K, 9, 'lam'):.1f} - list(M1)={g(0.1, 'M1', -1, 9, 'lam'):.1f}"
                        f" = {d:.1f}")
    hyp.append(("C4", c4, "n=9: list(PC) - list(M1) <= 10: " + "; ".join(c4_parts)))
    v5, s5 = g(0.05, "M1", -1, 9, "V"), g(0.05, "M1", -1, 9, "seV")
    c5 = v5 > DELTA + 2 * s5
    hyp.append(("C5", c5, f"eps=0.05, n=9: V(M1)={v5:.3f} > delta+2SE={DELTA + 2 * s5:.3f}"))
    out.append("HYPOTHESES (pass rules PROTOCOL_G2c.md section 6; primary = 27 fresh towers, 64 beams, area metric)")
    for h, ok, txt in hyp:
        out.append(f"  {h}: {'PASS' if ok else 'FAIL'}  {txt}")
    out.append("")
    if not c1:
        dec = "C1 fails -> no method claim. Diagnose, then a new protocol."
    elif c3 or c4:
        dec = ("C1 passes and C3 or C4 passes -> method + theory paper (product frontier, PC, wireless validation); "
               "then plan the one-shot confirmation (DeepMIMO test cities and College Ave, each needs user approval).")
    else:
        dec = "C1 passes, C3 and C4 fail -> theory paper with a validity demonstration; no efficiency claim."
    out.append("DECISION (PROTOCOL_G2c.md section 8): " + dec)
    out.append("")

    # per-city breakdown (descriptive)
    pr = a[(a.targets == "fresh27") & (a.beams == 64) & (a.metric == "area")]
    out.append("PRIMARY per target city (descriptive): V of PC at eps=0.1 (K=1,n=9 / K=16,n=9 / K=8,n=19), "
               "V of M1 n=9 at eps=0.1 / 0.05; mean list PC K=1 n=9; oracle n=9")
    for city, x in pr.groupby("city", sort=False):
        f = lambda eps, m, K, n, col: x[(x.eps == eps) & (x.method == m) & (x.K == K) & (x.n == n)][col].mean()
        out.append(f"  {city:13s} PC {f(0.1, 'PC', 1, 9, 'viol'):.2f} / {f(0.1, 'PC', 16, 9, 'viol'):.2f} / "
                   f"{f(0.1, 'PC', 8, 19, 'viol'):.2f}   M1 {f(0.1, 'M1', -1, 9, 'viol'):.2f} / "
                   f"{f(0.05, 'M1', -1, 9, 'viol'):.2f}   list PC(1,9)={f(0.1, 'PC', 1, 9, 'lam'):.1f}  "
                   f"oracle={f(0.1, 'M8', -1, 9, 'lam'):.1f}")
    out.append("")
    out.append("EXPLORATORY DIAGNOSTICS (added after seeing the C1 result; not pre-registered; no pass/fail; "
               "SIMULATED). Primary setting, 27 fresh targets, 64 beams, area metric, same source draws.")
    out += diagnostics(store, towers, [i for i, T in enumerate(towers) if T["set"] == "fresh27"])
    sub = a[(a.beams == 64) & (a.metric == "area") & (a.method == "PC")].copy()
    sub["targets"] = "all51"
    ra = boot_cells(sub, keys, None, seed=8)
    out.append("  PC V over ALL 51 targets pooled (a random tower of a random train city; city bootstrap over 17):")
    for eps in EPSS:
        cells = [f"K{K}/n{n}: {ra[('all51', 64, 'area', eps, 'PC', K, n)]['V']:.3f}"
                 f"({ra[('all51', 64, 'area', eps, 'PC', K, n)]['seV']:.3f}) vs {TABLE[eps][K][n][1]:.3f}"
                 for K in KS for n in NS if TABLE[eps][K][n] is not None]
        out.append(f"   eps={eps}: " + "; ".join(cells))
    out.append("  same split for the 24 G2-a targets (descriptive):")
    out += diagnostics(store, towers, [i for i, T in enumerate(towers) if T["set"] == "g2a24"])
    out.append("")
    out.append("DESCRIPTIVE ONLY (no pass/fail; SIMULATED)")
    for tg, nb, met in (("g2a24", 64, "area"), ("fresh27", 256, "area"), ("fresh27", 64, "user"),
                        ("g2a24", 256, "area"), ("g2a24", 64, "user"), ("fresh27", 256, "user")):
        for eps in EPSS:
            lab = {"fresh27": "27 fresh towers", "g2a24": "24 G2-a towers (seen in G2-a)"}[tg]
            dz = " (user metric: SRSWOR-user calibration design, user-weighted q_j and miss)" if met == "user" else ""
            out.append(fmt_cells(res, (tg, nb, met), eps, f"[{lab}, {nb} beams, {met} metric{dz}, eps={eps}]"))
            out.append("")
    # sanity on run output
    m8 = a[a.method == "M8"]
    assert (m8["miss"] <= ALPHA + 1e-12).all()
    assert (a[(a.method == "M2") & (a.eps == 0.1) & (a.n <= 9)]["trivial"] == 1).all()
    assert (a[(a.method == "M1") & (a.n < 9)]["trivial"] == 1).all()
    assert (a[(a.method == "DU") & (a.K < 9)]["trivial"] == 1).all()
    for eps in EPSS:
        for K in KS:
            for n in NS:
                if TABLE[eps][K][n] is None:
                    assert (a[(a.method == "PC") & (a.eps == eps) & (a.K == K) & (a.n == n)]["trivial"] == 1).all()
    m1 = a[(a.method == "M1") & (a.n >= 9) & (a.beams == 64) & (a.metric == "area") & (a.eps == 0.1)]
    m1m = m1.groupby("n")["miss"].mean()
    out.append("Self-check: M1 mean area miss (all 51 targets, 64 beams) at n=9/19 = "
               + " / ".join(f"{v:.3f}" for v in m1m) + " (marginal target 0.1; per-sweep exclusion makes it approx.)")
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 30  # bytes on macOS
    tot = time.time() - t0
    out.append(f"Runtime {tot:.0f} s (Apple M1, system python3); peak RSS {peak:.2f} GB")
    text = "\n".join(out)
    (HERE / "g2c_summary.txt").write_text(text + "\n")
    a.drop(columns=["ci"]).to_csv(HERE / "g2c_results.csv.gz", index=False, float_format="%.5g")
    print(text, flush=True)
    print(f"rows written {len(a)}; total runtime {time.time() - t0:.0f} s; peak RSS {peak:.2f} GB", flush=True)


if __name__ == "__main__":
    main()

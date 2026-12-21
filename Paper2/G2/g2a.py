"""G2-a: per-site guarantees for beam lists at a new tower, from K source towers and n local sweeps.

SIMULATED DATA (DeepMIMO v4, Remcom, 28 GHz; 8 cities x 3 towers). DEVELOPMENT evidence only (see PROTOCOL.md).
Rules in Paper2/G2/PROTOCOL.md (committed before this code). Methods M1-M8 as in PROTOCOL.md section 4;
SC-PAC (M6) and site-CRC (M5) as in scoping/method.md sections 2-3.

Run:  python3 Paper2/G2/g2a.py            (system python3, numpy + pandas only)
Outputs (Paper2/G2/): results.csv.gz, summary.txt; stdout is tee'd to run.log by the caller.
"""
import glob
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CITY_DIRS = ("city_0_newyork_28", "city_2_chicago_28", "city_3_houston_28", "city_4_phoenix_28",
             "city_5_philadelphia_28", "city_11_santaclara_28", "city_9_sanfrancisco_28", "city_13_columbus_28")
GOOD = 10 ** -0.1          # 1 dB
NOISE_DB = -25.0           # noise floor relative to the tower's median peak
TILE = 10.0                # m
N_FIT, N_CAL_MAX = 6, 29
NS = (0, 5, 9, 19, 29)
ALPHA, DELTA = 0.1, 0.1
EPS_MAIN, EPS_SEC = 0.1, 0.05
R = 50
THETAS = np.linspace(0.0, 1.0, 201)
KS = (3, 6, 9, 12, 15, 21)
N_SUBSETS = 20
BOOT = 1000
METHODS = ("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8")
NAMES = {"M1": "local split conformal", "M2": "local-PAC (Vovk)", "M3": "borrowed pooled", "M4": "GHCP 1-pt/tower",
         "M5": "site-CRC (B=1)", "M6": "SC-PAC (proposed)", "M7": "site-PAC n=0", "M8": "oracle (ref)",
         "M6c": "SC-PAC city-level fix (delta=0.2)"}
SEED = 20261221


def ceil_(x):
    return int(math.ceil(x - 1e-9))


# ------------------------------------------------------------------ data
def load_towers():
    towers = []
    for ci, cd in enumerate(CITY_DIRS):
        for bs in range(3):
            # only the 24 G2-a tower files are opened; no locked/test city is touched
            z = np.load(ROOT / "Sim/out/deepmimo" / cd / f"g1_bs{bs}_beams.npz")
            P256 = z["power"].astype(np.float64)
            xy = z["xy"].astype(np.float64)
            P64 = P256.reshape(len(P256), 64, 4).max(2)
            zero = P256.max(1) == 0  # no path in the array's front half-plane: dropped, count reported
            d = dict(city=cd.split("_")[2], ci=ci, bs=bs, n_all=len(P256), n_zero=int(zero.sum()))
            keep = ~zero
            t = np.floor(xy[keep] / TILE).astype(np.int64)
            _, tile = np.unique(t, axis=0, return_inverse=True)
            d["tile"] = tile.ravel()
            d["xy"] = xy[keep]
            for nb, P in ((64, P64), (256, P256)):
                P = P + np.median(P.max(1)) * 10 ** (NOISE_DB / 10)  # as Paper2/G0/headroom.py (all users)
                P = P[keep]
                pmax = P.max(1, keepdims=True)
                d[f"G{nb}"] = P >= pmax * GOOD
                d[f"Pn{nb}"] = P / pmax
                d[f"best{nb}"] = P.argmax(1)
            d["n"] = int(keep.sum())
            d["n_tiles"] = int(tile.max() + 1)
            towers.append(d)
    return towers


def draw_sweeps(T, rng):
    """Tile design: one random user per 10 m tile, tiles in random order. Returns (fit idx, cal-pool idx)."""
    perm = rng.permutation(T["n"])
    _, first = np.unique(T["tile"][perm], return_index=True)
    units = perm[first]
    units = units[rng.permutation(len(units))]
    assert len(units) >= N_FIT + N_CAL_MAX
    return units[:N_FIT], units[N_FIT:N_FIT + N_CAL_MAX]


def first_good_rank(G, pred):
    """1-based rank of the first good beam under pred, ties broken by beam index (= stable argsort of -pred)."""
    pg = np.where(G, pred, -np.inf)
    g = pg.argmax(1)
    pm = pg[np.arange(len(G)), g][:, None]
    idx = np.arange(G.shape[1])[None]
    return 1 + (pred > pm).sum(1) + ((pred == pm) & (idx < g[:, None])).sum(1)


def first_good_rank_slow(G, pred):
    order = np.argsort(-pred, 1, kind="stable")
    return np.take_along_axis(G, order, 1).argmax(1) + 1


def lookup(xy_fit, Pn_fit, xy):  # Paper2/G0/headroom.py lookup (profiles normalised to their peak)
    w = 1 / (1 + ((xy[:, None, :] - xy_fit[None]) ** 2).sum(-1))
    return w @ Pn_fit


def score_all(T, nb, ranker, fit):
    G, Pn, best = T[f"G{nb}"], T[f"Pn{nb}"], T[f"best{nb}"]
    if ranker == "lookup":
        pred = lookup(T["xy"][fit], Pn[fit], T["xy"])
    else:  # popularity of the best beam over the fit sweeps, ties by mean normalised profile (as G2 scoping)
        fr = np.bincount(best[fit], minlength=nb) + 1e-3 * Pn[fit].mean(0)
        pred = np.broadcast_to(fr, G.shape)
    return first_good_rank(G, pred)


def build_scores(towers, settings):
    """Per (setting, tower, rep): window histogram (users minus fit and cal-pool sweeps) and cal-pool scores."""
    out = {}
    nT = len(towers)
    for (nb, ranker) in settings:
        out[(nb, ranker)] = dict(win=np.zeros((nT, R, nb + 1), np.int64), cal=np.zeros((nT, R, N_CAL_MAX), np.int64))
    for ti, T in enumerate(towers):
        for r in range(R):
            rng = np.random.default_rng([SEED, 1, ti, r])
            fit, cal = draw_sweeps(T, rng)
            mask = np.ones(T["n"], bool)
            mask[fit] = False
            mask[cal] = False
            for (nb, ranker) in settings:
                s = score_all(T, nb, ranker, fit)
                out[(nb, ranker)]["win"][ti, r] = np.bincount(s[mask], minlength=nb + 1)
                out[(nb, ranker)]["cal"][ti, r] = s[cal]
    return out


# ------------------------------------------------------------------ methods
def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))


def m1_local_conformal(x, M):
    n = len(x)
    k = ceil_((1 - ALPHA) * (n + 1))
    return M if k > n else int(np.sort(x)[k - 1])


def m2_local_pac(x, M, eps):
    """Smallest lambda with P(Bin(n, alpha+eps) <= #{S_i > lambda}) <= delta; M if none."""
    n = len(x)
    t = ALPHA + eps
    if n == 0 or (1 - t) ** n > DELTA:
        return M
    for lam in range(1, M + 1):
        k = int((x > lam).sum())
        if binom_cdf(k, n, t) <= DELTA:
            return lam
    return M


def quantile_from_counts(cnt, q):
    """smallest l in 1..M with CDF(l) >= q; cnt indexed 0..M (index 0 unused)."""
    c = np.cumsum(cnt[1:]) / cnt[1:].sum()
    return int(np.searchsorted(c, q - 1e-12, side="left") + 1)


def ecdf_counts(cnt):
    return np.cumsum(cnt[1:]) / cnt[1:].sum()


def ecdf_scores(x, M):
    if len(x) == 0:
        return np.zeros(M)
    return np.cumsum(np.bincount(x, minlength=M + 1)[1:]) / len(x)


def est_prior(Fsrc, M):
    """method.md est_prior: F0 = mean of source ECDFs; c by moments at the pooled (1-alpha) quantile."""
    F0 = Fsrc.mean(0)
    l0 = int(np.searchsorted(F0, 1 - ALPHA))
    l0 = min(l0, M - 2)
    v = Fsrc[:, l0].var(ddof=1) if len(Fsrc) > 1 else 1e-6
    p = F0[l0]
    c = p * (1 - p) / max(v, 1e-6) - 1
    return F0, float(np.clip(c, 0.5, 1000.0))


def lam_grid(Floc, n, F0, c, M):
    """lambda_theta for every theta in THETAS and every row of Floc (B, M) -> (B, T) in 1..M."""
    Fp = (c * F0[None] + n * Floc) / (c + n)
    Fp[:, -1] = 1.0
    B = len(Fp)
    off = 2.0 * np.arange(B)[:, None]
    flat = (Fp + off).ravel()
    q = THETAS[None] - 1e-12 + off
    cnt = np.searchsorted(flat, q.ravel(), side="left").reshape(B, -1) - np.arange(B)[:, None] * M
    return np.minimum(cnt + 1, M)


def certify(lam_src, mwin_src, thr):
    """window loss curves L (K2, T) and critical theta indices (len(THETAS) = +inf)."""
    L = np.take_along_axis(mwin_src, lam_src - 1, 1)
    ok = L <= thr + 1e-12
    crit = np.where(ok.any(1), ok.argmax(1), len(THETAS))
    return L, crit


def scpac_from_crit(crit, lam_t, delta, M):
    K2 = len(crit)
    r = ceil_((1 - delta) * (K2 + 1))
    if r > K2:
        return M
    th = np.sort(crit)[r - 1]
    return M if th >= len(THETAS) else int(lam_t[th])


def sitecrc(L, lam_t, M):
    K2 = len(L)
    risk = (L.sum(0) + 1.0) / (K2 + 1)
    ok = np.flatnonzero(risk <= ALPHA + 1e-12)
    return M if len(ok) == 0 else int(lam_t[ok[0]])


def miss_curves(win):
    """win (..., M+1) counts -> miss curve m(l) = P(S > l), l = 1..M, shape (..., M)."""
    c = np.cumsum(win[..., 1:], -1)
    tot = c[..., -1:]
    return 1.0 - c / tot


# ------------------------------------------------------------------ one evaluation cell
def run_target(D, towers, t, r, src, M, eps, rng, ns=NS, methods_all=True, city_fix=False):
    """Returns list of (n, method, lam) for target t in repetition r with source towers src."""
    win, cal = D["win"], D["cal"]
    mw = D["mwin"]
    thr = ALPHA + eps
    out = []
    K = len(src)
    src = np.asarray(src)
    K1 = K // 3
    p = rng.permutation(K)
    I1, I2 = src[p[:K1]], src[p[K1:]]
    if city_fix:  # pre-listed fix: one pseudo-target per city (a random I2 tower), delta = 0.2
        sel = []
        for c in np.unique([towers[j]["ci"] for j in I2]):
            cand = [j for j in I2 if towers[j]["ci"] == c]
            sel.append(cand[rng.integers(len(cand))])
        I2 = np.array(sel)
    dlt = 0.2 if city_fix else DELTA
    Fsrc = np.array([ecdf_counts(win[j, r]) for j in I1]) if K1 > 0 else np.zeros((0, M))
    if K1 > 0:
        F0, c = est_prior(Fsrc, M)
    else:
        F0, c = np.linspace(1 / M, 1, M), 1.0  # unreachable in the protocol (K >= 3); kept for safety
    # n-independent methods
    if methods_all:
        lam3 = quantile_from_counts(win[src, r].sum(0), 1 - ALPHA)
        pts = []
        for j in src:
            cj = win[j, r, 1:]
            pts.append(int(rng.choice(M, p=cj / cj.sum()) + 1))
        lam4 = m1_local_conformal(np.array(pts), M) if K >= 1 else M
    lam7 = None
    for n in ns:
        x_t = cal[t, r, :n]
        lam_t = lam_grid(ecdf_scores(x_t, M)[None], n, F0, c, M)[0]
        Floc = np.array([ecdf_scores(cal[j, r, :n], M) for j in I2])
        lam_src = lam_grid(Floc, n, F0, c, M)
        L, crit = certify(lam_src, mw[I2, r], thr)
        lam6 = scpac_from_crit(crit, lam_t, dlt, M)
        if city_fix:
            out.append((n, "M6c", lam6))
            continue
        out.append((n, "M6", lam6))
        if n == 0:
            lam7 = lam6
        if not methods_all:
            out.append((n, "M5", sitecrc(L, lam_t, M)))
            continue
        out.append((n, "M1", m1_local_conformal(x_t, M)))
        out.append((n, "M2", m2_local_pac(x_t, M, eps)))
        out.append((n, "M3", lam3))
        out.append((n, "M4", lam4))
        out.append((n, "M5", sitecrc(L, lam_t, M)))
    if not city_fix:
        if lam7 is None:  # M7 = M6 with n = 0, same split and prior
            lam_t0 = lam_grid(np.zeros((1, M)), 0, F0, c, M)[0]
            ls0 = lam_grid(np.zeros((len(I2), M)), 0, F0, c, M)
            _, crit0 = certify(ls0, mw[I2, r], thr)
            lam7 = scpac_from_crit(crit0, lam_t0, DELTA, M)
        for n in ns:
            out.append((n, "M7", lam7))
            if methods_all:
                lam8 = int(np.flatnonzero(mw[t, r] <= ALPHA + 1e-12)[0] + 1)
                out.append((n, "M8", lam8))
    return out


def loco_sources(towers, t):
    return [j for j in range(len(towers)) if towers[j]["ci"] != towers[t]["ci"]]


def run_setting(D, towers, M, eps, tag, city_fix=False):
    rows = []
    for t in range(len(towers)):
        src = loco_sources(towers, t)
        for r in range(R):
            rng = np.random.default_rng([SEED, 2, tag, int(city_fix), t, r])
            for n, m, lam in run_target(D, towers, t, r, src, M, eps, rng, city_fix=city_fix):
                rows.append((t, r, n, len(src), -1, m, lam))
    return rows


def run_kscaling(D, towers, M, eps, tag, reps):
    rows = []
    for t in range(len(towers)):
        src_all = np.array(loco_sources(towers, t))
        for K in KS:
            for s in range(N_SUBSETS):
                rs = np.random.default_rng([SEED, 3, tag, t, K, s])
                sub = np.sort(rs.choice(src_all, K, replace=False))
                for r in range(reps):
                    rng = np.random.default_rng([SEED, 4, tag, t, K, s, r])
                    for n, m, lam in run_target(D, towers, t, r, sub, M, eps, rng, methods_all=False):
                        rows.append((t, r, n, K, s, m, lam))
                    # M3 and M4 at this K (n-independent): pooled and GHCP 1-pt/tower on the subset
                    lam3 = quantile_from_counts(D["win"][sub, r].sum(0), 1 - ALPHA)
                    pts = [int(rng.choice(M, p=D["win"][j, r, 1:] / D["win"][j, r, 1:].sum()) + 1) for j in sub]
                    lam4 = m1_local_conformal(np.array(pts), M)
                    for n in NS:
                        rows.append((t, r, n, K, s, "M3", lam3))
                        rows.append((t, r, n, K, s, "M4", lam4))
    return rows


def to_frame(rows, D, towers, setting, beams, ranker, eps):
    a = pd.DataFrame(rows, columns=["t", "rep", "n", "K", "subset", "method", "lam"])
    mw = D["mwin"]
    t, r, lam = a["t"].to_numpy(), a["rep"].to_numpy(), a["lam"].to_numpy()
    a["miss"] = mw[t, r, lam - 1]
    orc = np.array([[int(np.flatnonzero(mw[i, j] <= ALPHA + 1e-12)[0] + 1) for j in range(R)]
                    for i in range(len(towers))])
    a["oracle"] = orc[t, r]
    a["viol"] = (a["miss"] > ALPHA + eps + 1e-12).astype(np.int8)
    a["trivial"] = (a["lam"] == beams).astype(np.int8)
    a["city"] = [towers[i]["city"] for i in t]
    a["ci"] = [towers[i]["ci"] for i in t]
    a["bs"] = [towers[i]["bs"] for i in t]
    a.insert(0, "setting", setting)
    a.insert(1, "beams", beams)
    a.insert(2, "ranker", ranker)
    a.insert(3, "eps", eps)
    return a


# ------------------------------------------------------------------ statistics
def boot_stats(x, rng_seed=7):
    """city-cluster bootstrap (1000 resamples of the 8 cities): V, mean miss and their SEs."""
    ci = x["ci"].to_numpy()
    cities = np.arange(len(CITY_DIRS))
    cnt = np.bincount(ci, minlength=8).astype(float)
    sv = np.bincount(ci, weights=x["viol"].to_numpy(float), minlength=8)
    sm = np.bincount(ci, weights=x["miss"].to_numpy(float), minlength=8)
    rng = np.random.default_rng(rng_seed)
    W = np.stack([np.bincount(rng.choice(cities, len(cities)), minlength=8) for _ in range(BOOT)]).astype(float)
    den = W @ cnt
    V_b, m_b = (W @ sv) / den, (W @ sm) / den
    return sv.sum() / cnt.sum(), V_b.std(ddof=1), sm.sum() / cnt.sum(), m_b.std(ddof=1)


def cell_table(df):
    res = {}
    for (m, n), x in df.groupby(["method", "n"]):
        V, seV, mm, sem = boot_stats(x)
        res[(m, n)] = dict(V=V, seV=seV, miss=mm, seM=sem, lam=x["lam"].mean(), triv=x["trivial"].mean(),
                           ratio=(x["lam"] / x["oracle"]).mean(), rows=len(x))
    return res


def fmt_table(res, title, methods, ns=NS):
    lines = [title, "  method                         n   mean miss (SE)   V=P(m>a+e) (SE)  mean list  trivial  list/oracle"]
    for m in methods:
        for n in ns:
            if (m, n) not in res:
                continue
            c = res[(m, n)]
            lines.append(f"  {m:3s} {NAMES[m]:26s} {n:3d}   {c['miss']:.3f} ({c['seM']:.3f})    {c['V']:.3f} ({c['seV']:.3f})"
                         f"     {c['lam']:6.1f}   {c['triv']:.2f}     {c['ratio']:.2f}")
    return "\n".join(lines)


def icc_table(D, towers, M):
    """intraclass correlation (one-way, ICC(1), k = 3 towers per city) of log per-tower oracle 90% quantile."""
    mw = D["mwin"]
    q = np.array([np.median([np.flatnonzero(mw[i, j] <= ALPHA + 1e-12)[0] + 1 for j in range(R)])
                  for i in range(len(towers))])
    y = np.log(q).reshape(8, 3)
    k = 3
    msb = k * ((y.mean(1) - y.mean()) ** 2).sum() / (8 - 1)
    msw = ((y - y.mean(1, keepdims=True)) ** 2).sum() / (8 * (k - 1))
    return (msb - msw) / (msb + (k - 1) * msw), q


# ------------------------------------------------------------------ self-checks
def self_checks():
    rng = np.random.default_rng(0)
    G = rng.random((500, 64)) < 0.1
    G[np.arange(500), rng.integers(0, 64, 500)] = True
    pred = rng.integers(0, 5, (500, 64)).astype(float)  # many ties
    assert (first_good_rank(G, pred) == first_good_rank_slow(G, pred)).all()
    pred = rng.random((500, 64))
    assert (first_good_rank(G, pred) == first_good_rank_slow(G, pred)).all()
    # local-PAC: trivial iff (1-a-e)^n > delta. (0.8)^n <= 0.1 <=> n >= 11
    nmin = min(n for n in range(1, 100) if 0.8 ** n <= 0.1)
    assert nmin == 11, nmin
    nmin05 = min(n for n in range(1, 100) if 0.85 ** n <= 0.1)
    assert nmin05 == 15, nmin05
    for n in (0, 5, 9, 10):
        assert m2_local_pac(np.ones(n, int), 64, 0.1) == 64
    assert m2_local_pac(np.ones(11, int), 64, 0.1) == 1
    # local conformal: trivial for n < 9; n = 9 gives the max
    assert m1_local_conformal(np.arange(1, 9), 64) == 64
    assert m1_local_conformal(np.arange(1, 10), 64) == 9
    # SC-PAC: r > K2 (trivial) iff K2 < 9
    for K2 in range(1, 20):
        assert (ceil_(0.9 * (K2 + 1)) > K2) == (K2 < 9), K2
    assert scpac_from_crit(np.zeros(8, int), np.ones(201, int), DELTA, 64) == 64
    assert scpac_from_crit(np.zeros(9, int), np.full(201, 7), DELTA, 64) == 7
    # lam_grid: monotone in theta, theta = 0 -> 1, and n = 0 is the pooled quantile
    F0 = np.cumsum(np.full(64, 1 / 64))
    lg = lam_grid(np.zeros((1, 64)), 0, F0, 5.0, 64)[0]
    assert lg[0] == 1 and (np.diff(lg) >= 0).all() and lg[-1] <= 64
    assert lg[np.searchsorted(THETAS, 0.9)] == quantile_from_counts(np.r_[0, np.ones(64)], 0.9)
    x = np.array([3, 3, 3])
    lg = lam_grid(ecdf_scores(x, 64)[None], 3, F0, 1e-9, 64)[0]  # c -> 0: local empirical quantile
    assert lg[-2] == 3 and lg[1] == 3 and lg[-1] == 64, lg  # theta=1 needs F_post=1: only at M (prior mass)
    # GHCP 1-pt/tower: trivial iff K < 9
    for K in range(1, 15):
        assert (m1_local_conformal(np.ones(K, int), 64) == 64) == (K < 9)
    print("self-checks passed", flush=True)


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    self_checks()
    towers = load_towers()
    print(f"loaded {len(towers)} towers ({time.time() - t0:.1f}s)", flush=True)
    tw = pd.DataFrame([dict(city=T["city"], bs=T["bs"], users_file=T["n_all"], dropped_no_path=T["n_zero"],
                            users=T["n"], tiles=T["n_tiles"]) for T in towers])
    print(tw.to_string(index=False), flush=True)
    settings = [(64, "lookup"), (256, "lookup"), (64, "pop")]
    S = build_scores(towers, settings)
    for k in S:
        S[k]["mwin"] = miss_curves(S[k]["win"].astype(float))
    print(f"scored {len(settings)} settings x 24 towers x {R} reps ({time.time() - t0:.0f}s)", flush=True)

    frames = []
    # primary
    D = S[(64, "lookup")]
    t1 = time.time()
    rows = run_setting(D, towers, 64, EPS_MAIN, 0)
    prim = to_frame(rows, D, towers, "primary", 64, "lookup", EPS_MAIN)
    frames.append(prim)
    print(f"primary done ({time.time() - t1:.0f}s)", flush=True)
    # secondary descriptive settings
    sec = {}
    for name, key, eps, tag in (("beams256", (256, "lookup"), EPS_MAIN, 1), ("popularity", (64, "pop"), EPS_MAIN, 2),
                                ("eps0.05", (64, "lookup"), EPS_SEC, 3)):
        t1 = time.time()
        rows = run_setting(S[key], towers, key[0], eps, tag)
        sec[name] = to_frame(rows, S[key], towers, name, key[0], key[1], eps)
        frames.append(sec[name])
        print(f"{name} done ({time.time() - t1:.0f}s)", flush=True)
    # K-scaling (descriptive); reps reduced only if needed for runtime
    reps_k = int(sys.argv[1]) if len(sys.argv) > 1 else R
    t1 = time.time()
    rows = run_kscaling(D, towers, 64, EPS_MAIN, 0, reps_k)
    ksc = to_frame(rows, D, towers, "kscaling", 64, "lookup", EPS_MAIN)
    frames.append(ksc)
    print(f"K-scaling done, reps per subset {reps_k} ({time.time() - t1:.0f}s)", flush=True)

    # ---------------- hypotheses
    res = cell_table(prim)
    se = lambda m, n: res[(m, n)]["seV"]
    V = lambda m, n: res[(m, n)]["V"]
    L = lambda m, n: res[(m, n)]["lam"]
    out = ["G2-a results. SIMULATED (DeepMIMO v4, 28 GHz, 24 towers = 8 cities x 3). DEVELOPMENT evidence (PROTOCOL.md).",
           f"alpha={ALPHA}, delta={DELTA}; V = P(site miss > alpha+eps) over targets x reps; SE = city-cluster bootstrap "
           f"({BOOT}). R={R} reps per target tower; leave-one-city-out (K=21).", ""]
    out.append("Towers (users with zero power in all beams = no path in the front half-plane, dropped):")
    out.append(tw.to_string(index=False))
    out.append("")
    out.append(fmt_table(res, "PRIMARY: 64 beams, lookup ranker, eps=0.1, K=21", METHODS))
    out.append("")
    hyp = []
    h1 = all(V("M6", n) <= DELTA + 2 * se("M6", n) for n in NS)
    hyp.append(("H1", h1, "V(M6) <= delta + 2SE at every n: " +
                ", ".join(f"n={n}: {V('M6', n):.3f} <= {DELTA + 2 * se('M6', n):.3f}" for n in NS)))
    h2 = V("M1", 9) > DELTA
    hyp.append(("H2", h2, f"V(M1, n=9) = {V('M1', 9):.3f} > {DELTA}"))
    h3parts, h3 = [], True
    for n in (5, 9):
        valid_others = [m for m in METHODS if m not in ("M6", "M8") and V(m, n) <= DELTA + 2 * se(m, n)]
        ok = L("M6", n) <= 54 and all(L("M6", n) < L(m, n) for m in valid_others)
        h3 &= ok
        h3parts.append(f"n={n}: list(M6)={L('M6', n):.1f} (<=54: {L('M6', n) <= 54}); valid others: " +
                       ", ".join(f"{m}={L(m, n):.1f}" for m in valid_others) + f" -> {'ok' if ok else 'fail'}")
    hyp.append(("H3", h3, "; ".join(h3parts)))
    h4 = V("M3", 9) > DELTA + 2 * se("M3", 9)
    hyp.append(("H4", h4, f"V(M3) = {V('M3', 9):.3f} > {DELTA + 2 * se('M3', 9):.3f} (M3 does not depend on n)"))
    # H5 from the K-scaling run
    kres = {}
    for (m, K), x in ksc[ksc["n"] == 9].groupby(["method", "K"]):
        kres[(m, K)] = x["trivial"].mean()
    K2 = {K: K - K // 3 for K in KS}
    triv_small = [K for K in KS if K2[K] < 9]
    h5a = all(kres[("M6", K)] == 1.0 for K in triv_small)
    h5b = kres[("M6", 21)] < 1.0 and res[("M6", 9)]["triv"] < 1.0
    h5c = all(kres[("M4", K)] == 1.0 for K in KS if K < 9)
    h5 = h5a and h5b and h5c
    hyp.append(("H5", h5, f"M6 trivial fraction at K2<9 (K={triv_small}): " +
                ", ".join(f"K={K}: {kres[('M6', K)]:.2f}" for K in triv_small) +
                f"; at K=21: {kres[('M6', 21)]:.2f} (primary run {res[('M6', 9)]['triv']:.2f}); M4 trivial at K<9: " +
                ", ".join(f"K={K}: {kres[('M4', K)]:.2f}" for K in KS if K < 9) +
                " (n=9 rows; M6 and M4 triviality does not depend on n except via theta_j=inf)"))
    h6 = all(L("M6", n) <= L("M2", n) + 2 for n in (19, 29))
    hyp.append(("H6", h6, "; ".join(f"n={n}: list(M6)={L('M6', n):.1f} vs list(M2)+2={L('M2', n) + 2:.1f}"
                                    for n in (19, 29))))
    out.append("HYPOTHESES (pass rules from PROTOCOL.md section 6)")
    for h, ok, txt in hyp:
        out.append(f"  {h}: {'PASS' if ok else 'FAIL'}  {txt}")
    out.append("")

    fix_txt = None
    if not h1:
        t1 = time.time()
        rows = run_setting(D, towers, 64, EPS_MAIN, 0, city_fix=True)
        fix = to_frame(rows, D, towers, "primary_cityfix", 64, "lookup", EPS_MAIN)
        frames.append(fix)
        rf = cell_table(fix)
        okf = all(rf[("M6c", n)]["V"] <= 0.2 + 2 * rf[("M6c", n)]["seV"] for n in NS)
        out.append(fmt_table(rf, "PRE-LISTED FIX (H1 failed): SC-PAC city-level certification, delta=0.2", ["M6c"]))
        out.append(f"  fix validity at its own delta=0.2: {'PASS' if okf else 'FAIL'} ; "
                   "also V at delta=0.1 target reported above (same V column)")
        fix_txt = okf
        print(f"city-level fix done ({time.time() - t1:.0f}s)", flush=True)
    else:
        out.append("Pre-listed city-level fix: not run (H1 passed).")
    out.append("")
    # decision rule
    if h1 and h2 and h3 and h4:
        dec = "H1-H4 pass -> method paper; proceed to G2-b with frozen code (user approval needed)."
    elif not h1 and fix_txt:
        dec = "H1 failed, fix passed -> report clustering as a limit; G2-b uses the city-level variant."
    elif not h1:
        dec = "H1 failed, fix failed -> no per-site method claim; characterisation of the (n, K) frontier."
    elif not h3:
        dec = "H3 failed, H1 passed -> valid but not efficient: frontier/characterisation paper, no efficiency claim."
    else:
        dec = "H1 and H3 pass but H2 or H4 fail: not covered by a listed row; see notes."
    out.append("DECISION (PROTOCOL.md section 7): " + dec)
    out.append("")

    # per-city breakdown (descriptive)
    out.append("PRIMARY per held-out city (descriptive): V at n=9 for M1 / M6, and n=29 for M2 / M6; mean list M6 n=9")
    for city, x in prim.groupby("city", sort=False):
        g = lambda m, n, col: x[(x.method == m) & (x.n == n)][col].mean()
        out.append(f"  {city:13s} V M1(9)={g('M1', 9, 'viol'):.2f} M6(9)={g('M6', 9, 'viol'):.2f} "
                   f"M2(29)={g('M2', 29, 'viol'):.2f} M6(29)={g('M6', 29, 'viol'):.2f}  list M6(9)={g('M6', 9, 'lam'):.1f}"
                   f"  oracle={x[(x.method == 'M8') & (x.n == 9)]['lam'].mean():.1f}")
    out.append("")
    out.append("SECONDARY (descriptive only)")
    for name, f in sec.items():
        b = f["beams"].iloc[0]
        out.append(fmt_table(cell_table(f), f"[{name}] {b} beams, {f['ranker'].iloc[0]} ranker, eps={f['eps'].iloc[0]}, K=21",
                             METHODS))
        out.append("")
    out.append(f"[K-scaling] 64 beams, lookup, eps=0.1; {N_SUBSETS} random source subsets per (target, K), "
               f"{reps_k} reps per subset. V (SE) / mean list / trivial fraction")
    kr = {}
    for (m, K, n), x in ksc.groupby(["method", "K", "n"]):
        Vv, sV, _, _ = boot_stats(x)
        kr[(m, K, n)] = (Vv, sV, x["lam"].mean(), x["trivial"].mean())
    for m in ("M3", "M4", "M5", "M6", "M7"):
        for n in ((0,) if m in ("M3", "M4", "M7") else NS):
            cells = "  ".join(f"K={K}: {kr[(m, K, n)][0]:.3f}({kr[(m, K, n)][1]:.3f})/{kr[(m, K, n)][2]:.1f}/"
                              f"{kr[(m, K, n)][3]:.2f}" for K in KS)
            out.append(f"  {m} n={n:2d} | {cells}")
    out.append("")
    out.append("[ICC] one-way ICC(1) of log per-tower oracle 90% quantile (median over reps), 8 cities x 3 towers")
    for key, lab in (((64, "lookup"), "64 lookup"), ((256, "lookup"), "256 lookup"), ((64, "pop"), "64 popularity")):
        icc, q = icc_table(S[key], towers, key[0])
        out.append(f"  {lab:14s} ICC = {icc:.2f}; per-tower oracle q90: " + " ".join(f"{v:g}" for v in q))
    out.append("")
    # self-check on run output: local conformal marginal validity
    m1 = prim[(prim.method == "M1") & (prim.n >= 9)].groupby("n")["miss"].mean()
    out.append("Self-check: M1 mean miss at n=9/19/29 = " + " / ".join(f"{v:.3f}" for v in m1) + " (marginal target 0.1)")
    assert (m1 <= 0.12).all(), m1
    assert (prim[(prim.method == "M2") & (prim.n <= 9)]["trivial"] == 1).all()
    assert (prim[prim.method == "M8"]["miss"] <= ALPHA + 1e-12).all()
    assert (ksc[(ksc.method == "M6") & ksc.K.isin(triv_small)]["trivial"] == 1).all()
    tot = time.time() - t0
    out.append(f"Runtime {tot:.0f} s (Apple M1, system python3)")
    text = "\n".join(out)
    (HERE / "summary.txt").write_text(text + "\n")
    allf = pd.concat(frames, ignore_index=True)
    allf.drop(columns=["ci"]).to_csv(HERE / "results.csv.gz", index=False, float_format="%.5g")
    print(text, flush=True)
    print(f"rows written {len(allf)}; total runtime {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()

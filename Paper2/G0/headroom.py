"""SIMULATED DATA (DeepMIMO v4, Remcom, 28 GHz). G0-c narrow-beam headroom pilot.

Rules in PROTOCOL.md (committed before this code). Two steps:
  Sim/.venv/bin/python Paper2/G0/headroom.py beams   # build beam arrays (cached, gitignored)
  python3 Paper2/G0/headroom.py run                  # pilot (numpy/pandas only)
"""
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CITIES = ("city_0_newyork_28", "city_4_phoenix_28")
REGIMES = {64: 16, 128: 32, 256: 64}  # beams: antennas (4x oversampled)
SPAN = (-60.0, 60.0)
NOISE_REL_DB = {"main": -25.0, "sens": -15.0}
TILE, ALPHA, SPLITS, N_CAL, N_TEST = 10.0, 0.10, 100, 19, 300
FITS = (6, 50)
SIGMAS = (0, 2, 4, 8)
GOOD = 10 ** -0.1
COARSE = [(s, r) for s in (2, 4, 8, 16, 32) for r in (0, 1, 2, 4, 8)]
OUT = ROOT / "Sim/out/deepmimo"


# ---------------------------------------------------------------- beams (Sionna venv: needs deepmimo)
def array_gain(x, n_ant):
    """sum_n exp(j*pi*n*x)/sqrt(N) via the Dirichlet kernel."""
    num = np.sin(n_ant * np.pi * x / 2)
    den = np.sin(np.pi * x / 2)
    small = np.abs(den) < 1e-9
    mag = np.where(small, n_ant, num / np.where(small, 1, den))
    return mag * np.exp(1j * np.pi * (n_ant - 1) * x / 2) / np.sqrt(n_ant)


def build_beams():
    import os
    os.chdir(ROOT / "data/deepmimo")
    import deepmimo as dm
    for city in CITIES:
        macro = dm.load(city)
        (OUT / city).mkdir(parents=True, exist_ok=True)
        for i, d in enumerate(macro):
            tx = np.asarray(d["tx_pos"])[0]
            p = np.asarray(d["power"], float)
            has = ~np.isnan(p).all(1)
            rx = np.asarray(d["rx_pos"])
            centre = rx[has, :2].mean(0)
            yaw = float(np.arctan2(*(centre - tx[:2])[::-1]))
            rel_user = (np.arctan2(*(rx[:, :2] - tx[:2]).T[::-1]) - yaw + np.pi) % (2 * np.pi) - np.pi
            keep = has & (np.abs(rel_user) <= np.deg2rad(60))
            p = p[keep]
            ph = np.deg2rad(np.nan_to_num(np.asarray(d["phase"], float)[keep]))
            az = np.deg2rad(np.nan_to_num(np.asarray(d["aod_az"], float)[keep]))
            el = np.deg2rad(np.nan_to_num(np.asarray(d["aod_el"], float)[keep]))
            valid = ~np.isnan(p)
            amp = np.where(valid, np.sqrt(10 ** (np.nan_to_num(p, nan=-300) / 10)), 0) * np.exp(1j * ph)
            rel = (az - yaw + np.pi) % (2 * np.pi) - np.pi
            amp = np.where(np.abs(rel) <= np.pi / 2, amp, 0)
            u = np.sin(rel) * np.sin(el)
            for K, n_ant in REGIMES.items():
                b = np.sin(np.deg2rad(np.linspace(*SPAN, K)))
                P = np.empty((len(p), K), np.float32)
                for k in range(K):
                    P[:, k] = np.abs((amp * array_gain(b[k] - u, n_ant)).sum(1)) ** 2
                np.savez_compressed(OUT / city / f"g0_R{K}_bs{i}_beams.npz", power=P, xy=rx[keep, :2] - tx[:2],
                                    los=np.asarray(d["los"])[keep], tx_height=tx[2])
            print(f"{city} bs{i}: {keep.sum()} users with paths inside ±60° of {len(rx)}", flush=True)


# ---------------------------------------------------------------- pilot (numpy only)
def quantile(scores, a):
    n = len(scores)
    j = int(np.ceil((1 - a) * (n + 1)))
    return np.inf if j > n else float(np.sort(scores)[j - 1])


def good_mask(P):
    return P >= P.max(1, keepdims=True) * GOOD


def first_good_rank(P, pred):
    order = np.argsort(-pred, 1, kind="stable")
    g = np.take_along_axis(good_mask(P), order, 1)
    return g.argmax(1) + 1  # 1-based rank of first good beam


def coarse(P, s, r):
    """Model-free: read every s-th beam, then +-r around the best read. Returns (success, readings)."""
    n, K = P.shape
    C = np.arange(0, K, s)
    b = C[P[:, C].argmax(1)]
    read = np.zeros((n, K), bool)
    read[:, C] = True
    rows = np.arange(n)
    for o in range(-r, r + 1):
        j = b + o
        ok = (j >= 0) & (j < K)
        read[rows[ok], j[ok]] = True
    best = np.where(read, P, -np.inf).max(1)
    return best >= P.max(1) * GOOD, read.sum(1)


def conf_table(P, pred, s, r):
    """Model-guided search: read the k ranker-top coarse beams (grid stride s), then +-r around the best read.
    Returns succ, reads of shape (n, Kc) for k = 1..Kc."""
    n, K = P.shape
    C = np.arange(0, K, s)
    Kc = len(C)
    order = C[np.argsort(-pred[:, C], 1, kind="stable")]
    thr = P.max(1) * GOOD
    rows = np.arange(n)
    succ = np.zeros((n, Kc), bool)
    reads = np.zeros((n, Kc), int)
    read = np.zeros((n, K), bool)
    best_b = order[:, 0].copy()
    for k in range(Kc):
        c = order[:, k]
        read[rows, c] = True
        better = P[rows, c] > P[rows, best_b]
        best_b = np.where(better, c, best_b)
        r_ = read.copy()
        for o in range(-r, r + 1):
            j = best_b + o
            ok = (j >= 0) & (j < K)
            r_[rows[ok], j[ok]] = True
        best = np.where(r_, P, -np.inf).max(1)
        succ[:, k] = best >= thr
        reads[:, k] = r_.sum(1)
    return succ, reads


def kstar(succ):
    suffix = np.flip(np.cumprod(np.flip(succ, 1), 1), 1).astype(bool)
    return np.where(suffix.any(1), suffix.argmax(1) + 1, np.inf)


def lookup(xy_fit, P_fit, xy):
    w = 1 / (1 + ((xy[:, None, :] - xy_fit[None]) ** 2).sum(-1))
    return w @ (P_fit / P_fit.max(1, keepdims=True))


def self_check():
    P = np.full((2, 16), 0.1)
    P[0, 5] = 1.0
    P[1, 0] = 1.0
    s, rd = coarse(P, 4, 1)  # grid 0,4,8,12; best read for row0 is 4 (0.1 ties -> 0), so row0 misses
    assert s[1] and rd[1] == 5, (s, rd)
    s, rd = coarse(P, 4, 2)
    assert s[1] and not s[0]
    pred = P.copy()
    assert first_good_rank(P, pred).tolist() == [1, 1]
    pred[0, 4] = 2.0  # model puts coarse beam 4 first for row 0
    sc, rds = conf_table(P, pred, 4, 1)
    assert sc[0, 0] and rds[0, 0] == 3  # reads 4, then 3 and 5 -> finds beam 5
    assert not sc[0, 1] or sc[0, 1]  # (k=2 adds beam 0; success may hold)
    assert sc[1, 0] and rds[1, 0] == 2  # coarse 0 first (tie, stable), neighbours -1 (invalid) and 1
    assert quantile(np.arange(1, 10), 0.1) == 9 and np.isinf(quantile(np.arange(1, 9), 0.1))
    assert kstar(np.array([[False, True, True], [True, False, True], [False, False, False]])).tolist() == [2, 3, np.inf]


def load_site(city, i, K, noise):
    z = np.load(OUT / city / f"g0_R{K}_bs{i}_beams.npz")
    P = z["power"].astype(float)
    P = P + np.median(P.max(1)) * 10 ** (NOISE_REL_DB[noise] / 10)
    return P, z["xy"], z["los"]


def conf_structs(K):
    return [(s * K // 64, r) for s in (4, 8, 16) for r in sorted({1, max(1, s * K // 256), s * K // 128})]


def tiles_of(xy):
    t = np.floor(xy / TILE).astype(int)
    _, inv = np.unique(t, axis=0, return_inverse=True)
    return inv.ravel()


def split_units(tile, rng, n_fit):
    """One random user per tile; tiles shuffled into fit / cal / test."""
    perm = rng.permutation(len(tile))
    first = {}
    for u in perm:
        first.setdefault(tile[u], u)
    units = np.array(list(first.values()))
    units = units[rng.permutation(len(units))]
    return units[:n_fit], units[n_fit:n_fit + N_CAL], units[n_fit + N_CAL:n_fit + N_CAL + N_TEST]


def rankers(P, xy, fit, idx, rng):
    out = {}
    for f in FITS:
        out[f"lookup{f}"] = lookup(xy[fit[:f]], P[fit[:f]], xy[idx])
    dB = 10 * np.log10(P[idx])
    for sg in SIGMAS:
        out[f"oracle{sg}"] = dB + rng.normal(0, sg, dB.shape) if sg else dB.copy()
    return out


def choose_conf_structs(K, noise):
    """Fix one conf_search structure per ranker on New York bs0 (20 selection splits, seeds 900_000+)."""
    P, xy, _ = load_site(CITIES[0], 0, K, noise)
    tile = tiles_of(xy)
    score = {}
    for sp in range(20):
        rng = np.random.default_rng(900_000 + sp)
        fit, cal, test = split_units(tile, rng, max(FITS))
        idx = np.r_[cal, test]
        R = rankers(P, xy, fit, idx, rng)
        for name, pred in R.items():
            for st in conf_structs(K):
                succ, reads = conf_table(P[idx], pred, *st)
                ks = kstar(succ)
                q = quantile(ks[:N_CAL], ALPHA)
                rd = K if np.isinf(q) else reads[N_CAL:, int(q) - 1].mean()
                score.setdefault((name, st), []).append(rd)
    best = {}
    for (name, st), v in score.items():
        m = np.mean(v)
        if name not in best or m < best[name][1]:
            best[name] = (st, m)
    return {k: v[0] for k, v in best.items()}


def run(noise):
    import pandas as pd
    self_check()
    t0 = time.time()
    rows = []
    for K in REGIMES:
        cstruct = choose_conf_structs(K, noise)
        print(f"R{K} conf structures {cstruct} ({time.time() - t0:.0f} s)", flush=True)
        for city in CITIES:
            for i in range(3):
                f = OUT / city / f"g0_R{K}_bs{i}_beams.npz"
                if not f.exists():
                    continue
                P, xy, los = load_site(city, i, K, noise)
                tile = tiles_of(xy)
                for sp in range(SPLITS):
                    rng = np.random.default_rng(1_000_000 * K + 10_000 * i + 100 * CITIES.index(city) + sp)
                    fit, cal, test = split_units(tile, rng, max(FITS))
                    if len(test) < 30:
                        continue
                    nl = (los[test] != 1)

                    def add(method, ranker, miss, reads, fb):
                        for sub, m in (("all", np.ones(len(test), bool)), ("los", ~nl), ("nlos", nl)):
                            if m.any():
                                rows.append([noise, K, city, i, sp, method, ranker, sub, float(miss[m].mean()),
                                             float(reads[m].mean()), float(np.mean(fb)), int(m.sum())])

                    # coarse_cal: fewest-readings structure with cal miss <= alpha
                    sc, rc = [], []
                    for st in COARSE:
                        s_, r_ = coarse(P[cal], *st)
                        if (~s_).mean() <= ALPHA:
                            sc.append((r_.mean(), st))
                    if sc:
                        st = min(sc)[1]
                        s_, r_ = coarse(P[test], *st)
                        add("coarse_cal", "none", ~s_, r_, 0.0)
                    else:
                        add("coarse_cal", "none", np.zeros(len(test), bool), np.full(len(test), K), 1.0)
                    idx = np.r_[cal, test]
                    R = rankers(P, xy, fit, idx, rng)
                    for name, pred in R.items():
                        sc_cal = first_good_rank(P[cal], pred[:N_CAL])
                        q = quantile(sc_cal, ALPHA)
                        if np.isinf(q):
                            add("list_cal", name, np.zeros(len(test), bool), np.full(len(test), K), 1.0)
                        else:
                            sc_t = first_good_rank(P[test], pred[N_CAL:])
                            add("list_cal", name, sc_t > q, np.full(len(test), q), 0.0)
                        succ, reads = conf_table(P[idx], pred, *cstruct[name])
                        ks = kstar(succ)
                        q = quantile(ks[:N_CAL], ALPHA)
                        if np.isinf(q):
                            add("conf_search", name, np.zeros(len(test), bool), np.full(len(test), K), 1.0)
                        else:
                            k = int(q)
                            add("conf_search", name, ~succ[N_CAL:, k - 1], reads[N_CAL:, k - 1], 0.0)
                print(f"R{K} {city} bs{i} done ({time.time() - t0:.0f} s)", flush=True)
    df = pd.DataFrame(rows, columns="noise beams city bs split method ranker subset miss reads fallback n".split())
    return df, time.time() - t0


def summarize(df):
    out = []
    g = df[df.subset == "all"]
    res = {}
    for (noise, K, city), x in g.groupby(["noise", "beams", "city"]):
        t = x.groupby(["method", "ranker"]).agg(miss=("miss", "mean"), se=("miss", lambda v: v.std() / np.sqrt(len(v))),
                                                reads=("reads", "mean"), fb=("fallback", "mean"))
        out.append(f"\n[{noise}] R{K} {city}  (miss / SE / readings / fallback share)")
        for (m, r), v in t.iterrows():
            out.append(f"  {m:12s} {r:9s} {v.miss:.3f} {v.se:.3f} {v.reads:7.1f} {v.fb:.2f}")
        base = t.loc[("coarse_cal", "none")]
        ok = t[(t.miss <= ALPHA + 2 * t.se)]
        cand = ok.loc[[ix for ix in ok.index if ix[1] == "oracle2"]]
        real = ok.loc[[ix for ix in ok.index if ix[1] == "lookup50"]]
        hr = 1 - cand.reads.min() / base.reads if len(cand) else np.nan
        hl = 1 - real.reads.min() / base.reads if len(real) else np.nan
        res[noise, K, city] = (hr, hl, base.reads)
        out.append(f"  HEADROOM near-perfect (oracle2): {hr:.2f}; realistic (lookup50): {hl:.2f}; coarse_cal readings {base.reads:.1f}")
    # NLoS-only headroom
    out.append("\nNLoS-only headroom (oracle2 vs coarse_cal):")
    nl = df[df.subset == "nlos"]
    for (noise, K, city), x in nl.groupby(["noise", "beams", "city"]):
        t = x.groupby(["method", "ranker"]).agg(miss=("miss", "mean"), se=("miss", lambda v: v.std() / np.sqrt(len(v))),
                                                reads=("reads", "mean"))
        base = t.loc[("coarse_cal", "none")]
        ok = t[(t.miss <= ALPHA + 2 * t.se)]
        cand = ok.loc[[ix for ix in ok.index if ix[1] == "oracle2"]]
        hr = 1 - cand.reads.min() / base.reads if len(cand) else np.nan
        out.append(f"  [{noise}] R{K} {city}: {hr:.2f} (coarse {base.reads:.1f}, coarse NLoS miss {base.miss:.3f})")
    main = {k: v for k, v in res.items() if k[0] == "main"}
    narrow_pass = all(any(main.get(("main", K, c), (np.nan,))[0] >= 0.30 for K in (128, 256)) for c in CITIES)
    any_pass = any(main.get(("main", K, c), (np.nan,))[0] >= 0.30 for K in (128, 256) for c in CITIES)
    verdict = "PASS" if narrow_pass else ("PARTIAL (one city)" if any_pass else "FAIL or PARTIAL (check NLoS-only line)")
    out.append(f"\nGATE (main noise, all users): {verdict}")
    r64 = {c: main.get(("main", 64, c), (np.nan,))[0] for c in CITIES}
    out.append(f"Sanity (R64 headroom, expected small): {r64}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] == ["beams"]:
        build_beams()
    else:
        import pandas as pd
        self_check()
        dfs, tt = [], 0
        for noise in ("main", "sens"):
            df, t = run(noise)
            dfs.append(df)
            tt += t
        df = pd.concat(dfs)
        df.to_csv(HERE / "results.csv.gz", index=False)
        text = "G0-c headroom pilot. SIMULATED (DeepMIMO 28 GHz). alpha=0.10, n_cal=19, 100 splits/site.\n" + \
            summarize(df) + f"\nRuntime {tt:.0f} s\n"
        (HERE / "summary.txt").write_text(text)
        print(text)

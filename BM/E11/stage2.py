"""E11 stage 2: retest limits, same code for dev and replication scenarios. MEASURED DeepSense. Rules: PROTOCOL.md sections 6-8.
  python3 BM/E11/stage2.py --dev      scenarios 1, 2, 3, 4, 7 (used to write the code)
  python3 BM/E11/stage2.py --frozen   scenarios 5, 8, 9, 32, 33, 34 (once, after the freeze commit)"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import retest as rt
import stage1 as s1
from stage1d import KS, probs

R0, RADII, ALPHA, SPLITS, B = .25, (.1, .25, .5), .1, 40, 2000
DEV, FROZEN = (1, 2, 3, 4, 7), (5, 8, 9, 32, 33, 34)


def load(s):
    if s in DEV:
        xy, P, seq = s1.e1.guarded_load(s)
    elif s in (5, 8, 9):
        # same frame and GPS rule as Week8/confirm.py load_locked
        g = lambda k: np.load(next(s1.e1.calibrate.ROOT.glob(f"scenario{s}_{k}_1-*.npy")))  # noqa: E731
        P, seq, o = g("unit1_pwr_60ghz"), g("seq_index").ravel(), g("unit1_loc")[0][:2]
        xy = (g("unit2_loc_cal" if s in (8, 9) else "unit2_loc")[:, :2] - o) * [111_320, 111_320 * np.cos(np.deg2rad(o[0]))]
    elif s in (32, 33, 34):
        import pandas as pd
        sys.path.insert(0, str(s1.HERE.parent / "E4"))
        import e4
        P, seq, _, info = e4.ca_scenario(s)
        if info["dropped"]:
            raise RuntimeError("dropped rows would misalign GPS")
        f = e4.EX / e4.CA_CSV[s]
        d = pd.read_csv(f, usecols=["unit1_loc", "unit2_loc"])
        g = lambda v: np.array([float(t) for t in (f.parent / v.lstrip("./")).read_text().split()[:2]])  # noqa: E731
        o, u = g(d.unit1_loc[0]), np.array([g(v) for v in d.unit2_loc])
        xy = (u - o) * 111_320 * np.array([1, np.cos(np.radians(o[0]))])
    else:
        raise RuntimeError(f"scenario {s} is not allowed")
    xy, P, seq = np.asarray(xy, float), np.asarray(P, float), np.asarray(seq)
    if not (np.isfinite(xy).all() and (P > 0).all()):
        raise RuntimeError(f"scenario {s}: bad values")
    return xy, P, seq


def pair_table(v, nb, seq):
    """anchors x drives table of the mean of v(anchor, sample) over a drive's samples near the anchor; nan if none."""
    ids = np.unique(seq)
    A = np.full((len(seq), len(ids)), np.nan)
    for i, g in enumerate(nb):
        for k in g:
            A[i, np.searchsorted(ids, seq[k[0]])] = v(i, k).mean()
    return A, np.searchsorted(ids, seq)


def two_sided(A, d, seed=0):
    """Mean over anchors of the mean over other drives; interval from resampling drives on BOTH sides of the pairs."""
    ok, Z = np.isfinite(A), np.nan_to_num(A)
    w = np.vstack([np.ones(A.shape[1]), np.random.default_rng(seed).multinomial(A.shape[1], np.full(A.shape[1], 1 / A.shape[1]), B)]).astype(float)
    n = ok.astype(float) @ w.T
    with np.errstate(invalid="ignore"):
        m = np.where(n > 0, (Z @ w.T) / n, 0)
    a = w.T[d] * (n > 0)
    t = (a * m).sum(0) / a.sum(0)
    return t[0], *np.percentile(t[1:], [2.5, 97.5])


def models(xy, y, db, seq, ok, rng):
    """Position-only kNN rankers, whole drives held out. Best top-1, 1 dB hit, and the conformal list length K (90%)
    for two goals: contain the NAMED beam, or contain a beam within 1 dB. K calibrated on held-out drives."""
    ids, good, out = np.unique(seq), db >= -1, {K: [] for K in KS}
    for _ in range(SPLITS):
        g = dict(zip(rng.permutation(ids), np.arange(len(ids)) % 4))
        f = np.array([g[s] for s in seq])
        tr, ca, te = f < 2, f == 2, (f == 3) & ok
        if not te.any():
            continue
        for K in KS:
            r = {}
            for nm, q in (("c", ca), ("t", te)):
                o = np.argsort(-probs(xy[tr], y[tr], xy[q], K), 1, kind="stable")
                r[nm] = (o == y[q][:, None]).argmax(1) + 1, np.take_along_axis(good[q], o, 1).argmax(1) + 1
            m = ca.sum()
            k = [np.sort(r["c"][j])[min(int(np.ceil((1 - ALPHA) * (m + 1))), m) - 1] for j in (0, 1)]
            out[K].append([(r["t"][0] == 1).mean(), (r["t"][1] == 1).mean(), k[0], k[1], (r["t"][0] <= k[0]).mean(), (r["t"][1] <= k[1]).mean()])
    o = {K: np.mean(v, 0) for K, v in out.items()}
    return max(v[0] for v in o.values()), max(v[1] for v in o.values()), min(o.values(), key=lambda v: v[2])[[2, 4]], min(o.values(), key=lambda v: v[3])[[3, 5]]


def analyse(s):
    xy, P, seq = load(s)
    y, db = P.argmax(1), 10 * np.log10(P / P.max(1, keepdims=True))
    L = [f"scenario {s}: {len(P)} samples, {len(np.unique(seq))} drives"]
    for r in RADII:
        nb = rt.neighbours(xy, seq, r)
        A, d = pair_table(lambda i, k: y[k] == y[i], nb, seq)
        if np.isfinite(A).any(1).sum() < 50:
            L.append(f"  r={r}: fewer than 50 anchors")
            continue
        m, lo, hi = two_sided(A, d)
        G = [two_sided(pair_table(lambda i, k: ~(db[k] >= -x)[:, db[i] >= -x].any(1), nb, seq)[0], d) for x in (1, 3)]
        a3 = rt.agree(y, nb, 3)
        L.append(f"  r={r}{' PRIMARY' if r == R0 else ''}: anchors {np.isfinite(A).any(1).mean():.2f}; R2 {m:.3f} [{lo:.3f},{hi:.3f}]; top-1 limit {m ** .5:.3f} [{lo ** .5:.3f},{hi ** .5:.3f}]"
                 f"; 90% named-beam set floor {rt.size_floor(m, 2, ALPHA):.2f} [{rt.size_floor(hi, 2, ALPHA):.2f},{rt.size_floor(lo, 2, ALPHA):.2f}]"
                 f"; R3 {np.nanmean(a3):.3f} (limit {np.nanmean(a3) ** (1 / 3):.3f}, {np.isfinite(a3).sum()} anchors)"
                 f"; least one-beam miss 1 dB {G[0][0] / 2:.3f} [{G[0][1] / 2:.3f},{G[0][2] / 2:.3f}], 3 dB {G[1][0] / 2:.3f}")
        if r == R0:
            t, w, kn, kg = models(xy, y, db, seq, np.isfinite(A).any(1), np.random.default_rng(1))
            L.append(f"      position model (best of {len(KS)}, whole drives held out): top-1 {t:.3f}, within 1 dB {w:.3f}, gap {w - t:.3f}"
                     f"; 90% list: named beam K {kn[0]:.1f} (coverage {kn[1]:.3f}), within 1 dB K {kg[0]:.1f} (coverage {kg[1]:.3f}), ratio {kn[0] / kg[0]:.2f}")
    ep, _ = s1.episodes(xy, seq)
    i = s1.runs(ep, 2)
    if len(i) >= 20:
        a = (y[i] == y[i + 1]).astype(float)
        c = s1.cluster_ci(a, ep[i])
        L.append(f"  stopped (<= 0.05 m per step): {len(i)} pairs, {len(np.unique(ep[i]))} episodes; same beam {c[0]:.3f} [{c[1]:.3f},{c[2]:.3f}], per episode {c[3]:.3f}; limit for any sensor {c[0] ** .5:.3f} [{c[1] ** .5:.3f},{c[2] ** .5:.3f}]"
                 f"; named beam within 1 dB on the next sweep {(db[i + 1][np.arange(len(i)), y[i]] >= -1).mean():.3f}")
    else:
        L.append(f"  stopped: {len(i)} pairs, not used")
    return L


if __name__ == "__main__":
    rt.self_check()
    # toy check of the two-sided estimate: independent drives, known R2
    g = np.random.default_rng(3)
    p = g.dirichlet(np.full(6, .5), 30)
    pl, sq = np.tile(np.arange(30), 25), np.repeat(np.arange(25), 30)
    yy = np.array([g.choice(6, p=p[c]) for c in pl])
    t = two_sided(*pair_table(lambda i, k: yy[k] == yy[i], rt.neighbours(np.c_[pl * 9., pl * 0.], sq, .1), sq))
    assert t[1] <= (p ** 2).sum(1).mean() <= t[2] and abs(t[0] - (p ** 2).sum(1).mean()) < .05
    mode = {"--dev": DEV, "--frozen": FROZEN}[sys.argv[1]]
    with ProcessPoolExecutor(4) as ex:
        L = [f"E11 stage 2 code, {sys.argv[1][2:]} scenarios. MEASURED."] + [x for v in ex.map(analyse, mode) for x in v]
    (s1.HERE / f"stage2_{sys.argv[1][2:]}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

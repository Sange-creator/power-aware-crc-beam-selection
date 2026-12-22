"""E8: untuned BM-Case1 ranker against the best simple search (MEASURED dev). Rules: BM/E8/PROTOCOL.md.
Run: python3 BM/E8/e8.py"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E1"))
import e1  # noqa: E402  (installs the development-only guard)

SEED, SPL, BOOT, ALPHA, N = 145_000, 1000, 2000, 0.02, 49
THR = 10 ** -0.1
GRIDS = {"U": 8, "U-s6": 6, "U-s11": 11, "U-s16": 16}


def tower(g):
    parts = [e1.guarded_load(i) for i in e1.GROUPS[g]]
    sc = np.concatenate([np.full(len(p[1]), i) for p, i in zip(parts, e1.GROUPS[g])])
    return np.concatenate([p[1] for p in parts]).astype(float), sc, sc * 10_000 + np.concatenate([p[2] for p in parts])


# ------------------------------------------------------------------ simple searches
def interp_order(P, G, nonG):
    """Non-grid beams by distance to a parabola peak (dB) through the best grid beam and its grid neighbours."""
    D = 10 * np.log10(P[:, G])
    i = D.argmax(1)
    r = np.arange(len(P))
    c, l, u = D[r, i], D[r, np.maximum(i - 1, 0)], D[r, np.minimum(i + 1, len(G) - 1)]
    den = l - 2 * c + u
    inner = (i > 0) & (i < len(G) - 1) & (den < 0)
    shift = np.where(inner, 0.5 * (l - u) / np.where(den < 0, den, -1), 0.0)
    est = G[i] + shift * (G[1] - G[0])
    return np.argsort(np.abs(nonG[None] - est[:, None]), 1, kind="stable")


def searches(P):
    """Yields (name, served power, readings) for every simple search of protocol section 2."""
    J, r = np.arange(64)[None], np.arange(len(P))
    for s in range(2, 17):
        for off in sorted({0, (63 % s) // 2}):
            G = np.arange(off, 64, s)
            nonG = np.setdiff1d(np.arange(64), G)
            grid = np.isin(np.arange(64), G)[None]
            b0 = G[P[:, G].argmax(1)]
            for h in range(s + 1):
                m = grid | (np.abs(J - b0[:, None]) <= h)
                yield f"s{s}o{off}-win{h}", np.where(m, P, 0).max(1), m.sum(1)
            for kind, o in (("side", e1.geo_order(P, G, nonG)), ("interp", interp_order(P, G, nonG))):
                cm = e1.served_curve(P, G, nonG, o)
                for k in range(1, 13):
                    yield f"s{s}o{off}-{kind}{k}", cm[:, k], np.full(len(P), len(G) + k)
            m, h = np.repeat(grid, len(P), 0), -(-s // 2)
            while True:
                b = np.where(m, P, 0).argmax(1)
                for d in (-h, h):
                    ok = (b + d >= 0) & (b + d < 64)
                    m[r[ok], (b + d)[ok]] = True
                if h == 1:
                    break
                h = -(-h // 2)
            yield f"s{s}o{off}-halving", np.where(m, P, 0).max(1), m.sum(1)


def self_check():
    e1.self_check()
    rng = np.random.default_rng(0)
    P = np.exp(-0.5 * ((np.arange(64)[None] - rng.uniform(5, 58, 300)[:, None]) / 3.0) ** 2) + 0.01
    S = {n: (v, k) for n, v, k in searches(P)}
    for name, (st, hw) in {"s4o0-win2": (4, 2), "s8o0-win4": (8, 4), "s5o0-win2": (5, 2)}.items():
        a, b = e1.coarse_served(P, st, hw)
        assert np.array_equal(a, S[name][0]) and np.array_equal(b, S[name][1]), name
    # noise-free smooth peak: interpolation finds the best beam with 2 extra readings
    Q = np.exp(-0.5 * ((np.arange(64)[None] - rng.uniform(9, 47, 300)[:, None]) / 3.0) ** 2)  # no floor
    Z = {n: v for n, v, _ in searches(Q)}
    assert (Z["s8o0-interp2"] == Q.max(1)).all()
    assert S["s8o0-halving"][1].max() <= 14
    return len(S)


# ------------------------------------------------------------------ one tower
def run(g):
    torch.set_num_threads(1)
    P, sc, key = tower(g)
    drives = np.unique(key)
    col = np.searchsorted(drives, key)
    nd = len(drives)
    thr = P.max(1) * THR
    _, tb = e1.snr_bins(P)
    src = np.concatenate([tower(h)[0] for h in e1.TOWERS if h != g])
    early = set()
    for i in e1.GROUPS[g]:
        d = np.unique(key[sc == i])
        early |= set(d[: -(-len(d) // 2)].tolist())
    per = lambda v, m=None: np.bincount(col if m is None else col[m], v if m is None else v[m], nd)  # noqa: E731

    names, SM, SR, SB = [], [], [], []
    for n, v, k in searches(P):
        miss = (v < thr).astype(float)
        names.append(n)
        SM.append(per(miss)), SR.append(per(k.astype(float)))
        SB.append([per(miss, tb == b) for b in range(3)])
    NB = np.array([per(np.ones(len(P)), tb == b) for b in range(3)])
    out = dict(g=g, drives=drives, names=names, SM=np.array(SM), SR=np.array(SR), SB=np.array(SB), NB=NB,
               cnt=np.bincount(col, minlength=nd).astype(float), U={}, curve={})
    score = {}
    for m, s in GRIDS.items():
        B = np.arange(0, 64, s)
        nonB = np.setdiff1d(np.arange(64), B)
        X, Xt = e1.inputs(src, None, B, False), torch.tensor(e1.inputs(P, None, B, False))
        for sd in e1.MODEL_SEEDS:
            net = e1.pretrain(X, src.argmax(1), sd)
            with torch.no_grad():
                lg = net(Xt).numpy()
            o = np.argsort(-lg[:, nonB], 1, kind="stable")
            score[m, sd] = e1.scores(e1.served_curve(P, B, nonB, o), thr)
    for arm in e1.ARMS:
        T = np.zeros((SPL, nd))
        res = {m: np.zeros((SPL, nd)) for m in GRIDS}
        ub = np.zeros((3, SPL, nd))
        K = {m: np.zeros(SPL) for m in GRIDS}
        cur = np.zeros((13, nd))
        for s in range(SPL):
            rng = np.random.default_rng([SEED + s, e1.TOWERS.index(g), e1.ARMS.index(arm)])
            cal, te = e1.designs(key, None, drives, early, rng, arm)[1][N]
            t = np.unique(col[te])
            T[s, t] = 1
            for m, st in GRIDS.items():
                S = score[m, s % 3]
                k = e1.conf_K(S[cal], ALPHA, 64 - len(range(0, 64, st)))
                K[m][s] = k
                res[m][s] = np.bincount(col[te], S[te] > k, nd)
                if m == "U":
                    for b in range(3):
                        w = te[tb[te] == b]
                        ub[b, s] = np.bincount(col[w], S[w] > k, nd)
                    for q in range(13):
                        cur[q] += np.bincount(col[te], S[te] > q, nd)
        out["U"][arm] = dict(T=T, res=res, K=K, ub=ub)
        out["curve"][arm] = cur
    return out


# ------------------------------------------------------------------ statistics
def best(miss, reads, target):
    """Fewest readings among searches with miss <= target (ties: lower miss). Returns index."""
    ok = np.flatnonzero(miss <= target + 1e-12)
    return ok[np.lexsort((miss[ok], reads[ok]))[0]]


def main():
    t0 = time.time()
    ns = self_check()
    with ProcessPoolExecutor(3, mp_context=get_context("spawn")) as ex:
        R = {r["g"]: r for r in ex.map(run, e1.TOWERS)}
    L = [f"E8 untuned ranker vs best simple search. MEASURED DEVELOPMENT DATA. {ns} simple searches, {SPL} splits, "
         f"{BOOT} resamples.", ""]
    rows, sav, val = [], {}, {}
    allm = {g: r["SM"].sum(1) / r["cnt"].sum() for g, r in R.items()}
    for arm in e1.ARMS:
        L.append(f"=== Arm {arm} ===")
        for g, r in R.items():
            u = r["U"][arm]
            T, X, K = u["T"], u["res"]["U"], u["K"]["U"]
            NT = T * r["cnt"]
            wt = T.sum(0)

            def point(c):
                """U and best simple search restricted to drives c."""
                den = (wt * r["cnt"])[c].sum()
                um = X[:, c].sum() / den
                ur = 8 + (K * NT[:, c].sum(1)).sum() / den
                sm, sr = r["SM"][:, c] @ wt[c] / den, r["SR"][:, c] @ wt[c] / den
                return um, ur, sm, sr

            c = np.flatnonzero(wt > 0)
            um, ur, sm, sr = point(c)
            i = best(sm, sr, um)
            C, W = e1.boot_draws(SPL, len(c), np.random.default_rng([SEED, e1.TOWERS.index(g), e1.ARMS.index(arm), 7]), BOOT)
            Q = (C @ T[:, c]) * W
            den = Q @ r["cnt"][c]
            bu = ((C @ X[:, c]) * W).sum(1) / den
            br = 8 + ((C * K) @ NT[:, c] * W).sum(1) / den
            bm, bs = (Q @ r["SM"][:, c].T) / den[:, None], (Q @ r["SR"][:, c].T) / den[:, None]
            bsav = np.array([bs[b, best(bm[b], bs[b], bu[b])] - br[b] for b in range(BOOT)])
            lo, hi = np.percentile(bsav, [2.5, 97.5])
            se = e1.ratio_mcse(X.sum(1), NT.sum(1))
            sav[arm, g], val[arm, g] = (sr[i] - ur, lo, hi), (um, 0.02 + 2 * se)
            L.append(f"{g}: U miss {um:.4f} [{np.percentile(bu, 2.5):.4f},{np.percentile(bu, 97.5):.4f}] se {se:.4f} readings {ur:.2f}"
                     f" | best simple {r['names'][i]} miss {sm[i]:.4f} readings {sr[i]:.2f} | SAVING {sr[i] - ur:+.2f} [{lo:+.2f},{hi:+.2f}]"
                     f" | best simple at miss <= 0.02: {r['names'][best(sm, sr, .02)]} {sr[best(sm, sr, .02)]:.2f}")
            o = [h for h in R if h != g]
            ok = np.maximum(allm[o[0]], allm[o[1]])
            j = best(ok, sr, 0.02)
            L.append(f"   deployable simple (chosen on {o}): {r['names'][j]} miss {sm[j]:.4f} readings {sr[j]:.2f}")
            if sr[i] > ur:
                L.append(f"   pay-back of 49 sweeps against best simple: {49 * (64 - ur) / (sr[i] - ur):.0f} requests")
            for m in list(GRIDS)[1:]:
                mm = u["res"][m].sum() / NT.sum()
                mr = len(range(0, 64, GRIDS[m])) + (u["K"][m] * NT.sum(1)).sum() / NT.sum()
                L.append(f"   {m}: miss {mm:.4f} readings {mr:.2f}; best simple at that miss {sr[best(sm, sr, mm)]:.2f}")
            for s in np.unique(r["drives"] // 10_000):
                cs = np.flatnonzero((r["drives"] // 10_000 == s) & (wt > 0))
                a, b_, x, y = point(cs)
                L.append(f"   s{s}: U {a:.4f} / {b_:.2f}; best simple {r['names'][best(x, y, a)]} {y[best(x, y, a)]:.2f}; saving {y[best(x, y, a)] - b_:+.2f}")
            for b in range(3):
                dn = (r["NB"][b] * wt).sum()
                if dn:
                    a = u["ub"][b].sum() / dn
                    x = r["SB"][:, b] @ wt / dn
                    L.append(f"   true SNR bin {('<3', '3-6', '>=6')[b]} dB (share {dn / (wt * r['cnt']).sum():.3f}): U miss {a:.4f}; "
                             f"best simple at that miss {sr[best(x, sr, a)]:.2f} readings; saving {sr[best(x, sr, a)] - ur:+.2f}")
            den0 = (wt * r["cnt"]).sum()
            L.append("   lowest miss at readings, U fixed K / simple: " + ", ".join(
                f"{8 + q}: {r['curve'][arm][q].sum() / den0:.4f}/{sm[sr <= 8 + q + 1e-9].min():.4f}" for q in range(13)))
            rows.append(pd.DataFrame(dict(arm=arm, tower=g, method=r["names"], miss=sm, reads=sr)))
            rows.append(pd.DataFrame(dict(arm=arm, tower=g, method="U", split=np.arange(SPL), miss=X.sum(1) / NT.sum(1), reads=8 + K)))
        L.append("")
    h1 = {g: sav["R", g][0] >= 2 and sav["R", g][1] > 0 for g in R}
    h2 = {g: val["R", g][0] <= val["R", g][1] for g in R}
    h3 = {g: sav["T", g][0] >= 2 for g in R}
    for n, h in (("E8-H1 (gate) saving >= 2 and interval above 0", h1), ("E8-H2 validity", h2), ("E8-H3 saving >= 2 in arm T", h3)):
        L.append(f"{n}: {'PASS' if all(h.values()) else 'FAIL'} " + ", ".join(f"{g} {'ok' if v else 'no'}" for g, v in h.items()))
    L.append(f"\nRuntime {time.time() - t0:.0f} s.")
    pd.concat(rows, ignore_index=True).to_csv(HERE / "results.csv.gz", index=False)
    (HERE / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

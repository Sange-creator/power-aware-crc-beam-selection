"""Week 12: stronger baselines (APS, RAPS, model-free and model-guided beam search) and ablations.

Rules in PROTOCOL.md (written before this code ran). Development sites only.
Run: python3 Week12/baselines.py   [--smoke]
"""
import itertools
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Week6"))
sys.path.insert(0, str(HERE.parent / "Week10"))
import difficulty as w6  # noqa: E402
from calibrate import GROUPS, load, pretrain  # noqa: E402
from strata import mc  # noqa: E402

SMOKE = "--smoke" in sys.argv
ALLOC = [(15, 6, 9), (25, 16, 9), (25, 6, 19)]
FITS = sorted({f for _, f, _ in ALLOC})
SPLITS, SEEDS, SOURCE_DRAWS = (6, 1, 2) if SMOKE else (100, 3, 20)
ALPHA = 0.1
ALPHAS_ABL = (0.05, 0.1, 0.2)
RAPS_GRID = list(itertools.product((0.001, 0.01, 0.1), (1, 5, 10)))
ABL = {"d_fitdist": [0, 1], "d_range": [0, 2], "d_conf": [0, 3, 4]}
GOOD = 10 ** -0.1


def quantile(s, c, a=ALPHA):
    j = int(np.ceil((1 - a) * (c + 1)))
    return np.inf if j > c else float(np.sort(s)[j - 1])


def cum_mass(pred):
    order = np.argsort(-pred, axis=1, kind="stable")
    p = np.take_along_axis(np.maximum(pred, 0) + 1e-12, order, 1)
    return np.cumsum(p / p.sum(1, keepdims=True), axis=1)


def pen(lam, kreg):
    return lam * np.maximum(0, np.arange(1, 65) - kreg)


def set_scores(cum, S, lam=0.0, kreg=64):
    return (cum + pen(lam, kreg)[None])[np.arange(len(S)), S - 1]


def set_sizes(cum, tau, lam=0.0, kreg=64):
    if np.isinf(tau):
        return np.full(len(cum), 64)
    v = cum + pen(lam, kreg)[None] >= tau - 1e-12
    k = v.argmax(1) + 1
    k[~v.any(1)] = 64
    return k


def coarse(P, stride, half):
    idx = np.arange(0, 64, stride)
    out_miss, out_read = [], []
    for p in P:
        b = idx[np.argmax(p[idx])]
        ref = [j for j in range(b - half, b + half + 1) if 0 <= j < 64 and j not in set(idx)]
        meas = np.r_[idx, ref].astype(int)
        best = meas[np.argmax(p[meas])]
        out_miss.append(p[best] < p.max() * GOOD)
        out_read.append(len(meas))
    return np.array(out_miss), np.array(out_read)


def climb(P, pred):
    miss, reads = [], []
    for p, q in zip(P, pred):
        cur = int(np.argmax(q))
        seen = {cur}
        while True:
            nb = [j for j in (cur - 1, cur + 1) if 0 <= j < 64]
            seen.update(nb)
            j = max(nb, key=lambda i: p[i])
            if p[j] > p[cur]:
                cur = j
            else:
                break
        miss.append(p[cur] < p.max() * GOOD)
        reads.append(len(seen))
    return np.array(miss), np.array(reads)


def self_check():
    P = np.full((1, 64), 0.01)
    P[0, 30] = 1.0
    P[0, 29] = 0.5
    P[0, 28] = 0.3
    m, r = coarse(P, 4, 2)
    assert not m[0] and r[0] == 20, (m, r)
    m, r = climb(P, np.eye(64)[[27]])
    assert not m[0], m
    cum = np.cumsum(np.full((2, 64), 1 / 64), 1)
    assert set_sizes(cum, 5 / 64).tolist() == [5, 5]
    assert quantile(np.arange(1, 20), 19, 0.05) == 19 and np.isinf(quantile(np.arange(1, 19), 18, 0.05))


def main():
    w6.self_check()
    self_check()
    t0 = time.time()
    models, betas, raps_par = {}, {}, {}
    for held in GROUPS:
        sources = [i for g, s in GROUPS.items() if g != held for i in s]
        data = {i: load(i) for i in sources}
        for seed in range(SEEDS):
            model, *_ = pretrain(sources, seed)
            models[held, seed] = model
            for r in ("lookup", "transfer"):
                for f in FITS:
                    Xs, Ss, Cs = [], [], []
                    for i, (xy, power, seq) in data.items():
                        for dr in range(SOURCE_DRAWS):
                            pool = w6.one_per_sequence(seq, np.random.default_rng(10_000 * seed + 100 * i + dr))
                            pred = w6.profile(r, model, xy, power, pool[:f], pool, 7 + dr)
                            S, _ = w6.labels(power[pool], pred)
                            Xs.append(w6.features(xy, pool[:f], pool, pred)[f:])
                            Ss.append(S[f:])
                            Cs.append(cum_mass(pred)[f:])
                    X, S, C = np.concatenate(Xs), np.concatenate(Ss), np.concatenate(Cs)
                    y = np.log(S)
                    betas[held, seed, r, f] = {"all": w6.fit_difficulty(X, y)}
                    for name, cols in ABL.items():
                        betas[held, seed, r, f][name] = (cols, w6.fit_difficulty(X[:, cols], y))
                    best = min(RAPS_GRID, key=lambda lk: set_sizes(
                        C, quantile(set_scores(C, S, *lk), len(S)), *lk).mean())
                    raps_par[held, seed, r, f] = best
            print(f"held {held} seed {seed} source ready ({time.time() - t0:.0f} s); "
                  f"RAPS lookup f=6 {raps_par[held, seed, 'lookup', 6]}", flush=True)

    rows = []
    for held, targets in GROUPS.items():
        for t in targets:
            xy, power, seq = load(t)
            for split in range(SPLITS):
                seed = split % SEEDS
                pool = w6.one_per_sequence(seq, np.random.default_rng(1000 * t + split))
                done_coarse = set()
                for r in ("lookup", "transfer"):
                    for f in FITS:
                        pred = w6.profile(r, models[held, seed], xy, power, pool[:f], pool, 100_000 + 1000 * t + split)
                        S, _ = w6.labels(power[pool], pred)
                        X = w6.features(xy, pool[:f], pool, pred)
                        B = betas[held, seed, r, f]
                        d = w6.diff(X, B["all"])
                        C = cum_mass(pred)
                        for budget, ff, c in ALLOC:
                            if ff != f:
                                continue
                            alloc = f"{f}+{c}"
                            cal, test = np.arange(f, f + c), np.arange(f + c, len(pool))
                            res = {}

                            def fixed(a):
                                q = quantile(S[cal], c, a)
                                return np.full(len(test), 64 if np.isinf(q) else int(q))

                            def norm(dd, a):
                                q = quantile(S[cal] / dd[cal], c, a)
                                return (np.full(len(test), 64) if np.isinf(q)
                                        else np.minimum(64, np.ceil(q * dd[test] - 1e-9)).astype(int))

                            res["power_cp"] = fixed(ALPHA)
                            res["norm_cp"] = norm(d, ALPHA)
                            res["aps"] = set_sizes(C[test], quantile(set_scores(C[cal], S[cal]), c))
                            lam, kreg = raps_par[held, seed, r, f]
                            res["raps"] = set_sizes(C[test], quantile(set_scores(C[cal], S[cal], lam, kreg), c), lam, kreg)
                            for name, (cols, b) in ((k, v) for k, v in B.items() if k != "all"):
                                res[name] = norm(w6.diff(X[:, cols], b), ALPHA)
                            for m, kk in res.items():
                                rows.append([held, t, split, budget, alloc, r, m, ALPHA,
                                             float((S[test] > kk).mean()), float(kk.mean()), len(test)])
                            if alloc == "6+19":
                                for a in ALPHAS_ABL:
                                    for m, kk in (("power_cp", fixed(a)), ("norm_cp", norm(d, a))):
                                        rows.append([held, t, split, budget, alloc, r, f"{m}@{a}", a,
                                                     float((S[test] > kk).mean()), float(kk.mean()), len(test)])
                            miss, rd = climb(power[pool[test]], pred[test])
                            rows.append([held, t, split, budget, alloc, r, "climb", np.nan,
                                         float(miss.mean()), float(rd.mean()), len(test)])
                            if alloc not in done_coarse:
                                done_coarse.add(alloc)
                                for name, s, h in (("coarse2", 2, 1), ("coarse4", 4, 2), ("coarse8", 8, 4)):
                                    miss, rd = coarse(power[pool[test]], s, h)
                                    rows.append([held, t, split, budget, alloc, "none", name, np.nan,
                                                 float(miss.mean()), float(rd.mean()), len(test)])
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="group scenario split budget alloc ranker method alpha miss size n".split())
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False)
    text = summarize(df) + f"\nRuntime {time.time() - t0:.0f} s\n"
    if not SMOKE:
        (HERE / "summary.txt").write_text(text)
    print(text)


def summarize(df):
    df = df.assign(w=df.miss * df.n, ws=df["size"] * df.n)
    g = df.groupby(["group", "split", "alloc", "ranker", "method"])[["w", "ws", "n"]].sum().reset_index()
    g = g.assign(miss=g.w / g.n, size=g.ws / g.n)
    out = ["Miss (MC SE) / mean readings per request (= list size for lists). Splits reuse sequences."]
    for (a, r), h in g.groupby(["alloc", "ranker"]):
        out.append(f"\nalloc {a}, ranker {r}")
        for m in sorted(h.method.unique()):
            x = h[h.method == m]
            out.append(f"  {m:16s} | " + " | ".join(
                f"{grp}: {x[x.group == grp].miss.mean():.3f} ({mc(x[x.group == grp].miss)[1]:.3f}) / {x[x.group == grp]['size'].mean():5.1f}"
                for grp in GROUPS if (x.group == grp).any()))

    res = {}
    b15 = g[g.alloc == "6+9"]
    bad = [f"{k}: {mc(v)[0]:.3f}" for k, v in b15[b15.method.isin(["aps", "raps"])].groupby(["group", "ranker", "method"]).miss
           if mc(v)[0] > ALPHA + 2 * mc(v)[1]]
    res["H1 APS/RAPS validity at 6+9"] = "PASS" if not bad else "FAIL " + "; ".join(bad)
    pv = b15.pivot_table(index=["group", "ranker", "split"], columns="method", values="size").reset_index()
    ok, lines = {}, []
    for (grp, r), x in pv[pv.ranker != "none"].groupby(["group", "ranker"]):
        wins = 0
        for other in ("aps", "raps"):
            m_, s_ = mc(x.norm_cp - x[other])
            lines.append(f"  {grp} {r:8s}: size norm_cp - {other} {m_:+.1f} ({s_:.1f}); {x[other].mean():.1f} -> {x.norm_cp.mean():.1f}")
            wins += m_ < -2 * s_
        ok[r] = ok.get(r, 0) + (wins == 2)
    res["H2 ours shorter than APS and RAPS, >=2 groups, both rankers"] = (
        "CONFIRMED" if all(v >= 2 for v in ok.values()) else "NOT CONFIRMED") + f" {ok}\n" + "\n".join(lines)
    c4 = b15[b15.method == "coarse4"].groupby("group").miss
    over = [f"{k}: {mc(v)[0]:.3f} ({mc(v)[1]:.3f})" for k, v in c4]
    n_over = sum(mc(v)[0] > ALPHA + 2 * mc(v)[1] for _, v in c4)
    res["H3 coarse4 (20 readings) misses >10% in >=2 groups"] = ("CONFIRMED" if n_over >= 2 else "NOT CONFIRMED") + " " + "; ".join(over)
    out.append("\nPre-registered hypotheses (development sites)")
    out += [f"{k}: {v}" for k, v in res.items()]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

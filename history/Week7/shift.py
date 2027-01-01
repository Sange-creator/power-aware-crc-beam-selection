"""Week 7: hard-vs-easy miss rates and SCAN-BEST-style weighted source calibration.

Rules in PROTOCOL.md (written before results). Reuses the Week 6 rankers, features and difficulty model.
Run: python3 shift.py   (about 10-15 min on an M1)
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Week6"))
import difficulty as w6  # noqa: E402
from calibrate import GROUPS, load, pretrain  # noqa: E402  (Week3 path added by difficulty)

ALLOC = [(15, 6, 9), (25, 16, 9)]
FITS = sorted({f for _, f, _ in ALLOC})
SPLITS, SEEDS, SOURCE_DRAWS, ALPHA = 100, 3, 20, 0.1
STRATA = ("near", "mid", "far")


def logistic(X, y, l2=1.0, iters=50):
    """L2-penalised logistic regression by Newton steps; X standardised inside. Returns predict function."""
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    b = np.zeros(Z.shape[1])
    pen = l2 * np.eye(Z.shape[1])
    pen[0, 0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-Z @ b))
        g = Z.T @ (p - y) + pen @ b
        H = (Z * (p * (1 - p))[:, None]).T @ Z + pen
        step = np.linalg.solve(H, g)
        b -= step
        if np.abs(step).max() < 1e-8:
            break
    return lambda Xn: 1 / (1 + np.exp(-np.column_stack([np.ones(len(Xn)), (Xn - mu) / sd]) @ b))


def weighted_cutoffs(src_S, src_X, tgt_X, test_X):
    """Weighted split conformal (Tibshirani et al. 2019): per-test cutoff using source scores
    reweighted by p_target/p_source estimated from features (target rows unlabelled)."""
    clf = logistic(np.vstack([src_X, tgt_X]), np.r_[np.zeros(len(src_X)), np.ones(len(tgt_X))])
    odds = lambda X: (lambda p: p / (1 - p))(np.clip(clf(X), 1e-6, 1 - 1e-6)) * len(src_X) / len(tgt_X)  # noqa: E731
    ws, wt = odds(src_X), odds(test_X)
    hist = np.bincount(src_S, weights=ws, minlength=65)[1:]  # weight at score 1..64
    cum = np.cumsum(hist)
    need = (1 - ALPHA) * (ws.sum() + wt)  # test point's weight sits at +infinity
    k = (cum[None, :] >= need[:, None]).argmax(1) + 1
    k[cum[-1] < need] = 64
    return k


def self_check():
    S = np.repeat(np.arange(1, 11), 10)
    X = np.random.default_rng(0).normal(size=(100, 2))
    k = weighted_cutoffs(S, X, X, X[:5])
    assert np.all((k >= 9) & (k <= 10)), k  # equal weights: about the 90% quantile of 1..10


def main():
    w6.self_check()
    self_check()
    t0 = time.time()
    models, betas, src = {}, {}, {}
    for held in GROUPS:
        sources = [i for g, s in GROUPS.items() if g != held for i in s]
        data = {i: load(i) for i in sources}
        for seed in range(SEEDS):
            model, *_ = pretrain(sources, seed)
            models[held, seed] = model
            for r in ("lookup", "transfer"):
                for f in FITS:
                    Xs, Ss, Ws = [], [], []
                    for i, (xy, power, seq) in data.items():
                        for dr in range(SOURCE_DRAWS):
                            pool = w6.one_per_sequence(seq, np.random.default_rng(10_000 * seed + 100 * i + dr))
                            pred = w6.profile(r, model, xy, power, pool[:f], pool, 7 + dr)
                            S, wd = w6.labels(power[pool], pred)
                            Xs.append(w6.features(xy, pool[:f], pool, pred)[f:])
                            Ss.append(S[f:])
                            Ws.append(wd[f:])
                    X, S = np.concatenate(Xs), np.concatenate(Ss)
                    betas[held, seed, r, f] = w6.fit_difficulty(X, np.log(S))
                    j = int(np.ceil((1 - ALPHA) * (len(S) + 1)))
                    src[held, seed, r, f] = (S, X, int(np.sort(S)[j - 1]))
            print(f"held {held} seed {seed} source ready ({time.time() - t0:.0f} s)", flush=True)

    rows = []
    for held, targets in GROUPS.items():
        for t in targets:
            xy, power, seq = load(t)
            for split in range(SPLITS):
                seed = split % SEEDS
                pool = w6.one_per_sequence(seq, np.random.default_rng(1000 * t + split))
                for r in ("lookup", "transfer"):
                    for f in FITS:
                        pred = w6.profile(r, models[held, seed], xy, power, pool[:f], pool, 100_000 + 1000 * t + split)
                        S, _ = w6.labels(power[pool], pred)
                        X = w6.features(xy, pool[:f], pool, pred)
                        d = w6.diff(X, betas[held, seed, r, f])
                        sS, sX, s_cut = src[held, seed, r, f]
                        for budget, ff, c in ALLOC:
                            if ff != f:
                                continue
                            cal, test = np.arange(f, budget), np.arange(budget, len(pool))
                            k = {}
                            q = w6.quantile(S[cal], c)
                            k["power_cp"] = np.full(len(test), 64 if np.isinf(q) else int(q))
                            q = w6.quantile(S[cal] / d[cal], c)
                            k["norm_cp"] = (np.full(len(test), 64) if np.isinf(q)
                                            else np.minimum(64, np.ceil(q * d[test] - 1e-9)).astype(int))
                            k["source_cp"] = np.full(len(test), s_cut)
                            k["weighted_source_cp"] = weighted_cutoffs(sS, sX[:, 1:], X[f:, 1:], X[test, 1:])
                            dist = X[test, 1]
                            edges = np.quantile(dist, [1 / 3, 2 / 3])
                            stratum = np.digitize(dist, edges)
                            for m, kk in k.items():
                                miss = S[test] > kk
                                rows.append([held, t, split, seed, budget, f, c, r, m, "all",
                                             float(miss.mean()), float(kk.mean()), len(test)])
                                for si, name in enumerate(STRATA):
                                    sel = stratum == si
                                    if sel.any():
                                        rows.append([held, t, split, seed, budget, f, c, r, m, name,
                                                     float(miss[sel].mean()), float(kk[sel].mean()), int(sel.sum())])
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="group scenario split seed budget fit cal ranker method stratum miss size n".split())
    df.to_csv(HERE / "results.csv.gz", index=False)
    text = summarize(df) + f"\nRuntime {time.time() - t0:.0f} s\n"
    (HERE / "summary.txt").write_text(text)
    print(text)


def mc(v):
    v = np.asarray(v, float)
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


def summarize(df):
    g = df.groupby(["group", "split", "budget", "fit", "ranker", "method", "stratum"])[["miss", "size"]].mean().reset_index()
    out = ["Miss rate and mean list size by group and stratum (MC SE over splits; splits reuse sequences)"]
    for (b, f, r, m), h in g.groupby(["budget", "fit", "ranker", "method"]):
        for st in ("all",) + STRATA:
            x = h[h.stratum == st]
            cells = [f"{grp}: miss {x[x.group == grp].miss.mean():.3f} ({mc(x[x.group == grp].miss)[1]:.3f}) "
                     f"size {x[x.group == grp]['size'].mean():5.1f}" for grp in GROUPS]
            out.append(f"B={b} {f}+{b - f} {r:8s} {m:18s} {st:4s} | " + " | ".join(cells))

    res = {}
    a = g[g.stratum == "all"]
    viol = [k for k, v in a[a.method.isin(["power_cp", "norm_cp"])].groupby(["group", "budget", "ranker", "method"]).miss
            if mc(v)[0] > ALPHA + 2 * mc(v)[1]]
    res["H1 validity of power_cp and norm_cp"] = "PASS" if not viol else f"FAIL {viol}"
    far = g[g.stratum == "far"]
    pf = far[far.method == "power_cp"].groupby(["group", "budget", "ranker"]).miss
    bad = [k for k, v in pf if mc(v)[0] > ALPHA + 2 * mc(v)[1]]
    res["H2a power_cp far-tercile miss above target in >=1 group"] = ("CONFIRMED " + str(bad)) if bad else "NOT CONFIRMED"
    p = far.pivot_table(index=["group", "budget", "ranker", "split"], columns="method", values="miss")
    lines, ok = [], {}
    for (grp, b, r), h in p.groupby(level=["group", "budget", "ranker"]):
        m_, s_ = mc(h["norm_cp"] - h["power_cp"])
        lines.append(f"  {grp} B={b} {r:8s}: far-tercile miss norm_cp - power_cp {m_:+.3f} ({s_:.3f}); "
                     f"power_cp {h['power_cp'].mean():.3f}, norm_cp {h['norm_cp'].mean():.3f}")
        if b == 15:
            ok.setdefault(r, 0)
            ok[r] += m_ < -2 * s_
    res["H2b norm_cp lowers far-tercile miss at 6+9 in >=2 groups, both rankers"] = (
        ("CONFIRMED" if all(v >= 2 for v in ok.values()) else "NOT CONFIRMED") + f" {ok}\n" + "\n".join(lines))
    wv = a[a.method == "weighted_source_cp"].groupby(["group", "budget", "ranker"]).miss
    brk = [k for k, v in wv if mc(v)[0] > ALPHA + 2 * mc(v)[1]]
    res["H3 weighted source cutoff misses the target in >=1 group"] = ("CONFIRMED " + str(brk)) if brk else "NOT CONFIRMED"
    out.append("\nPre-registered hypotheses")
    out += [f"{k}: {v}" for k, v in res.items()]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

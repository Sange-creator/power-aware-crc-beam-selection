"""Week 6: difficulty-aware conformal list lengths. Rules in PROTOCOL.md (written before results).

Difficulty d(x) is learned on source sites only; the target cutoff uses target calibration
sweeps only, so the split-conformal guarantee at the target is unchanged.
Run: python3 difficulty.py   (about 20-30 min on an M1)
"""
import copy
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Week3"))
from calibrate import (CANDS, GROUPS, bearing, cand_table, load, predict,  # noqa: E402
                       pretrain, train, unit)

torch.set_num_threads(1)
ALLOC = {15: [(3, 12), (5, 10), (6, 9)], 25: [(6, 19), (16, 9)]}
FITS = sorted({f for a in ALLOC.values() for f, _ in a})
SPLITS, SEEDS, SOURCE_DRAWS, ALPHA = 100, 3, 20, 0.1
METHODS = ("power_cp", "norm_cp", "window_cp", "norm_window_cp")


def one_per_sequence(seq, rng):
    return rng.permutation([rng.choice(np.flatnonzero(seq == v)) for v in np.unique(seq)])


def profile(ranker, model, xy, power, fit, units, tseed):
    """Predicted 64-beam profile for `units` from the fit sweeps (higher = more likely best)."""
    if ranker == "lookup":
        d = np.linalg.norm(xy[units, None] - xy[fit][None], axis=2)
        return (1 / (1 + d**2)) @ unit(power[fit])
    c = int(cand_table(model, xy[fit], power[fit]).mean(0).argmin())
    torch.manual_seed(tseed)
    m = copy.deepcopy(model)
    train(m, bearing(xy[fit], CANDS[c]), unit(power[fit]), 600, 1e-2, last_only=True)
    return 1 / (1 + np.exp(-predict(m, bearing(xy[units], CANDS[c]))))


def labels(power, pred):
    """Power-aware rank score S (1..64) and window half-width w (0..63) around the top predicted beam."""
    order = np.argsort(-pred, axis=1, kind="stable")
    good = power >= power.max(1, keepdims=True) * 10 ** -0.1
    S = np.take_along_axis(good, order, 1).argmax(1) + 1
    top = order[:, 0]
    dist = np.abs(np.arange(64)[None] - top[:, None]).astype(float)
    w = np.where(good, dist, np.inf).min(1).astype(int)
    return S, w


def features(xy, fit, units, pred):
    near = np.linalg.norm(xy[units, None] - xy[fit][None], axis=2).min(1)
    rng_m = np.linalg.norm(xy[units], axis=1)
    p = np.sort(np.maximum(pred, 1e-12), axis=1)[:, ::-1]
    gap = 10 * np.log10(p[:, 0] / p[:, 1])
    q = p / p.sum(1, keepdims=True)
    ent = -(q * np.log(q)).sum(1) / np.log(64)
    return np.column_stack([np.ones(len(units)), np.log1p(near), np.log(rng_m + 1), gap, ent])


def fit_difficulty(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def diff(X, beta):
    return np.maximum(1.0, np.exp(X @ beta))


def quantile(s, c):
    j = int(np.ceil((1 - ALPHA) * (c + 1)))
    return np.inf if j > c else float(np.sort(s)[j - 1])


def lists(S, w, d_top, d_win, cal, test):
    """Per-method (miss, mean size) on test units, calibrated on cal units only."""
    out = {}
    q = quantile(S[cal], len(cal))
    k = np.full(len(test), 64 if np.isinf(q) else int(q))
    out["power_cp"] = (S[test] > k, k)
    q = quantile(S[cal] / d_top[cal], len(cal))
    k = np.full(len(test), 64) if np.isinf(q) else np.minimum(64, np.ceil(q * d_top[test] - 1e-9)).astype(int)
    out["norm_cp"] = (S[test] > k, k)
    q = quantile(w[cal], len(cal))
    h = np.full(len(test), 63) if np.isinf(q) else np.full(len(test), int(q))
    out["window_cp"] = (w[test] > h, np.minimum(64, 2 * h + 1))
    q = quantile((w[cal] + 1) / d_win[cal], len(cal))
    h = np.full(len(test), 63) if np.isinf(q) else np.maximum(0, np.ceil(q * d_win[test] - 1e-9).astype(int) - 1)
    out["norm_window_cp"] = (w[test] > h, np.minimum(64, 2 * h + 1))
    return out


def self_check():
    P = np.array([[1.0, 5.0, 4.9, 1.0], [3.0, 1.0, 1.0, 2.9]])
    pred = np.array([[0.1, 0.2, 0.9, 0.0], [0.0, 0.1, 0.2, 0.9]])
    S, w = labels(np.pad(P, ((0, 0), (0, 60)), constant_values=0.5), np.pad(pred, ((0, 0), (0, 60))))
    assert list(S) == [1, 1] and list(w) == [0, 0], (S, w)
    assert quantile(np.arange(1, 10), 9) == 9 and np.isinf(quantile(np.arange(1, 9), 8))


def main():
    self_check()
    t0 = time.time()
    models, betas, log = {}, {}, []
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
                            pool = one_per_sequence(seq, np.random.default_rng(10_000 * seed + 100 * i + dr))
                            pred = profile(r, model, xy, power, pool[:f], pool, 7 + dr)
                            S, w = labels(power[pool], pred)
                            Xs.append(features(xy, pool[:f], pool, pred)[f:])
                            Ss.append(S[f:])
                            Ws.append(w[f:])
                    X = np.concatenate(Xs)
                    betas[held, seed, r, f] = (fit_difficulty(X, np.log(np.concatenate(Ss))),
                                               fit_difficulty(X, np.log1p(np.concatenate(Ws))))
            log.append(f"held {held} seed {seed}: difficulty fitted ({time.time() - t0:.0f} s); "
                       f"e.g. lookup f=6 top-k beta {np.round(betas[held, seed, 'lookup', 6][0], 3).tolist()}")
            print(log[-1], flush=True)

    rows = []
    for held, targets in GROUPS.items():
        for t in targets:
            xy, power, seq = load(t)
            for split in range(SPLITS):
                seed = split % SEEDS
                pool = one_per_sequence(seq, np.random.default_rng(1000 * t + split))
                for r in ("lookup", "transfer"):
                    for f in FITS:
                        pred = profile(r, models[held, seed], xy, power, pool[:f], pool, 100_000 + 1000 * t + split)
                        S, w = labels(power[pool], pred)
                        X = features(xy, pool[:f], pool, pred)
                        bt, bw = betas[held, seed, r, f]
                        dt, dw = diff(X, bt), diff(X, bw)
                        for budget, allocs in ALLOC.items():
                            for ff, c in allocs:
                                if ff != f:
                                    continue
                                cal, test = np.arange(f, budget), np.arange(budget, len(pool))
                                for m, (miss, k) in lists(S, w, dt, dw, cal, test).items():
                                    rows.append([held, t, split, seed, budget, f, c, r, m,
                                                 float(miss.mean()), float(k.mean()), float(np.median(k))])
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="group scenario split seed budget fit cal ranker method miss size median_size".split())
    df.to_csv(HERE / "results.csv.gz", index=False)
    text = "\n".join(log) + "\n\n" + summarize(df, betas) + f"\nRuntime {time.time() - t0:.0f} s\n"
    (HERE / "summary.txt").write_text(text)
    print(text)


def mc(v):
    v = np.asarray(v, float)
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


def summarize(df, betas):
    out = ["Miss rate and mean list size by group (MC SE over splits; splits reuse sequences)"]
    g = df.groupby(["group", "split", "budget", "fit", "cal", "ranker", "method"])[["miss", "size"]].mean().reset_index()
    for (b, f, c, r, m), h in g.groupby(["budget", "fit", "cal", "ranker", "method"]):
        cells = []
        for grp in GROUPS:
            x = h[h.group == grp]
            cells.append(f"{grp}: miss {x.miss.mean():.3f} ({mc(x.miss)[1]:.3f}) size {x['size'].mean():5.1f}")
        out.append(f"B={b} {f}+{c} {r:8s} {m:14s} | " + " | ".join(cells))

    res = {}
    viol = [k for k, v in g.groupby(["group", "budget", "fit", "ranker", "method"]).miss
            if mc(v)[0] > ALPHA + 2 * mc(v)[1]]
    res["H1 validity (all methods, miss <= 0.10 + 2 SE)"] = "PASS" if not viol else f"FAIL {viol}"
    p = g.pivot_table(index=["group", "budget", "fit", "ranker", "split"], columns="method", values="size")
    for m, name in (("norm_cp", "H2 primary"), ("window_cp", "H3 window"), ("norm_window_cp", "H3 norm_window")):
        lines, ok = [], {}
        for (grp, b, f, r), h in p.groupby(level=["group", "budget", "fit", "ranker"]):
            mean, se = mc(h[m] - h["power_cp"])
            lines.append(f"  {grp} B={b} {f}+{b - f} {r:8s}: {m} - power_cp size {mean:+.1f} ({se:.1f})")
            if b == 15 and f == 6:
                ok.setdefault(r, 0)
                ok[r] += mean < -2 * se
        verdict = "CONFIRMED" if all(v >= 2 for v in ok.values()) else "NOT CONFIRMED"
        res[f"{name}: {m} shorter than power_cp at 6+9 in >=2 groups, both rankers"] = f"{verdict} {ok}\n" + "\n".join(lines)
    out.append("\nPre-registered hypotheses")
    out += [f"{k}: {v}" for k, v in res.items()]
    names = ["intercept", "log1p(dist to nearest fit sweep)", "log range", "top1/top2 dB", "entropy"]
    out.append("\nH4 exploratory: mean difficulty coefficients (top-k model), by ranker and fit size")
    for r in ("lookup", "transfer"):
        for f in FITS:
            b = np.mean([v[0] for k, v in betas.items() if k[2] == r and k[3] == f], 0)
            out.append(f"  {r:8s} f={f:2d}: " + ", ".join(f"{n} {x:+.3f}" for n, x in zip(names, b)))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

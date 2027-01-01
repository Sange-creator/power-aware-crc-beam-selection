"""Week 10: miss rates on request groups that the difficulty model does not use.

Rules in PROTOCOL.md (written before this code ran). Development sites only. Reuses Week 6 rankers,
features and difficulty fit, with the same seeds as Week 7.
Run: python3 Week10/strata.py   [--smoke]
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Week6"))
import difficulty as w6  # noqa: E402
from calibrate import GROUPS, load, pretrain  # noqa: E402

SMOKE = "--smoke" in sys.argv
ALLOC = [(15, 6, 9), (25, 16, 9)]
FITS = sorted({f for _, f, _ in ALLOC})
SPLITS, SEEDS, SOURCE_DRAWS, ALPHA = (6, 1, 2, 0.1) if SMOKE else (100, 3, 20, 0.1)
DAY = {1: "day", 2: "night", 3: "day", 4: "night", 7: "day"}
MAIN = ("signal", "angle", "light")
REF = ("range", "fitdist")
LEVELS = ("low", "mid", "high")


def tercile(v):
    return np.digitize(v, np.quantile(v, [1 / 3, 2 / 3]))


def strata(t, xy, power, units, X):
    """Stratum labels for test units. signal: strongest-beam power (dB); angle: |bearing - median|."""
    sig = 10 * np.log10(np.maximum(power[units].max(1), 1e-12))
    b = np.arctan2(xy[units, 1], xy[units, 0])
    off = np.abs(np.angle(np.exp(1j * (b - np.angle(np.exp(1j * b).mean())))))
    return {"signal": tercile(sig), "angle": tercile(off), "range": tercile(X[:, 2]), "fitdist": tercile(X[:, 1]),
            "light": np.full(len(units), 0 if DAY[t] == "day" else 1)}


def self_check():
    v = np.arange(9.0)
    assert list(tercile(v)) == [0, 0, 0, 1, 1, 1, 2, 2, 2]


def main():
    w6.self_check()
    self_check()
    t0 = time.time()
    models, betas = {}, {}
    for held in GROUPS:
        sources = [i for g, s in GROUPS.items() if g != held for i in s]
        data = {i: load(i) for i in sources}
        for seed in range(SEEDS):
            model, *_ = pretrain(sources, seed)
            models[held, seed] = model
            for r in ("lookup", "transfer"):
                for f in FITS:
                    Xs, Ss = [], []
                    for i, (xy, power, seq) in data.items():
                        for dr in range(SOURCE_DRAWS):
                            pool = w6.one_per_sequence(seq, np.random.default_rng(10_000 * seed + 100 * i + dr))
                            pred = w6.profile(r, model, xy, power, pool[:f], pool, 7 + dr)
                            S, _ = w6.labels(power[pool], pred)
                            Xs.append(w6.features(xy, pool[:f], pool, pred)[f:])
                            Ss.append(S[f:])
                    betas[held, seed, r, f] = w6.fit_difficulty(np.concatenate(Xs), np.log(np.concatenate(Ss)))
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
                            st = strata(t, xy, power, pool[test], X[test])
                            for m, kk in k.items():
                                miss = S[test] > kk
                                rows.append([held, t, split, budget, r, m, "all", "all",
                                             float(miss.mean()), float(kk.mean()), len(test)])
                                for fam, lab in st.items():
                                    for lv in np.unique(lab):
                                        sel = lab == lv
                                        name = ("day", "night")[lv] if fam == "light" else LEVELS[lv]
                                        rows.append([held, t, split, budget, r, m, fam, name,
                                                     float(miss[sel].mean()), float(kk[sel].mean()), int(sel.sum())])
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="group scenario split budget ranker method family level miss size n".split())
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False)
    text = summarize(df) + f"\nRuntime {time.time() - t0:.0f} s\n"
    if not SMOKE:
        (HERE / "summary.txt").write_text(text)
    print(text)


def mc(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


def per_split(df):
    """Miss per group x split x budget x ranker x method x family x level, pooled over the group's scenarios
    weighted by test count (light: each scenario is one level)."""
    df = df.assign(w=df.miss * df.n)
    g = df.groupby(["group", "split", "budget", "ranker", "method", "family", "level"])[["w", "n", "size"]].agg(
        {"w": "sum", "n": "sum", "size": "mean"}).reset_index()
    return g.assign(miss=g.w / g.n)


def summarize(df):
    g = per_split(df)
    out = ["Miss (MC SE) and mean list size by stratum; splits reuse sequences. Reference families use d(x) features."]
    for (b, r), h in g.groupby(["budget", "ranker"]):
        out.append(f"\nbudget {b}, ranker {r}")
        for fam in ("all",) + MAIN + REF:
            for lv in h[h.family == fam].level.unique():
                cells = []
                for grp in GROUPS:
                    x = h[(h.group == grp) & (h.family == fam) & (h.level == lv)]
                    if len(x) == 0:
                        continue
                    pc, nc = x[x.method == "power_cp"], x[x.method == "norm_cp"]
                    cells.append(f"{grp}: fixed {pc.miss.mean():.3f} ours {nc.miss.mean():.3f} "
                                 f"(size {pc['size'].mean():4.1f}/{nc['size'].mean():4.1f})")
                out.append(f"  {fam:8s} {lv:6s} | " + " | ".join(cells))

    res = {}
    pv = g.pivot_table(index=["group", "budget", "ranker", "split", "family", "level"], columns="method",
                       values="miss").reset_index()
    main = pv[pv.family.isin(MAIN)]
    # H1
    h1 = {}
    for (grp, r, fam, lv), x in main[main.budget == 15].groupby(["group", "ranker", "family", "level"]):
        m_, s_ = mc(x.power_cp)
        if m_ > ALPHA + 2 * s_:
            h1.setdefault(r, set()).add(grp)
            res.setdefault("H1 detail", []).append(f"{grp} {r} {fam}/{lv}: fixed miss {m_:.3f} ({s_:.3f})")
    res["H1 fixed length over target on an independent stratum in >=2 groups"] = (
        "CONFIRMED" if any(len(v) >= 2 for v in h1.values()) else "NOT CONFIRMED") + f" {dict((k, sorted(v)) for k, v in h1.items())}"
    # H2
    ok2, lines2 = {}, []
    low = main[(main.budget == 15) & (main.family == "signal") & (main.level == "low")]
    for (grp, r), x in low.groupby(["group", "ranker"]):
        m_, s_ = mc(x.norm_cp - x.power_cp)
        lines2.append(f"  {grp} {r:8s}: low-signal miss ours - fixed {m_:+.3f} ({s_:.3f}); fixed {x.power_cp.mean():.3f}, ours {x.norm_cp.mean():.3f}")
        ok2[r] = ok2.get(r, 0) + (m_ < -2 * s_)
    res["H2 lower miss on weak-signal tercile, >=2 groups, both rankers"] = (
        "CONFIRMED" if ok2 and all(v >= 2 for v in ok2.values()) else "NOT CONFIRMED") + f" {ok2}\n" + "\n".join(lines2)
    # H3
    ok3, lines3 = {}, []
    w = main[main.budget == 15].groupby(["group", "ranker", "split"])[["power_cp", "norm_cp"]].max().reset_index()
    for (grp, r), x in w.groupby(["group", "ranker"]):
        m_, s_ = mc(x.norm_cp - x.power_cp)
        lines3.append(f"  {grp} {r:8s}: worst-stratum miss ours - fixed {m_:+.3f} ({s_:.3f}); fixed {x.power_cp.mean():.3f}, ours {x.norm_cp.mean():.3f}")
        ok3[r] = ok3.get(r, 0) + (m_ < -2 * s_)
    res["H3 lower worst-stratum miss, >=2 groups, both rankers"] = (
        "CONFIRMED" if ok3 and all(v >= 2 for v in ok3.values()) else "NOT CONFIRMED") + f" {ok3}\n" + "\n".join(lines3)
    # H4
    harm = []
    for (grp, b, r, fam, lv), x in main.groupby(["group", "budget", "ranker", "family", "level"]):
        m_, s_ = mc(x.norm_cp - x.power_cp)
        if m_ > 2 * s_:
            harm.append(f"{grp} B={b} {r} {fam}/{lv}: +{m_:.3f} ({s_:.3f})")
    res["H4 no independent stratum harmed"] = "PASS" if not harm else "FAIL " + "; ".join(harm)
    out.append("\nPre-registered hypotheses (development sites)")
    for k, v in res.items():
        out += [f"{k}:"] + ([f"  {x}" for x in v] if isinstance(v, list) else [f"  {v}"])
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

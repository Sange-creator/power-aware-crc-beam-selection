"""Week 11: per-group (Mondrian) calibration by distance from the tower. Rules in PROTOCOL.md.

Development sites only. Reuses Week 6 rankers/features/difficulty and Week 10 evaluation groups.
Run: python3 Week11/mondrian.py   [--smoke]
"""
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
from strata import DAY, mc, tercile  # noqa: E402

SMOKE = "--smoke" in sys.argv
ALLOC = [(15, 6, 9), (25, 16, 9), (25, 6, 19)]
FITS = sorted({f for _, f, _ in ALLOC})
SPLITS, SEEDS, SOURCE_DRAWS, ALPHA = (6, 1, 2, 0.1) if SMOKE else (100, 3, 20, 0.1)
METHODS = ("power_cp", "norm_cp", "mondrian", "mondrian_norm")
FAMILIES = ("rangeh", "signal", "angle", "light")


def cutoff(score_cal, c):
    return w6.quantile(score_cal, c)


def lists(S, d, near, cal, test):
    k = {}
    q = cutoff(S[cal], len(cal))
    k["power_cp"] = np.full(len(test), 64 if np.isinf(q) else int(q))
    q = cutoff(S[cal] / d[cal], len(cal))
    k["norm_cp"] = np.full(len(test), 64) if np.isinf(q) else np.minimum(64, np.ceil(q * d[test] - 1e-9)).astype(int)
    for name, norm in (("mondrian", False), ("mondrian_norm", True)):
        kk = np.full(len(test), 64)
        for g in (True, False):
            cg, tg = cal[near[cal] == g], near[test] == g
            if len(cg) == 0 or not tg.any():
                continue
            s = S[cg] / d[cg] if norm else S[cg].astype(float)
            q = cutoff(s, len(cg))
            if np.isinf(q):
                continue
            kk[tg] = np.minimum(64, np.ceil(q * d[test][tg] - 1e-9)).astype(int) if norm else int(q)
        k[name] = kk
    return k


def self_check():
    S = np.r_[np.arange(1, 11), np.arange(21, 31)]
    near = np.r_[np.ones(10, bool), np.zeros(10, bool)]
    k = lists(S, np.ones(20), near, np.arange(20), np.array([0, 15]))
    assert k["mondrian"].tolist() == [10, 30] and k["power_cp"].tolist() == [29, 29], k
    k = lists(S, np.ones(20), near, np.arange(8), np.array([0, 15]))
    assert k["mondrian"].tolist() == [64, 64]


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
                rng_m = np.linalg.norm(xy[pool], axis=1)
                near = rng_m <= np.median(rng_m)  # positions only
                for r in ("lookup", "transfer"):
                    for f in FITS:
                        pred = w6.profile(r, models[held, seed], xy, power, pool[:f], pool, 100_000 + 1000 * t + split)
                        S, _ = w6.labels(power[pool], pred)
                        X = w6.features(xy, pool[:f], pool, pred)
                        d = w6.diff(X, betas[held, seed, r, f])
                        for budget, ff, c in ALLOC:
                            if ff != f:
                                continue
                            cal, test = np.arange(f, f + c), np.arange(f + c, len(pool))
                            k = lists(S, d, near, cal, test)
                            u = pool[test]
                            sig = 10 * np.log10(np.maximum(power[u].max(1), 1e-12))
                            b = np.arctan2(xy[u, 1], xy[u, 0])
                            off = np.abs(np.angle(np.exp(1j * (b - np.angle(np.exp(1j * b).mean())))))
                            st = {"rangeh": (~near[test]).astype(int), "signal": tercile(sig), "angle": tercile(off),
                                  "light": np.full(len(test), 0 if DAY[t] == "day" else 1)}
                            names = {"rangeh": ("near", "far"), "signal": ("low", "mid", "high"),
                                     "angle": ("low", "mid", "high"), "light": ("day", "night")}
                            alloc = f"{f}+{c}"
                            for m, kk in k.items():
                                miss = S[test] > kk
                                rows.append([held, t, split, budget, alloc, r, m, "all", "all",
                                             float(miss.mean()), float(kk.mean()), len(test)])
                                for fam, lab in st.items():
                                    for lv in np.unique(lab):
                                        sel = lab == lv
                                        rows.append([held, t, split, budget, alloc, r, m, fam, names[fam][lv],
                                                     float(miss[sel].mean()), float(kk[sel].mean()), int(sel.sum())])
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="group scenario split budget alloc ranker method family level miss size n".split())
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False)
    text = summarize(df) + f"\nRuntime {time.time() - t0:.0f} s\n"
    if not SMOKE:
        (HERE / "summary.txt").write_text(text)
    print(text)


def summarize(df):
    df = df.assign(w=df.miss * df.n, ws=df["size"] * df.n)
    g = df.groupby(["group", "split", "alloc", "ranker", "method", "family", "level"])[["w", "ws", "n"]].sum().reset_index()
    g = g.assign(miss=g.w / g.n, size=g.ws / g.n)
    out = ["Miss / mean list size (MC SE over splits; splits reuse sequences)."]
    for (a, r), h in g.groupby(["alloc", "ranker"]):
        out.append(f"\nalloc {a}, ranker {r}")
        for fam in ("all",) + FAMILIES:
            for lv in sorted(h[h.family == fam].level.unique()):
                cells = []
                for grp in GROUPS:
                    x = h[(h.group == grp) & (h.family == fam) & (h.level == lv)]
                    if len(x):
                        cells.append(f"{grp}: " + " ".join(f"{m[:6]}{'_n' if m.endswith('norm') else ''} "
                                                            f"{x[x.method == m].miss.mean():.3f}/{x[x.method == m]['size'].mean():4.1f}"
                                                            for m in METHODS))
                out.append(f"  {fam:7s} {lv:5s} | " + " | ".join(cells))
    worst = g[g.family.isin(FAMILIES)].groupby(["group", "split", "alloc", "ranker", "method"]).miss.max().reset_index()
    out.append("\nWorst-group miss (max over near/far, signal, angle, light), mean over splits")
    for (a, r), h in worst.groupby(["alloc", "ranker"]):
        out.append(f"  {a:5s} {r:8s} | " + " | ".join(
            f"{grp}: " + " ".join(f"{m}={h[(h.group == grp) & (h.method == m)].miss.mean():.3f}" for m in METHODS)
            for grp in GROUPS))

    res = {}
    rh = g[(g.family == "rangeh") & (g.alloc == "6+19") & g.method.isin(["mondrian", "mondrian_norm"])]
    bad = [f"{k}: {mc(v)[0]:.3f}" for k, v in rh.groupby(["group", "ranker", "method", "level"]).miss
           if mc(v)[0] > ALPHA + 2 * mc(v)[1]]
    res["H1 group validity at 6+19"] = "PASS" if not bad else "FAIL " + "; ".join(bad)
    ok2, lines = {}, []
    for (grp, r), _ in worst.groupby(["group", "ranker"]):
        a = worst[(worst.group == grp) & (worst.ranker == r) & (worst.alloc == "6+19") & (worst.method == "mondrian_norm")].set_index("split").miss
        b = worst[(worst.group == grp) & (worst.ranker == r) & (worst.alloc == "16+9") & (worst.method == "norm_cp")].set_index("split").miss
        m_, s_ = mc((a - b).dropna())
        lines.append(f"  {grp} {r:8s}: worst mondrian_norm(6+19) - norm_cp(16+9) {m_:+.3f} ({s_:.3f}); {b.mean():.3f} -> {a.mean():.3f}")
        ok2[r] = ok2.get(r, 0) + (m_ < -2 * s_)
    res["H2 lower worst-group miss, >=2 groups, both rankers"] = (
        "CONFIRMED" if all(v >= 2 for v in ok2.values()) else "NOT CONFIRMED") + f" {ok2}\n" + "\n".join(lines)
    al = g[g.family == "all"]
    ok3, lines = {}, []
    for (grp, r), _ in al.groupby(["group", "ranker"]):
        a = al[(al.group == grp) & (al.ranker == r) & (al.alloc == "6+19") & (al.method == "mondrian_norm")]["size"].mean()
        b = al[(al.group == grp) & (al.ranker == r) & (al.alloc == "16+9") & (al.method == "power_cp")]["size"].mean()
        lines.append(f"  {grp} {r:8s}: size mondrian_norm(6+19) {a:.1f} vs power_cp(16+9) {b:.1f}")
        ok3[r] = ok3.get(r, 0) + (a <= b)
    res["H3 no longer than power_cp(16+9), >=2 groups, both rankers"] = (
        "CONFIRMED" if all(v >= 2 for v in ok3.values()) else "NOT CONFIRMED") + f" {ok3}\n" + "\n".join(lines)
    out.append("\nPre-registered hypotheses (development sites)")
    out += [f"{k}: {v}" for k, v in res.items()]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

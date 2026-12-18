"""Week 5: split a fixed sweep budget between ranking (fit) and list-length calibration.

Rules are in PROTOCOL.md (written before results). Development scenarios only.
Run: python3 budget.py   (about 20-40 min on an M1)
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
ALLOC = {15: [(3, 12), (5, 10), (6, 9)], 25: [(3, 22), (6, 19), (10, 15), (16, 9)]}
FITS = sorted({f for a in ALLOC.values() for f, _ in a})
SPLITS = 100
SEEDS = 3
SOURCE_DRAWS = 20
ALPHA = 0.1
H = (10, 100, 1000)


def scores(power, order):
    """First rank (1-based) within 1 dB of the best, and first rank holding the best."""
    ranked = np.take_along_axis(power, order, 1)
    db = 10 * np.log10(power.max(1, keepdims=True) / ranked)
    return (db <= 1).argmax(1) + 1, (db <= 0).argmax(1) + 1


def cutoff(s):
    n = len(s)
    j = int(np.ceil((1 - ALPHA) * (n + 1)))
    return 64 if j > n else int(np.sort(s)[j - 1])


def rank_lookup(xy, power, fit, units):
    d = np.linalg.norm(xy[units, None] - xy[fit][None], axis=2)
    return np.argsort(-((1 / (1 + d**2)) @ unit(power[fit])), axis=1, kind="stable")


def rank_transfer(model, xy, power, fit, units, torch_seed):
    c = int(cand_table(model, xy[fit], power[fit]).mean(0).argmin())
    torch.manual_seed(torch_seed)
    m = copy.deepcopy(model)
    train(m, bearing(xy[fit], CANDS[c]), unit(power[fit]), 600, 1e-2, last_only=True)
    return np.argsort(-predict(m, bearing(xy[units], CANDS[c])), axis=1, kind="stable")


def one_per_sequence(seq, rng):
    return rng.permutation([rng.choice(np.flatnonzero(seq == v)) for v in np.unique(seq)])


def ranked_scores(ranker, model, xy, power, pool, f, tseed):
    fit, units = pool[:f], pool
    order = (rank_lookup(xy, power, fit, units) if ranker == "lookup"
             else rank_transfer(model, xy, power, fit, units, tseed))
    return scores(power[units], order)


def source_cutoffs(sources, model, seed):
    """Power-aware cutoff from source scenarios only, per ranker and fit size."""
    out = {}
    data = {i: load(i) for i in sources}
    for ranker in ("lookup", "transfer"):
        for f in FITS:
            pooled = []
            for i, (xy, power, seq) in data.items():
                for d in range(SOURCE_DRAWS):
                    rng = np.random.default_rng(10_000 * seed + 100 * i + d)
                    pool = one_per_sequence(seq, rng)
                    sp, _ = ranked_scores(ranker, model, xy, power, pool, f, 7 + d)
                    pooled.append(sp[f:])
            out[ranker, f] = cutoff(np.concatenate(pooled))
    return out


def main():
    t0 = time.time()
    log = []
    models, src_cut = {}, {}
    for held in GROUPS:
        sources = [i for g, s in GROUPS.items() if g != held for i in s]
        for seed in range(SEEDS):
            model, _, frame, fit_db = pretrain(sources, seed)
            models[held, seed] = model
            src_cut[held, seed] = source_cutoffs(sources, model, seed)
            log.append(f"held {held} seed {seed} sources {sources} source cutoffs {src_cut[held, seed]} "
                       f"({time.time() - t0:.0f} s)")
            print(log[-1], flush=True)

    rows = []
    for held, targets in GROUPS.items():
        for t in targets:
            xy, power, seq = load(t)
            for split in range(SPLITS):
                seed = split % SEEDS
                rng = np.random.default_rng(1000 * t + split)
                pool = one_per_sequence(seq, rng)
                sc = {(r, f): ranked_scores(r, models[held, seed], xy, power, pool, f, 100_000 + 1000 * t + split)
                      for r in ("lookup", "transfer") for f in FITS}
                for budget, allocs in ALLOC.items():
                    test = slice(budget, None)
                    for f, c in allocs:
                        for r in ("lookup", "transfer"):
                            sp, se = sc[r, f]
                            ks = {"power_cp": cutoff(sp[f:budget]), "exact_cp": cutoff(se[f:budget]),
                                  "source_cp": src_cut[held, seed][r, f], "fixed8": 8, "full64": 64}
                            for rule, k in ks.items():
                                sweeps = f if rule == "source_cp" else budget
                                rows.append([held, t, split, seed, budget, f, c, r, rule, k,
                                             float((sp[test] > k).mean()), len(sp[test]), 64 * sweeps])
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="group scenario split seed budget fit cal ranker rule k failure n_test "
                                    "sweep_readings".split())
    df.to_csv(HERE / "results.csv.gz", index=False)
    text = summarize(df) + f"\nRuntime {time.time() - t0:.0f} s\n"
    (HERE / "summary.txt").write_text("\n".join(log) + "\n\n" + text)
    print(text)


def mc(per_split):
    v = np.asarray(per_split, float)
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


def summarize(df):
    out = []
    # group-level value per split = mean over the group's scenarios
    g = df.groupby(["group", "split", "budget", "fit", "cal", "ranker", "rule"])[["failure", "k"]].mean()
    tab = g.groupby(level=["budget", "fit", "cal", "ranker", "rule", "group"]).agg(["mean", "sem"])
    out.append("Failure rate and list size by group: mean (MC SE over splits; splits reuse sequences)")
    for (b, f, c, r, rule), h in tab.groupby(level=["budget", "fit", "cal", "ranker", "rule"]):
        cells = [f"{grp}: fail {h.loc[(b, f, c, r, rule, grp), ('failure', 'mean')]:.3f}"
                 f" ({h.loc[(b, f, c, r, rule, grp), ('failure', 'sem')]:.3f}), k {h.loc[(b, f, c, r, rule, grp), ('k', 'mean')]:.1f}"
                 for grp in GROUPS]
        out.append(f"B={b} {f}+{c} {r:8s} {rule:9s} | " + " | ".join(cells))

    out.append("\nPer scenario, budget 15, power_cp: failure / mean k")
    s = df[(df.budget == 15) & (df.rule == "power_cp")].groupby(["scenario", "ranker", "fit"])[["failure", "k"]].mean()
    out.append(s.round(3).to_string())

    G = g.reset_index()
    res = {}
    # H1
    h1 = G[(G.rule == "power_cp") & (G.cal >= 9)].groupby(["group", "budget", "fit", "ranker"]).failure.agg(list)
    viol = [k for k, v in h1.items() if mc(v)[0] > ALPHA + 2 * mc(v)[1]]
    res["H1 validity (power_cp failure <= 0.10 + 2 SE everywhere)"] = ("PASS" if not viol else f"FAIL {viol}")
    # H2
    h2 = G[G.rule == "source_cp"].groupby(["group", "ranker", "fit"]).failure.agg(list)
    brk = [k for k, v in h2.items() if mc(v)[0] > ALPHA + 2 * mc(v)[1]]
    res["H2 shift (source_cp breaks target in >=1 group)"] = (f"CONFIRMED {sorted({(k[0], k[1]) for k in brk})}"
                                                             if brk else "NOT CONFIRMED")
    # H3
    p = G[(G.budget == 15) & (G.fit == 5)].pivot_table(index=["group", "split", "ranker"], columns="rule", values="k")
    d = (p["power_cp"] - p["exact_cp"]).groupby(level=["group", "ranker"]).mean()
    res["H3 power-aware shorter than exact (5+10, all groups, both rankers)"] = (
        ("CONFIRMED" if (d < 0).all() else "NOT CONFIRMED") + " " + d.round(2).to_dict().__repr__())
    # H4
    lines = []
    k15 = G[(G.budget == 15) & (G.rule == "power_cp")].pivot_table(index=["group", "ranker", "split"],
                                                                   columns="fit", values="k")
    for (grp, r), h in k15.groupby(level=["group", "ranker"]):
        means = {f: mc(h[f])[0] for f in h.columns}
        diffs = {f: mc(h[f] - h[5]) for f in h.columns if f != 5}
        best = min(means, key=means.get)
        wins = all(abs(mc(h[best] - h[o])[0]) > 2 * mc(h[best] - h[o])[1] for o in h.columns if o != best)
        lines.append(f"  {grp} {r:8s}: k by fit {{{', '.join(f'{f}+{15 - f}: {m:.1f}' for f, m in means.items())}}}; "
                     f"vs 5+10 {{{', '.join(f'{f}: {m:+.1f} ({s:.1f})' for f, (m, s) in diffs.items())}}}; "
                     f"winner {best}+{15 - best if wins else ''}{'' if wins else ' (none clear)'}")
    res["H4 budget split at 15"] = "\n" + "\n".join(lines)
    # H5
    t = G[G.rule == "power_cp"].pivot_table(index=["group", "budget", "fit", "split"], columns="ranker", values="k")
    lines, wins3 = [], 0
    for (grp, b, f), h in t.groupby(level=["group", "budget", "fit"]):
        m, s = mc(h["transfer"] - h["lookup"])
        lines.append(f"  {grp} B={b} {f}+{b - f}: transfer - lookup k {m:+.1f} ({s:.1f})")
        if b == 15 and f == 3 and m < -2 * s:
            wins3 += 1
    res["H5 transfer shorter than lookup at 3+12 in >=2 groups"] = (
        ("CONFIRMED" if wins3 >= 2 else "NOT CONFIRMED") + f" ({wins3}/3)\n" + "\n".join(lines))

    out.append("\nPre-registered hypotheses")
    out += [f"{k}: {v}" for k, v in res.items()]
    rd = df[df.rule.isin(["power_cp", "source_cp", "fixed8", "full64"]) & (df.fit == 5) & (df.budget == 15)]
    rd = rd.groupby(["group", "ranker", "rule"]).agg(k=("k", "mean"), sw=("sweep_readings", "mean"), fail=("failure", "mean"))
    for h in H:
        rd[f"readings_H{h}"] = (rd.sw + h * rd.k).round(0)
    out.append("\nTotal beam readings for H future requests (budget 15, 5+10)\n" + rd.drop(columns="sw").round(3).to_string())
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

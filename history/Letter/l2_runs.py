"""L2: final development runs for the IEEE WCL letter.

Rules in L1_PROTOCOL.md (committed before this code). MEASURED, development towers A={1,2}, B={3,4}, E={7}.
Run: python3 Letter/l2_runs.py            (main run, data as published)
     python3 Letter/l2_runs.py --lagfix   (sensitivity: scenario 3 positions re-paired at lag -6)
"""
import importlib.util
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def _mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cs = _mod("cs13", ROOT / "Week13/conf_search.py")  # also puts Week6/Week10 (and Week3) on sys.path
w7 = _mod("w7", ROOT / "Week7/shift.py")
import calibrate  # noqa: E402
import difficulty as w6  # noqa: E402
from strata import mc  # noqa: E402

LAGFIX = "--lagfix" in sys.argv
OUT = HERE / ("l2_lagfix" if LAGFIX else "l2_main")
GROUPS, LOCKED = calibrate.GROUPS, calibrate.LOCKED
ALPHA, F, C, O, SPLITS, SEEDS, SOURCE_DRAWS, BOOT = 0.1, 6, 9, 15, 100, 3, 20, 2000
RANKERS = ("lookup", "transfer")
_orig_load = calibrate.load


def load(i):
    assert i not in LOCKED
    xy, power, seq = _orig_load(i)
    if LAGFIX and i == 3:
        L, keep, src = -6, [], []
        for v in pd.unique(seq):
            ix = np.flatnonzero(seq == v)
            n = len(ix)
            j = np.arange(max(0, -L), min(n, n - L))
            keep += list(ix[j])
            src += list(ix[j + L])
        keep, src = np.array(keep), np.array(src)
        return xy[src], power[keep], seq[keep]
    return xy, power, seq


calibrate.load = load  # pretrain() and everything else see the same data
cs.load = load


def ghcp_cutoff(test_atoms, groups, rng):
    """GHCP (Mallick et al. 2026, Eq. 4-5): groups = list of held-out score arrays of reference groups,
    each from a group of size N_j with floor(o/2) local units removed. Returns k (inf -> 64)."""
    fl = O // 2
    sizes = [len(s) + fl for s in groups]
    S = [j for j, n in enumerate(sizes) if n > O]
    if not S:
        n_t, cal = O + 1, []
    else:
        j0 = S[rng.integers(len(S))]
        n_t, cal = sizes[j0], [j for j in S if j != j0]
    den = len(cal) + 1
    L_t = n_t - fl
    vals, wts = [], []
    for j in cal:
        vals.append(groups[j])
        wts.append(np.full(len(groups[j]), 1 / (den * (sizes[j] - fl))))
    vals.append(test_atoms)
    wts.append(np.full(len(test_atoms), 1 / (den * L_t)))
    v, w = np.concatenate(vals), np.concatenate(wts)
    o = np.argsort(v, kind="stable")
    cum = np.cumsum(w[o])
    hit = np.flatnonzero(cum >= 1 - ALPHA - 1e-12)
    return 64 if len(hit) == 0 else int(v[o][hit[0]])


def self_check():
    rng = np.random.default_rng(0)
    big = [np.arange(1, 54), np.arange(1, 94)]  # groups of 60 and 100 units: w_inf ~ 0.45 -> trivial
    assert ghcp_cutoff(np.arange(1, 9), big, rng) == 64
    small = [np.arange(1, 10), np.arange(1, 10)]  # groups of 16: w_inf = 1/18 -> max of 17 atoms
    assert ghcp_cutoff(np.arange(1, 9), small, rng) == 9
    assert ghcp_cutoff(np.full(8, 3), [np.full(9, 2), np.full(9, 2)], rng) == 3


def group_units(scens, data, rng, size=None):
    """One unit per sequence for each scenario of a tower group, pooled and shuffled."""
    units = [(i, u) for i in scens for u in w6.one_per_sequence(data[i][2], rng)]
    order = rng.permutation(len(units))
    units = [units[k] for k in order]
    return units[:size] if size else units


def group_scores(units, data):
    """Lookup fit on the first floor(o/2) units of the group; power-aware scores of the rest."""
    fl = O // 2
    by = defaultdict(list)
    fit = units[:fl]
    rest = units[fl:]
    xy_fit = np.concatenate([data[i][0][[u]] for i, u in fit])
    P_fit = np.concatenate([data[i][1][[u]] for i, u in fit])
    xy_r = np.concatenate([data[i][0][[u]] for i, u in rest])
    P_r = np.concatenate([data[i][1][[u]] for i, u in rest])
    xy_all, P_all = np.vstack([xy_fit, xy_r]), np.vstack([P_fit, P_r])
    pred = w6.profile("lookup", None, xy_all, P_all, np.arange(fl), np.arange(len(units)), 0)
    S, _ = w6.labels(P_all, pred)
    return S[fl:]


def main():
    w6.self_check()
    cs.self_check()
    w7.self_check()
    self_check()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    models, src, betas, conf, conf4, topk, free = {}, {}, {}, {}, {}, {}, {}
    data_all = {i: load(i) for g in GROUPS.values() for i in g}
    for held in GROUPS:
        sources = [i for g, s in GROUPS.items() if g != held for i in s]
        assert not set(sources) & set(GROUPS[held]) and not set(sources) & set(LOCKED)
        data = {i: data_all[i] for i in sources}
        allP = np.concatenate([data[i][1] for i in sources])
        cands = []
        for st in cs.STRUCTS:
            sc, rd = cs.search_table(allP, None, *st)
            if (~sc[:, -1]).mean() <= ALPHA:
                cands.append((rd[:, -1].mean(), st))
        free[held] = min(cands)[1]
        for seed in range(SEEDS):
            model, *_ = calibrate.pretrain(sources, seed)
            models[held, seed] = model
            for r in RANKERS:
                Xs, Ss = [], []
                for i, (xy, power, seq) in data.items():
                    for dr in range(SOURCE_DRAWS):
                        pool = w6.one_per_sequence(seq, np.random.default_rng(10_000 * seed + 100 * i + dr))
                        pred = w6.profile(r, model, xy, power, pool[:F], pool, 7 + dr)
                        S, _ = w6.labels(power[pool], pred)
                        Xs.append(w6.features(xy, pool[:F], pool, pred)[F:])
                        Ss.append(S[F:])
                X, S = np.concatenate(Xs), np.concatenate(Ss)
                betas[held, seed, r] = w6.fit_difficulty(X, np.log(S))
                j = int(np.ceil((1 - ALPHA) * (len(S) + 1)))
                src[held, seed, r] = (S, X, int(np.sort(S)[j - 1]))
                Xt, tabs = cs.source_tables(held, seed, model, data, r, F)
                conf[held, seed, r] = cs.choose_conf(Xt, tabs, ALPHA)
                conf4[held, seed, r] = cs.choose_conf(Xt, {k: v for k, v in tabs.items() if k[0] == 4}, ALPHA)
                topk[held, seed, r] = cs.choose_topk(tabs, ALPHA)
            print(f"held {held} seed {seed} source ready ({time.time() - t0:.0f} s)", flush=True)

    acc = defaultdict(lambda: np.zeros(5))  # miss, n, size, full(k=64 or fallback), reads
    split_rows = []

    def add(key_base, seqs, miss, size, full, n_split_key):
        group, ranker, method, t = key_base
        for s_, m_, z_, f_ in zip(seqs, miss, size, full):
            acc[group, ranker, method, t, int(s_)] += [m_, 1, z_, f_, z_]
        split_rows.append([group, t, n_split_key, ranker, method, float(np.mean(miss)), float(np.mean(size)),
                           float(np.mean(full)), len(miss)])

    for held, targets in GROUPS.items():
        others = [g for g in GROUPS if g != held]
        for t in targets:
            xy, power, seq = data_all[t]
            for split in range(SPLITS):
                seed = split % SEEDS
                pool = w6.one_per_sequence(seq, np.random.default_rng(1000 * t + split))
                cal, test = np.arange(F, F + C), np.arange(F + C, len(pool))
                tseq = seq[pool[test]]
                P = power[pool]
                for r in RANKERS:
                    pred = w6.profile(r, models[held, seed], xy, power, pool[:F], pool, 100_000 + 1000 * t + split)
                    S, _ = w6.labels(P, pred)
                    X = w6.features(xy, pool[:F], pool, pred)
                    d = w6.diff(X, betas[held, seed, r])
                    sS, sX, s_cut = src[held, seed, r]
                    ks = {}
                    q = w6.quantile(S[cal], C)
                    ks["local"] = np.full(len(test), 64 if np.isinf(q) else int(q))
                    q = w6.quantile(S[cal] / d[cal], C)
                    ks["local_norm"] = (np.full(len(test), 64) if np.isinf(q)
                                        else np.minimum(64, np.ceil(q * d[test] - 1e-9)).astype(int))
                    ks["borrowed"] = np.full(len(test), s_cut)
                    ks["reweighted"] = w7.weighted_cutoffs(sS, sX[:, 1:], X[F:, 1:], X[test, 1:])
                    for m, kk in ks.items():
                        add((held, r, m, t), tseq, S[test] > kk, kk, kk >= 64, split)
                    # searches with this ranker
                    for m, (st, beta) in (("conf_search", conf[held, seed, r]), ("conf_search_s4", conf4[held, seed, r])):
                        succ, reads = cs.search_table(P, pred, *st)
                        kst, K = cs.kstar(succ)
                        dd = w6.diff(X, beta)
                        q = cs.quantile((kst[cal] - 1) / dd[cal], ALPHA)
                        miss, rd, fb = cs.evaluate(succ[test], reads[test], None if np.isinf(q) else cs.k_of(q, dd[test], K))
                        add((held, r, m, t), tseq, miss, rd, np.full(len(test), fb), split)
                    st, k = topk[held, seed, r]
                    succ, reads = cs.search_table(P, pred, *st)
                    add((held, r, "topk_src", t), tseq, ~succ[test, k - 1], reads[test, k - 1], np.zeros(len(test)), split)
                # model-free searches (ranker "none")
                for m, st in (("coarse4", (4, 2)), ("free_src", free[held])):
                    sc, rd = cs.search_table(P[test], None, *st)
                    add((held, "none", m, t), tseq, ~sc[:, -1], rd[:, -1], np.zeros(len(test)), split)
                # GHCP (lookup only): 7 local + 8 held-out target sweeps; reference groups = source towers
                rng = np.random.default_rng(5_000_000 + 1000 * t + split)
                pred7 = w6.profile("lookup", None, xy, power, pool[:O // 2], pool, 0)
                S7, _ = w6.labels(P, pred7)
                for m, size in (("ghcp", None), ("ghcp16", O + 1)):
                    refs = [group_scores(group_units(GROUPS[g], data_all, rng, size), data_all) for g in others]
                    k = ghcp_cutoff(S7[O // 2:O], refs, rng)
                    kk = np.full(len(test), k)
                    add((held, "lookup", m, t), tseq, S7[test] > kk, kk, kk >= 64, split)
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    ps = pd.DataFrame([[*k, *v] for k, v in acc.items()],
                      columns="group ranker method scenario seq miss n size full reads".split())
    ps.to_csv(OUT / "per_seq.csv.gz", index=False)
    sp = pd.DataFrame(split_rows, columns="group scenario split ranker method miss size full n".split())
    sp.to_csv(OUT / "per_split.csv.gz", index=False)
    text = summarize(ps, sp) + f"\nRuntime {time.time() - t0:.0f} s\n"
    (OUT / "summary.txt").write_text(text)
    print(text)


def boot(x, rng):
    s, c = x["miss"].to_numpy(float), x["n"].to_numpy(float)
    b = [s[j].sum() / c[j].sum() for j in (rng.integers(0, len(x), len(x)) for _ in range(BOOT))]
    return s.sum() / c.sum(), *np.percentile(b, [2.5, 97.5])


def summarize(ps, sp):
    rng = np.random.default_rng(0)
    out = [f"L2 {'SENSITIVITY: scenario 3 lag-corrected (-6)' if LAGFIX else 'MAIN (data as published)'}; "
           "MEASURED dev towers; miss [95% sequence bootstrap] / mean size or readings / full-sweep share"]
    stats = {}
    for (g, r, m), x in ps.groupby(["group", "ranker", "method"]):
        point, lo, hi = boot(x, rng)
        size = x["size"].sum() / x["n"].sum()
        full = x["full"].sum() / x["n"].sum()
        stats[g, r, m] = (point, lo, hi, size, full)
    for r in ("lookup", "transfer", "none"):
        out.append(f"\nranker {r}")
        for m in sorted({k[2] for k in stats if k[1] == r}):
            out.append(f"  {m:15s} | " + " | ".join(
                f"{g}: {stats[g, r, m][0]:.3f} [{stats[g, r, m][1]:.3f},{stats[g, r, m][2]:.3f}] / {stats[g, r, m][3]:5.1f} / {stats[g, r, m][4]:.2f}"
                for g in GROUPS if (g, r, m) in stats))
    res = {}
    bad = [f"{g}/{r}/{m} hi {stats[g, r, m][2]:.3f}" for g in GROUPS for r in RANKERS for m in ("local", "local_norm")
           if stats[g, r, m][2] > ALPHA + 0.03]
    res["H1 local + local_norm upper <= a+0.03 all"] = "PASS" if not bad else "FAIL " + "; ".join(bad)
    unsafe = [f"{g}/{r}" for g in GROUPS for r in RANKERS if stats[g, r, "borrowed"][1] > ALPHA]
    over = [f"{g}/{r}" for g in GROUPS for r in RANKERS if stats[g, r, "borrowed"][2] < ALPHA - 0.03]
    res["H2 borrowed unsafe somewhere AND over-covering somewhere"] = (
        ("CONFIRMED" if unsafe and over else "NOT CONFIRMED") + f" (unsafe {unsafe}; over-covering {over})")
    rw = [f"{g}/{r}" for g in GROUPS for r in RANKERS if stats[g, r, "reweighted"][1] > ALPHA]
    res["H3 reweighted unsafe somewhere"] = ("CONFIRMED" if rw else "NOT CONFIRMED") + f" {rw}"
    triv = {g: stats[g, "lookup", "ghcp"][4] for g in GROUPS}
    res["H4 ghcp all-64 for >=95% of requests in every group"] = (
        ("CONFIRMED" if all(v >= 0.95 for v in triv.values()) else "NOT CONFIRMED") + f" {triv}")
    v16 = [g for g in GROUPS if stats[g, "lookup", "ghcp16"][2] > ALPHA + 0.03]
    longer = [g for g in GROUPS if stats[g, "lookup", "ghcp16"][3] > stats[g, "lookup", "local"][3]]
    res["H5 ghcp16 valid in all groups and longer than local in >=2"] = (
        ("CONFIRMED" if not v16 and len(longer) >= 2 else "NOT CONFIRMED") + f" (invalid {v16}; longer {longer})")
    fb = {g: stats[g, "lookup", "conf_search"][4] for g in GROUPS}
    res["H6 conf_search full-sweep fallback >=20% in >=1 group (lookup)"] = (
        ("CONFIRMED" if any(v >= 0.2 for v in fb.values()) else "NOT CONFIRMED") + f" {fb}")
    out.append("\nPre-registered hypotheses")
    out += [f"{k}: {v}" for k, v in res.items()]
    e = sp[(sp.group == "E") & (sp.ranker == "lookup") & (sp.method == "local")].miss
    m_, s_ = mc(e)
    out.append(f"\nGroup E local (lookup) per-split miss: mean {m_:.3f} (MC SE {s_:.3f}), SD {e.std():.3f}, "
               f"share of splits > 0.10: {(e > 0.10).mean():.2f}, min {e.min():.3f}, max {e.max():.3f}. "
               "Continuous-score theory for one calibration draw (n=9): miss ~ Beta(1,9), mean 0.100, SD 0.090.")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

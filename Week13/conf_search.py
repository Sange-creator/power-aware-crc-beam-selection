"""Week 13: conformal coarse-to-fine beam search under site shift.

Rules in PROTOCOL.md (approved and committed before this code). MEASURED data, development sites only.
Run: python3 Week13/conf_search.py   [--smoke]   (smoke prints shapes and runtime only, no metrics)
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
from calibrate import GROUPS, LOCKED, load, pretrain  # noqa: E402
from strata import mc  # noqa: E402

SMOKE = "--smoke" in sys.argv
ALLOC = [(15, 6, 9), (25, 16, 9), (25, 6, 19)]
FITS = sorted({f for _, f, _ in ALLOC})
SPLITS, SEEDS, SOURCE_DRAWS = (2, 1, 2) if SMOKE else (100, 3, 20)
ALPHA = 0.1
ALPHAS_EXTRA = (0.05, 0.2)  # at 6+19 only
GOOD = 10 ** -0.1
STRUCTS = [(s, r) for s in (4, 8, 16) for r in range(1, s // 2 + 1)]
RANKERS = ("lookup", "transfer")


def quantile(scores, a):
    n = len(scores)
    j = int(np.ceil((1 - a) * (n + 1)))
    return np.inf if j > n else float(np.sort(scores)[j - 1])


def search_table(P, pred, s, r):
    """For each request and each coarse list size k = 1..K: (success, readings) of the search.

    Coarse grid 0, s, 2s, ...; measure the k ranker-top coarse beams, then every beam within +-r of the
    strongest measured one that is not yet measured. pred=None means model-free order (only k = K is used)."""
    n = len(P)
    C = np.arange(0, 64, s)
    K = len(C)
    pc = P[:, C]
    order = np.tile(np.arange(K), (n, 1)) if pred is None else np.argsort(-pred[:, C], axis=1, kind="stable")
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(K)[None].repeat(n, 0), axis=1)
    ps = np.take_along_axis(pc, order, 1)
    good_thr = P.max(1) * GOOD
    succ = np.zeros((n, K), bool)
    reads = np.zeros((n, K), int)
    rows = np.arange(n)
    best_pos = np.zeros(n, int)
    for k in range(1, K + 1):
        if k > 1:
            better = ps[:, k - 1] > ps[rows, best_pos]
            best_pos = np.where(better, k - 1, best_pos)
        b = C[order[rows, best_pos]]
        best = ps[rows, best_pos].copy()
        extra = np.zeros(n, int)
        for o in range(-r, r + 1):
            j = b + o
            valid = (j >= 0) & (j < 64)
            jj = np.clip(j, 0, 63)
            is_c = (jj % s == 0)
            already = is_c & (rank[rows, np.clip(jj // s, 0, K - 1)] < k)
            new = valid & ~already
            extra += new
            best = np.where(new, np.maximum(best, P[rows, jj]), best)
        succ[:, k - 1] = best >= good_thr
        reads[:, k - 1] = k + extra
    return succ, reads


def kstar(succ):
    """Monotonised score: smallest k with success for every k' >= k (inf if failure at K)."""
    K = succ.shape[1]
    suffix_ok = np.flip(np.cumprod(np.flip(succ, 1), 1), 1).astype(bool)
    ks = np.where(suffix_ok.any(1), suffix_ok.argmax(1) + 1, np.inf)
    return ks.astype(float), K


def k_of(q, d, K):
    """Coarse list size from cutoff q and difficulty d; None = full-sweep fallback."""
    if np.isinf(q):
        return None
    return np.minimum(K, np.floor(q * d + 1e-9).astype(int) + 1)


def evaluate(succ, reads, k):
    if k is None:
        return np.zeros(len(succ), bool), np.full(len(succ), 64), True
    i = np.arange(len(succ))
    return ~succ[i, k - 1], reads[i, k - 1], False


def self_check():
    P = np.full((1, 64), 0.1)
    P[0, 9] = 1.0  # best beam 9, good set {9}; coarse s=4 neighbours 8 and 12
    P[0, 8], P[0, 12] = 0.6, 0.2
    pred = np.zeros((1, 64))
    pred[0, 40], pred[0, 8] = 1.0, 0.5  # ranker puts coarse beam 40 first, then 8
    succ, reads = search_table(P, pred, 4, 1)
    assert not succ[0, 0] and succ[0, 1], succ[0, :3]  # k=1: around 40 fails; k=2: 8 best, refine 7,9 hits
    assert reads[0, 1] == 2 + 2, reads[0, 1]
    ks, K = kstar(np.array([[False, True, False, True, True], [True, True, True, True, True], [True, True, True, True, False]]))
    assert list(ks[:2]) == [4, 1] and np.isinf(ks[2]) and K == 5
    m, rd, fb = evaluate(succ, reads, k_of(np.inf, np.ones(1), 16))
    assert fb and rd[0] == 64 and not m[0]
    rng = np.random.default_rng(0)
    Pr = rng.random((50, 64))
    s_free, r_free = search_table(Pr, None, 8, 4)
    s_g, r_g = search_table(Pr, rng.random((50, 64)), 8, 4)
    assert (s_free[:, -1] == s_g[:, -1]).all() and (r_free[:, -1] == r_g[:, -1]).all()  # k = K equals model-free
    q = 2.0
    d = np.array([1.0, 1.5])
    assert list(k_of(q, d, 16)) == [3, 4]  # score (k*-1)/d <= q  <=>  k >= k*


def source_tables(held, seed, model, data, ranker, f):
    """Pooled source samples: features X and per structure (succ, reads)."""
    Xs, tabs = [], {st: ([], []) for st in STRUCTS}
    for i, (xy, power, seq) in data.items():
        for dr in range(SOURCE_DRAWS):
            pool = w6.one_per_sequence(seq, np.random.default_rng(10_000 * seed + 100 * i + dr))
            pred = w6.profile(ranker, model, xy, power, pool[:f], pool, 7 + dr)
            Xs.append(w6.features(xy, pool[:f], pool, pred)[f:])
            for st in STRUCTS:
                sc, rd = search_table(power[pool[f:]], pred[f:], *st)
                tabs[st][0].append(sc)
                tabs[st][1].append(rd)
    return np.concatenate(Xs), {st: (np.concatenate(a), np.concatenate(b)) for st, (a, b) in tabs.items()}


def choose_conf(X, tabs, a):
    """Per structure: difficulty fit on log k*, source cutoff, source mean readings; pick fewest readings."""
    best, info = None, {}
    for st, (succ, reads) in tabs.items():
        ks, K = kstar(succ)
        beta = w6.fit_difficulty(X, np.log(np.where(np.isinf(ks), K, ks)))
        d = w6.diff(X, beta)
        q = quantile((ks - 1) / d, a)
        _, rd, _ = evaluate(succ, reads, k_of(q, d, K))
        info[st] = (beta, rd.mean())
        if best is None or rd.mean() < info[best][1]:
            best = st
    return best, info[best][0]


def choose_topk(tabs, a):
    """Ranker top-k + refine, (s, r, k) fixed on source: fewest readings with source miss <= a."""
    best = None
    for st, (succ, reads) in tabs.items():
        for k in range(1, succ.shape[1] + 1):
            if (~succ[:, k - 1]).mean() <= a:
                cand = (reads[:, k - 1].mean(), st, k)
                if best is None or cand[0] < best[0]:
                    best = cand
    return best[1], best[2]


def main():
    w6.self_check()
    self_check()
    t0 = time.time()
    models, conf, topk, free_src = {}, {}, {}, {}
    for held in GROUPS:
        sources = [i for g, s in GROUPS.items() if g != held for i in s]
        assert not set(sources) & set(LOCKED)
        data = {i: load(i) for i in sources}
        allP = np.concatenate([data[i][1] for i in sources])
        cands = []
        for st in STRUCTS:
            sc, rd = search_table(allP, None, *st)
            if (~sc[:, -1]).mean() <= ALPHA:
                cands.append((rd[:, -1].mean(), st))
        free_src[held] = min(cands)[1]
        for seed in range(SEEDS):
            model, *_ = pretrain(sources, seed)
            models[held, seed] = model
            for r in RANKERS:
                for f in FITS:
                    X, tabs = source_tables(held, seed, model, data, r, f)
                    for a in (ALPHA,) + (ALPHAS_EXTRA if f == 6 else ()):
                        conf[held, seed, r, f, a] = choose_conf(X, tabs, a)
                    topk[held, seed, r, f] = choose_topk(tabs, ALPHA)
            print(f"held {held} seed {seed} source ready ({time.time() - t0:.0f} s); free_src {free_src[held]}; "
                  f"conf lookup f=6 {conf[held, seed, 'lookup', 6, ALPHA][0]}", flush=True)

    rows = []
    for held, targets in GROUPS.items():
        for t in targets:
            xy, power, seq = load(t)
            for split in range(SPLITS):
                seed = split % SEEDS
                pool = w6.one_per_sequence(seq, np.random.default_rng(1000 * t + split))
                done_free = set()
                for r in RANKERS:
                    for f in FITS:
                        pred = w6.profile(r, models[held, seed], xy, power, pool[:f], pool, 100_000 + 1000 * t + split)
                        X = w6.features(xy, pool[:f], pool, pred)
                        P = power[pool]
                        cache = {}

                        def tab(st):
                            if st not in cache:
                                cache[st] = search_table(P, pred, *st)
                            return cache[st]

                        for budget, ff, c in ALLOC:
                            if ff != f:
                                continue
                            alloc = f"{f}+{c}"
                            cal, test = np.arange(f, f + c), np.arange(f + c, len(pool))

                            def add(method, a, st, miss, rd, fb):
                                rows.append([held, t, split, budget, alloc, r, method, a, st[0], st[1],
                                             float(miss.mean()), float(rd.mean()), float(np.mean(fb)), len(test)])

                            for a in (ALPHA,) + (ALPHAS_EXTRA if alloc == "6+19" else ()):
                                st, beta = conf[held, seed, r, f, a]
                                succ, reads = tab(st)
                                ks, K = kstar(succ)
                                d = w6.diff(X, beta)
                                q = quantile((ks[cal] - 1) / d[cal], a)
                                miss, rd, fb = evaluate(succ[test], reads[test], None if np.isinf(q) else k_of(q, d[test], K))
                                add("conf_search" if a == ALPHA else f"conf_search@{a}", a, st, miss, rd, fb)
                                if a == ALPHA:
                                    q1 = quantile(ks[cal] - 1, a)
                                    ones = np.ones(len(test))
                                    miss, rd, fb = evaluate(succ[test], reads[test], None if np.isinf(q1) else k_of(q1, ones, K))
                                    add("conf_search_flat", a, st, miss, rd, fb)
                            st, k = topk[held, seed, r, f]
                            succ, reads = tab(st)
                            add("ranker_topk_src", ALPHA, st, ~succ[test, k - 1], reads[test, k - 1], False)
                            if alloc not in done_free:
                                done_free.add(alloc)
                                for st in STRUCTS:
                                    sc, rd = search_table(P[test], None, *st)
                                    rows.append([held, t, split, budget, alloc, "none", f"free_s{st[0]}_r{st[1]}", np.nan,
                                                 st[0], st[1], float((~sc[:, -1]).mean()), float(rd[:, -1].mean()), 0.0,
                                                 len(test)])
                                    if st == free_src[held]:
                                        rows.append([held, t, split, budget, alloc, "none", "free_src", np.nan, st[0], st[1],
                                                     float((~sc[:, -1]).mean()), float(rd[:, -1].mean()), 0.0, len(test)])
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="group scenario split budget alloc ranker method alpha s r miss reads fallback n".split())
    if SMOKE:
        print(f"SMOKE OK: {len(df)} rows, methods {sorted(df.method.unique())[:6]}..., runtime {time.time() - t0:.0f} s")
        return
    df.to_csv(HERE / "results.csv.gz", index=False)
    text = summarize(df) + f"\nRuntime {time.time() - t0:.0f} s\n"
    (HERE / "summary.txt").write_text(text)
    print(text)


def summarize(df):
    df = df.assign(w=df.miss * df.n, wr=df.reads * df.n, wf=df.fallback * df.n)
    g = df.groupby(["group", "split", "alloc", "ranker", "method"])[["w", "wr", "wf", "n"]].sum().reset_index()
    g = g.assign(miss=g.w / g.n, reads=g.wr / g.n, fallback=g.wf / g.n)
    out = ["Miss (MC SE) / mean readings per request. Splits reuse sequences. MEASURED, development sites."]
    for (a, r), h in g.groupby(["alloc", "ranker"]):
        out.append(f"\nalloc {a}, ranker {r}")
        for m in sorted(h.method.unique()):
            x = h[h.method == m]
            out.append(f"  {m:18s} | " + " | ".join(
                f"{grp}: {x[x.group == grp].miss.mean():.3f} ({mc(x[x.group == grp].miss)[1]:.3f}) / "
                f"{x[x.group == grp].reads.mean():5.1f}" for grp in GROUPS if (x.group == grp).any()))
    ch = df[df.method.isin(["conf_search", "conf_search_flat", "ranker_topk_src", "free_src"])]
    out.append("\nChosen structures (s, r): share of splits")
    for (a, r, m, grp), x in ch.groupby(["alloc", "ranker", "method", "group"]):
        vc = (x.s.astype(int).astype(str) + "," + x.r.astype(int).astype(str)).value_counts(normalize=True)
        out.append(f"  {a} {r:8s} {m:16s} {grp}: " + ", ".join(f"({k}) {v:.2f}" for k, v in vc.items()))
    out.append("\nFallback (full sweep) share, conf_search: " + ", ".join(
        f"{a}/{r}/{grp} {x.fallback.mean():.2f}" for (a, r, grp), x in
        g[g.method == "conf_search"].groupby(["alloc", "ranker", "group"])))

    res = {}
    cs = g[g.method == "conf_search"]
    bad = [f"{k}: {mc(v)[0]:.3f}" for k, v in cs.groupby(["alloc", "ranker", "group"]).miss
           if mc(v)[0] > ALPHA + 2 * mc(v)[1]]
    res["H1 conf_search validity (all groups, rankers, budgets)"] = "PASS" if not bad else "FAIL " + "; ".join(bad)

    prim = g[(g.alloc == "6+9")]
    free = prim[prim.ranker == "none"]
    # free_oracle: per group, fewest-readings model-free structure with pooled test miss <= alpha
    fa = free[free.method.str.startswith("free_s")]
    orc = {}
    for grp, x in fa.groupby("group"):
        agg = x.groupby("method")[["miss", "reads"]].mean()
        okm = agg[agg.miss <= ALPHA]
        orc[grp] = okm.reads.idxmin()
    lk = prim[prim.ranker == "lookup"]

    def paired(m_ours, ref_rows, grp):
        a_ = lk[(lk.method == m_ours) & (lk.group == grp)].set_index("split").reads
        b_ = ref_rows[ref_rows.group == grp].set_index("split").reads
        dd = (a_ - b_).dropna()
        return mc(dd), a_.mean(), b_.mean()

    h2, h3, h4, lines = 0, 0, 0, []
    for grp in GROUPS:
        (m_, s_), a_, b_ = paired("conf_search", free[free.method == "free_src"], grp)
        ok2 = (a_ <= 0.7 * b_) and (m_ < -2 * s_)
        h2 += ok2
        lines.append(f"  {grp}: conf_search {a_:.1f} vs free_src {b_:.1f} readings ({a_ / b_ - 1:+.0%}); diff {m_:+.1f} ({s_:.1f})"
                     f" -> {'yes' if ok2 else 'no'}")
        (m_, s_), a_, b_ = paired("conf_search", free[free.method == orc[grp]], grp)
        h3 += m_ < -2 * s_
        lines.append(f"     vs free_oracle {orc[grp]} {b_:.1f}: diff {m_:+.1f} ({s_:.1f})")
        (m_, s_), a_, b_ = paired("conf_search", lk[lk.method == "conf_search_flat"], grp)
        h4 += m_ < -2 * s_
        lines.append(f"     vs conf_search_flat {b_:.1f}: diff {m_:+.1f} ({s_:.1f})")
    res["H2 >=30% fewer readings than free_src, >2 SE, >=2 of 3 groups (6+9, lookup)"] = \
        ("CONFIRMED" if h2 >= 2 else "NOT CONFIRMED") + f" ({h2}/3)\n" + "\n".join(lines)
    res["H3 fewer readings than free_oracle, >=2 groups"] = ("CONFIRMED" if h3 >= 2 else "NOT CONFIRMED") + f" ({h3}/3)"
    res["H4 fewer readings than conf_search_flat, >=2 groups"] = ("CONFIRMED" if h4 >= 2 else "NOT CONFIRMED") + f" ({h4}/3)"
    tk = lk[lk.method == "ranker_topk_src"].groupby("group").miss
    over = [f"{k}: {mc(v)[0]:.3f} ({mc(v)[1]:.3f})" for k, v in tk]
    n_over = sum(mc(v)[0] > ALPHA + 2 * mc(v)[1] for _, v in tk)
    res["H5 ranker_topk_src misses >10% in >=1 group"] = ("CONFIRMED" if n_over >= 1 else "NOT CONFIRMED") + " " + "; ".join(over)
    out.append("\nPre-registered hypotheses (development sites)")
    out += [f"{k}: {v}" for k, v in res.items()]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

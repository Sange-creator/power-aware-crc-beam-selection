"""P0 checks: GPS-beam alignment, tolerance/noise-floor robustness, sequence bootstrap, ranker headroom, time order.

Rules in PROTOCOL.md (committed before this code). MEASURED, development scenarios 1, 2, 3, 4, 7; lookup ranker only.
Run: python3 P0/checks.py
"""
import importlib.util
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "Week6"))
sys.path.insert(0, str(ROOT / "Week10"))
import difficulty as w6  # noqa: E402
from calibrate import GROUPS, LOCKED, load  # noqa: E402
from strata import mc  # noqa: E402

spec = importlib.util.spec_from_file_location("cs", ROOT / "Week13/conf_search.py")
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

ALPHA, F, C, SPLITS, SOURCE_DRAWS = 0.1, 6, 9, 100, 20
TOLS = {"1dB": 10 ** -0.1, "0.2dB": 10 ** -0.02, "exact": 1.0}
SIGMAS = (0.5, 1, 2, 3, 6, 10)
REF_FREE = {"A": 12.0, "B": 14.0, "E": 14.0}  # Week 13 pre-registered free_src, 6+9
SCEN = [i for s in GROUPS.values() for i in s]
assert not set(SCEN) & set(LOCKED)


def floor_of(power):
    return float(np.median(power.min(1)))


def labels_of(P, thr):
    return P >= P.max(1, keepdims=True) * thr - 1e-15


def score(good, pred):
    order = np.argsort(-pred, axis=1, kind="stable")
    return np.take_along_axis(good, order, 1).argmax(1) + 1


def quant(s):
    n = len(s)
    j = int(np.ceil((1 - ALPHA) * (n + 1)))
    return np.inf if j > n else float(np.sort(s)[j - 1])


def lookup_pred(xy, power, fit, units):
    return w6.profile("lookup", None, xy, power, fit, units, 0)


# ---------------------------------------------------------------- C1, C5
def c1_c5():
    out = ["C1 GPS-beam alignment (|Spearman| bearing vs best beam; lag L: beam[t] with position[t+L])"]
    c5 = ["C5 time order"]
    for i in SCEN:
        xy, power, seq = load(i)
        best = power.argmax(1)
        brg = np.arctan2(xy[:, 1], xy[:, 0])
        mean = np.angle(np.mean(np.exp(1j * brg)))
        rel = np.angle(np.exp(1j * (brg - mean)))
        seqs = pd.unique(seq)
        idx = [np.flatnonzero(seq == v) for v in seqs]
        steps = np.concatenate([np.linalg.norm(np.diff(xy[ix], axis=0), axis=1) for ix in idx if len(ix) > 1])
        step = float(np.median(steps))
        res = {}
        for L in range(-6, 7):
            b, r = [], []
            for ix in idx:
                n = len(ix)
                if n <= abs(L):
                    continue
                j = np.arange(max(0, -L), min(n, n - L))
                b.append(best[ix[j]])
                r.append(rel[ix[j + L]])
            b, r = np.concatenate(b), np.concatenate(r)
            res[L] = abs(pd.Series(b).corr(pd.Series(r), method="spearman"))
        Lb = max(res, key=res.get)
        present = Lb != 0 and res[Lb] - res[0] > 0.01
        out.append(f"  scen {i}: rho(L=0) {res[0]:.4f}; best L {Lb:+d} ({Lb * step:+.1f} m, step {step:.2f} m) rho {res[Lb]:.4f}"
                   f" -> lag {'PRESENT' if present else 'not present'}"
                   + (f"; 12.2 m claim {'SUPPORTED' if 8 <= abs(Lb * step) <= 16 else 'NOT supported'}" if i == 3 else ""))
        out.append("     rho by L: " + " ".join(f"{L:+d}:{v:.3f}" for L, v in res.items()))
        mono = bool(np.all(np.diff(seq.astype(float)) >= 0))
        lens = np.array([len(ix) for ix in idx])
        q1, q3 = np.percentile(steps, [25, 75])
        c5.append(f"  scen {i}: seq_index non-decreasing in file order: {mono}; sequences {len(seqs)}; length median {np.median(lens):.0f}"
                  f" (min {lens.min()}, max {lens.max()}); step median {step:.2f} m (IQR {q1:.2f}-{q3:.2f})")
    return out, c5


# ---------------------------------------------------------------- C2, C3, C4
def main():
    t0 = time.time()
    c1, c5 = c1_c5()
    data = {i: load(i) for i in SCEN}
    floors = {i: floor_of(data[i][1]) for i in SCEN}
    variants = [(t, fl) for t in TOLS for fl in ("raw", "floor")]

    def powers(i, fl):
        P = data[i][1]
        return P if fl == "raw" else np.clip(P - floors[i], 1e-12, None)

    # borrowed cutoffs from source groups (lookup, 6 fit sweeps, 20 draws per source scenario)
    borrowed = {}
    for held in GROUPS:
        src = [i for g, s in GROUPS.items() if g != held for i in s]
        for t_, fl in variants:
            pooled = []
            for i in src:
                xy, _, seq = data[i]
                P = powers(i, fl)
                for dr in range(SOURCE_DRAWS):
                    pool = w6.one_per_sequence(seq, np.random.default_rng(10_000 * 0 + 100 * i + dr))
                    pred = lookup_pred(xy, data[i][1], pool[:F], pool)
                    pooled.append(score(labels_of(P[pool], TOLS[t_]), pred)[F:])
            borrowed[held, t_, fl] = quant(np.concatenate(pooled))

    rows, seqrows, hrows = [], [], []
    rng_noise = np.random.default_rng(0)
    for held, targets in GROUPS.items():
        for t in targets:
            xy, P0_, seq = data[t]
            for split in range(SPLITS):
                pool = w6.one_per_sequence(seq, np.random.default_rng(1000 * t + split))
                cal, test = np.arange(F, F + C), np.arange(F + C, len(pool))
                pred = lookup_pred(xy, P0_, pool[:F], pool)
                for t_, fl in variants:
                    S = score(labels_of(powers(t, fl)[pool], TOLS[t_]), pred)
                    kl = quant(S[cal])
                    kl = 64 if np.isinf(kl) else kl
                    kb = 64 if np.isinf(borrowed[held, t_, fl]) else borrowed[held, t_, fl]
                    for rule, k in (("local", kl), ("borrowed", kb)):
                        miss = S[test] > k
                        rows.append([held, t, split, t_, fl, rule, float(miss.mean()), float(k), len(test)])
                        if t_ == "1dB" and fl == "raw":
                            seqrows += [[held, t, int(seq[pool[u]]), rule, bool(m)] for u, m in zip(test, miss)]
                # C4 headroom (1 dB, raw)
                Pp = P0_[pool]
                good = labels_of(Pp, TOLS["1dB"])
                db = 10 * np.log10(np.maximum(Pp, 1e-12))
                rankers = {"lookup": pred}
                for sg in SIGMAS:
                    rankers[f"oracle_s{sg}"] = db + rng_noise.normal(0, sg, db.shape)
                for name, pr in rankers.items():
                    S = score(good, pr)
                    kl = quant(S[cal])
                    size = np.full(len(test), 64) if np.isinf(kl) else np.full(len(test), int(kl))
                    succ, reads = cs.search_table(Pp, pr, 4, 1)
                    ks, K = cs.kstar(succ)
                    q = cs.quantile(ks[cal] - 1, ALPHA)
                    m_s, r_s, _ = cs.evaluate(succ[test], reads[test], None if np.isinf(q) else cs.k_of(q, np.ones(len(test)), K))
                    top1 = good[np.arange(len(pool)), pr.argmax(1)][test]
                    hrows.append([held, t, split, name, float(top1.mean()), float((S[test] > size).mean()),
                                  float(size.mean()), float(m_s.mean()), float(r_s.mean()), len(test)])
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="group scenario split tol floor rule miss k n".split())
    df.to_csv(HERE / "results_c2.csv.gz", index=False)
    hd = pd.DataFrame(hrows, columns="group scenario split ranker top1 list_miss list_size search_miss search_reads n".split())
    hd.to_csv(HERE / "results_c4.csv.gz", index=False)
    sq = pd.DataFrame(seqrows, columns="group scenario seq rule miss".split())

    out = c1 + [""] + c5 + ["", f"Noise floors (median per-sample weakest beam): " +
                             ", ".join(f"{i}: {floors[i]:.4g}" for i in SCEN), ""]

    # C2
    out.append("C2 robustness (lookup, 6+9): miss (MC SE) per group; A2 = borrowed > a+2SE in >=1 group; A3 = local <= a+2SE all")
    w = df.assign(wm=df.miss * df.n)
    g = w.groupby(["group", "split", "tol", "floor", "rule"])[["wm", "n", "k"]].agg({"wm": "sum", "n": "sum", "k": "mean"}).reset_index()
    g["miss"] = g.wm / g.n
    allok = True
    for t_, fl in variants:
        x = g[(g.tol == t_) & (g.floor == fl)]
        a2 = a3 = 0
        parts = []
        for grp in GROUPS:
            lo = x[(x.group == grp) & (x.rule == "local")]
            bo = x[(x.group == grp) & (x.rule == "borrowed")]
            ml, sl = mc(lo.miss)
            mb, sb = mc(bo.miss)
            a3 += ml <= ALPHA + 2 * sl
            a2 += mb > ALPHA + 2 * sb
            parts.append(f"{grp}: local {ml:.3f}({sl:.3f}) k {lo.k.mean():.1f} | borrowed {mb:.3f}({sb:.3f}) k {bo.k.mean():.0f}")
        ok = a2 >= 1 and a3 == 3
        allok &= ok
        out.append(f"  {t_:5s} {fl:5s}: A2 {'holds' if a2 >= 1 else 'FAILS'} ({a2}/3), A3 {'holds' if a3 == 3 else 'FAILS'} ({a3}/3)")
        out += [f"      {p}" for p in parts]
    out.append(f"  => claims robust in all 6 variants: {'YES' if allok else 'NO'}")

    # C3
    out.append("\nC3 sequence-level bootstrap, 1 dB raw (95% interval of group miss; 2,000 draws, seed 0)")
    rb = np.random.default_rng(0)
    a2b = a3b = 0
    for grp in GROUPS:
        for rule in ("local", "borrowed"):
            x = sq[(sq.group == grp) & (sq.rule == rule)].groupby(["scenario", "seq"]).miss.agg(["sum", "count"]).reset_index()
            s_, c_ = x["sum"].to_numpy(float), x["count"].to_numpy(float)
            point = s_.sum() / c_.sum()
            bs = []
            for _ in range(2000):
                j = rb.integers(0, len(x), len(x))
                bs.append(s_[j].sum() / c_[j].sum())
            lo, hi = np.percentile(bs, [2.5, 97.5])
            if rule == "local":
                a3b += hi <= ALPHA + 0.03
            else:
                a2b += lo > ALPHA
            out.append(f"  {grp} {rule:8s}: {point:.3f} [{lo:.3f}, {hi:.3f}]  ({len(x)} sequences)")
    out.append(f"  A2 by interval: {'holds' if a2b >= 1 else 'FAILS'} ({a2b}/3); A3 by interval: {'holds' if a3b == 3 else 'FAILS'} ({a3b}/3)")

    # C4
    out.append("\nC4 headroom (1 dB raw, 6+9): top-1 acc / list miss, size / search (4,1) miss, readings; reference free_src 12/14/14")
    hg = hd.assign(**{c: hd[c] * hd.n for c in ("top1", "list_miss", "list_size", "search_miss", "search_reads")})
    hg = hg.groupby(["group", "split", "ranker"]).sum(numeric_only=True).reset_index()
    for c in ("top1", "list_miss", "list_size", "search_miss", "search_reads"):
        hg[c] = hg[c] / hg.n
    hm = hg.groupby(["group", "ranker"])[["top1", "list_miss", "list_size", "search_miss", "search_reads"]].mean()
    for grp in GROUPS:
        for name in ["lookup"] + [f"oracle_s{s}" for s in SIGMAS]:
            r = hm.loc[(grp, name)]
            out.append(f"  {grp} {name:11s}: top1 {r.top1:.2f} | list {r.list_miss:.3f} / {r.list_size:5.1f} | search {r.search_miss:.3f} / {r.search_reads:5.1f}")
    gate_groups = 0
    detail = []
    for grp in GROUPS:
        base = hm.loc[(grp, "lookup")].top1
        okk = [s for s in SIGMAS if hm.loc[(grp, f"oracle_s{s}")].top1 <= base + 0.15
               and hm.loc[(grp, f"oracle_s{s}")].search_reads <= 0.8 * REF_FREE[grp]]
        gate_groups += bool(okk)
        detail.append(f"{grp}: qualifying sigmas {okk}")
    out.append(f"  D7 gate (oracle within +15 pts top-1 of lookup gives >=20% fewer readings than free_src, >=2 groups): "
               f"{'PASS -> pilot D7' if gate_groups >= 2 else 'FAIL -> no big training on this hardware'} ({gate_groups}/3; {'; '.join(detail)})")
    out.append(f"\nRuntime {time.time() - t0:.0f} s")
    text = "\n".join(out) + "\n"
    (HERE / "summary.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()

"""Review 3 follow-up, part E (EXPLORATORY). Rules: PROTOCOL.md section E. Run: python3 BM/REVIEW3/followup.py"""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

import numpy as np
import pandas as pd
import torch

import stress
from stress import HERE, B, NONB, SPL, e1, e4

KS = (0, 1, 2, 4, 6, 8, 9)


def job(g):
    torch.set_num_threads(1)
    dev = g in e4.DEV
    T = e4.dev_tower(g) if dev else e4.ca_tower(g)
    P, key, drives = T["power"], T["seq_key"], T["drives"]
    src = np.concatenate([e4.dev_tower(h)["power"] for h in e4.DEV if h != g])
    feats, heads, _ = e4.pretrain_feats(src, P)
    thr = P.max(1) * 10 ** -0.1
    code = (list(e4.DEV) + list(e4.CA_TOWERS)).index(g)
    des = [e1.designs(key, None, drives, None, np.random.default_rng([778_000 + s, code]), "R") for s in range(SPL)]
    W, b = e4.finetune(feats, heads, np.stack([d[0] for d in des]), P.argmax(1))
    raw = {}
    for sd in e1.MODEL_SEEDS:
        o = np.argsort(-(feats[sd] @ heads[sd][0].numpy() + heads[sd][1].numpy())[:, NONB], 1, kind="stable")
        cm = e1.served_curve(P, B, NONB, o)
        raw[sd] = cm, e1.scores(cm, thr)
    rows, curve = {"FT": [], "NO-FT": []}, {"FT": np.zeros(len(KS)), "NO-FT": np.zeros(len(KS))}
    ntot = 0
    for s in range(SPL):
        cal, te = des[s][1][49]
        ft = e1.scores(e1.served_curve(P, B, NONB, e4.order_of(feats, W, b, s)), thr)
        ntot += len(te)
        for m, S in (("FT", ft), ("NO-FT", raw[s % 3][1])):
            K = e1.conf_K(S[cal], .02, 56)
            rows[m].append(((S[te] > K).sum(), len(te), K))
            curve[m] += [(S[te] > k).sum() for k in KS]
    L = []
    for m in rows:
        a = np.array(rows[m], float)
        L.append(f"E1 {g:3s} {m:5s} fixed-K miss at readings " + ", ".join(f"{8 + k}: {c / ntot:.4f}" for k, c in zip(KS, curve[m])))
        L.append(f"E2 {g:3s} {m:5s} conformal K: miss {a[:, 0].sum() / a[:, 1].sum():.4f}, readings {8 + a[:, 2].mean():.2f}, "
                 f"P(draw > .04) {(a[:, 0] / a[:, 1] > .04).mean():.3f}")
    ev = P[:, ::4].max(1) < thr
    rng = np.random.default_rng(1)
    rnd = np.mean([[p[np.r_[B, rng.choice(NONB, 8, replace=False)]].max() < t for p, t in zip(P, thr)] for _ in range(3)])
    L.append(f"E3 {g:3s} EVEN16 miss {ev.mean():.4f}; RAND8 miss {rnd:.4f}")
    q = np.digitize(P.max(1), np.quantile(P.max(1), [.25, .5, .75]))
    L.append(f"E5 {g:3s} by peak-power quartile: median peak " + ", ".join(f"{np.median(P.max(1)[q == i]):.3f}" for i in range(4))
             + "; median weakest beam " + ", ".join(f"{np.median(P.min(1)[q == i]):.3f}" for i in range(4))
             + "; median beam 32+ away from peak " + ", ".join(
                 f"{np.median([np.median(np.delete(p, range(max(0, p.argmax() - 16), min(64, p.argmax() + 17)))) for p in P[q == i]]):.3f}" for i in range(4)))
    if not dev:
        r = pd.read_csv(HERE.parent / "E4/results.csv.gz")
        r = r[(r.tower == g) & (r.arm == "T") & (r.method == "P")]
        ag = r.groupby("drive")[["n", "m1", "reads"]].sum() / r.draw.nunique()
        td = ag.index.to_numpy()
        fns = {"BIN": lambda p: stress.binary(p, False), "C5": lambda p: stress.coarse(p, 5, 2), "C6": lambda p: stress.coarse(p, 6, 3)}
        W_ = np.random.default_rng(2).integers(0, len(td), (10000, len(td)))
        sel = {d: np.flatnonzero(key == d) for d in td}
        L.append(f"E4 {g:3s} P       miss {ag.m1.sum() / ag.n.sum():.4f} reads {ag.reads.sum() / ag.n.sum():.2f}")
        for k in ("BIN", "C5", "C6", "EVEN16"):
            mm, rr = np.zeros(len(td)), np.zeros(len(td))
            for j, d in enumerate(td):
                for i in sel[d]:
                    if k == "EVEN16":
                        mm[j] += ev[i]
                        rr[j] += 16
                    else:
                        x = fns[k](P[i])
                        mm[j] += P[i][x.best()] < thr[i]
                        rr[j] += len(x.seen)
            n = ag.n.to_numpy()
            diff = (ag.m1.to_numpy() - mm)
            lo, hi = np.percentile(diff[W_].sum(1) / n[W_].sum(1), [2.5, 97.5])
            L.append(f"E4 {g:3s} {k:7s} miss {mm.sum() / n.sum():.4f} reads {rr.sum() / n.sum():.2f}; P minus {k} miss "
                     f"{diff.sum() / n.sum():+.4f} [{lo:+.4f},{hi:+.4f}] (drives only)")
    return L


if __name__ == "__main__":
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as ex:
        L = [x for r in ex.map(job, ("CA1", "CA2", "A", "B", "E")) for x in r]
    txt = "EXPLORATORY follow-up, Review 3 part E. CA1, CA2 = College Ave, post hoc descriptive.\n" + "\n".join(sorted(L)) + "\n"
    (HERE / "followup.txt").write_text(txt)
    print(txt)

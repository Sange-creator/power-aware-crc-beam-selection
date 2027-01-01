"""E9: compare the saved learners with the 925 simple searches. Rules: BM/E9/PROTOCOL.md sections 3-6.
Run after learners.py: python3 BM/E9/compare.py"""
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

import numpy as np
import pandas as pd

import learners as L9
from learners import HERE, LSPL, OUT, e1, e8

SPL, BOOT, ALPHA, N, KS = e8.SPL, e8.BOOT, e8.ALPHA, e8.N, np.arange(1, 13)


def load(g):
    D = {}
    for a in L9.JOBS:
        if a[0] == g:
            z = np.load(OUT / f"{g}_{a[1]}_{a[2].replace('/', '-')}_{a[3]}.npz")
            D.update({n: z[n] for n in z.files})
    return D


def nB(name):
    return len(L9.grid(re.search(r"\d+/\d", name)[0])[0])


def served(P, B, order):
    v = np.concatenate([P[:, B].max(1)[:, None], np.take_along_axis(P, order.astype(int), 1)], 1)
    return np.maximum.accumulate(v, 1)


def prep(g):
    """Per-drive miss counts of everything, for both arms."""
    P, sc, key = e8.tower(g)
    drives = np.unique(key)
    col, nd = np.searchsorted(drives, key), len(drives)
    thr, (_, tb) = P.max(1) * e8.THR, e1.snr_bins(P)
    D, early = load(g), L9.early_of(sc, key)
    per = lambda m, w=None: np.bincount(col if w is None else col[w], m if w is None else m[w], nd)  # noqa: E731
    names, SM, SR, SB = [], [], [], []
    for n, v, k in e8.searches(P):
        m = (v < thr).astype(float)
        names.append(n), SM.append(per(m)), SR.append(per(k.astype(float))), SB.append([per(m, tb == b) for b in range(3)])
    r = dict(g=g, nd=nd, cnt=np.bincount(col, minlength=nd).astype(float), names=names, SM=np.array(SM), SR=np.array(SR), SB=np.array(SB),
             NB=np.array([per(np.ones(len(P)), tb == b) for b in range(3)]), fix={}, fixb={}, ceil={}, arm={})
    S = {}
    for n, o in D.items():
        if n.startswith("LOCAL"):
            continue
        B = L9.grid("8/0" if n.startswith("check") else re.search(r"\d+/\d", n)[0])[0]
        assert o.shape == (len(P), 64 - len(B))
        S[n] = (served(P, B, o) < thr[:, None]).sum(1)
        if n.startswith("check"):
            continue
        r["ceil" if n.startswith("CEIL") else "fix"][n] = np.array([per((S[n] > k).astype(float)) for k in range(13)])
        r["fixb"][n] = np.array([[per((S[n] > k).astype(float), tb == b) for b in range(3)] for k in range(13)])
    learn = [n for n in S if not n.startswith(("check", "CEIL"))]
    for arm in e1.ARMS:
        T, X, K = np.zeros((SPL, nd)), {n: np.zeros((SPL, nd)) for n in learn + ["U"]}, {n: np.zeros(SPL) for n in learn + ["U"]}
        for s in range(SPL):
            cal, te = e1.designs(key, None, drives, early, np.random.default_rng([e8.SEED + s, e1.TOWERS.index(g), e1.ARMS.index(arm)]), arm)[1][N]
            T[s, np.unique(col[te])] = 1
            for n in X:
                sc_ = S[f"check{s % 3}"] if n == "U" else S[n]
                k = K[n][s] = e1.conf_K(sc_[cal], ALPHA, 64 - (8 if n == "U" else nB(n)))
                X[n][s] = np.bincount(col[te], sc_[te] > k, nd)
        loc = {n.rsplit(" arm", 1)[0]: v for n, v in D.items() if n.startswith("LOCAL") and n.endswith(arm)}
        r["arm"][arm] = dict(T=T, X=X, K=K, loc=loc)
    return r


# ------------------------------------------------------------------ savings
def need(sm, sr, m):
    """Fewest readings among simple searches with miss <= m (inf if none)."""
    o = np.argsort(sm, kind="stable")
    j = np.searchsorted(sm[o], np.asarray(m) + 1e-12, side="right")
    return np.concatenate([[np.inf], np.minimum.accumulate(sr[o])])[j]


def pick(miss, reads, cap, sm, sr):
    sav = np.where(miss <= cap + 1e-12, need(sm, sr, miss) - reads, -np.inf)
    return np.lexsort((miss, -sav))[0], sav


class Tower:
    """All learner choices of one tower and arm; point() and boot() share one formula."""

    def __init__(s, r, arm):
        s.r, a = r, r["arm"][arm]
        s.T, s.wt, s.c = a["T"], a["T"].sum(0), np.flatnonzero(a["T"].sum(0) > 0)
        fx = [n for n in r["fix"]]
        s.fF = np.concatenate([r["fix"][n][KS] for n in fx])
        s.loc = [(n, a["loc"][n][KS]) for n in a["loc"]]
        s.cal = [n for n in a["X"] if n != "U"]
        s.X, s.K, s.U = a["X"], a["K"], (a["X"]["U"], a["K"]["U"])
        s.choices = ([(n, "fixed", k) for n in fx for k in KS] + [(n, "fixed", k) for n, _ in s.loc for k in KS] + [(n, "calibrated", 0) for n in s.cal])
        s.reads0 = np.array([nB(n) + k for n, t, k in s.choices], float)
        NT = s.T * r["cnt"]
        s.NT = NT
        s.cap = np.full(len(s.choices), 0.02)
        for i, n in enumerate(s.cal):
            s.cap[len(s.choices) - len(s.cal) + i] += 2 * e1.ratio_mcse(s.X[n].sum(1), NT.sum(1))

    def eval(s, cs, ds, cl):
        """cs: split weights (SPL), ds: drive weights, cl: weights of LOCAL's own splits."""
        q = (cs @ s.T) * ds
        den = q @ s.r["cnt"]
        ql = ((cl @ s.T[:LSPL]) * ds) @ s.r["cnt"]
        m = [s.fF @ q / den] + [np.einsum("s,ksd,d->k", cl, v, ds) / ql for _, v in s.loc]
        nt = s.NT @ ds
        cm = np.array([cs @ (s.X[n] @ ds) for n in s.cal]) / den
        rd = s.reads0.copy()
        rd[-len(s.cal):] += np.array([(cs * s.K[n]) @ nt for n in s.cal]) / den
        return np.concatenate(m + [cm]), rd, s.r["SM"] @ q / den, s.r["SR"] @ q / den


def boot(a):
    r, arm = a
    t, c = Tower(r, arm), None
    c = t.c
    C, W = e1.boot_draws(SPL, len(c), np.random.default_rng([149_000, e1.TOWERS.index(r["g"]), e1.ARMS.index(arm)]), BOOT)
    CL, _ = e1.boot_draws(LSPL, 2, np.random.default_rng([149_001, e1.TOWERS.index(r["g"]), e1.ARMS.index(arm)]), BOOT)
    i0, _ = pick(*t.eval(np.ones(SPL), np.ones(r["nd"]), np.ones(LSPL))[:2], t.cap, *t.eval(np.ones(SPL), np.ones(r["nd"]), np.ones(LSPL))[2:])
    best, own, miss, tgt = np.zeros(BOOT), np.zeros(BOOT), np.zeros(BOOT), np.zeros((2, BOOT))
    for b in range(BOOT):
        d = np.zeros(r["nd"])
        d[c] = W[b]
        m, rd, sm, sr = t.eval(C[b], d, CL[b])
        best[b] = pick(m, rd, t.cap, sm, sr)[1].max()
        own[b], miss[b] = need(sm, sr, m[i0]) - rd[i0], m[i0]
        for x, lim in enumerate((0.02, 0.01)):
            j, q = at_target(m, rd, sm, sr, lim)
            tgt[x, b] = sr[q] - rd[j]
    return r["g"], arm, best, own, miss, tgt


def at_target(m, rd, sm, sr, lim):
    """Section 10: fewest readings with miss <= lim, learner and simple (indices)."""
    f = lambda a, b: np.lexsort((a, np.where(a <= lim + 1e-12, b, np.inf)))[0]  # noqa: E731
    return f(m, rd), f(sm, sr)


def label(c):
    return f"{c[0]}, {'K=' + str(c[2]) if c[1] == 'fixed' else 'calibrated'}"


def extra_kpis(g, c, simple, wt):
    """Winner and its matched simple search at 1/2/3 dB, raw and floor-subtracted (all test weights)."""
    P, sc, key = e8.tower(g)
    w = wt[np.searchsorted(np.unique(key), key)]
    w = w / w.sum()
    out = {"simple": next(v for n, v, _ in e8.searches(P) if n == simple)}
    if c[1] == "fixed" and not c[0].startswith("LOCAL"):
        B = L9.grid(re.search(r"\d+/\d", c[0])[0])[0]
        out["learner"] = served(P, B, load(g)[c[0]])[:, c[2]]
    f, top = P.min(1), P.max(1)
    return "; ".join(f"{n}: " + " ".join(f"{x}dB {w @ (v < top * 10 ** (-x / 10)):.4f}/{w @ ((v - f) < (top - f) * 10 ** (-x / 10)):.4f}" for x in (1, 2, 3))
                     for n, v in out.items())


def main():
    t0 = time.time()
    ctx = get_context("spawn")
    with ProcessPoolExecutor(3, mp_context=ctx) as ex:
        R = {r["g"]: r for r in ex.map(prep, e1.TOWERS)}
    with ProcessPoolExecutor(4, mp_context=ctx) as ex:
        BT = {(g, arm): x for g, arm, *x in ex.map(boot, [(R[g], arm) for g in R for arm in e1.ARMS])}
    L, rows, win = ["E9 stronger learners vs the 925 simple searches. MEASURED DEVELOPMENT DATA (SIM group pretrained on SIMULATED data).", ""], [], {}
    for arm in e1.ARMS:
        TW = {g: Tower(R[g], arm) for g in R}
        EV = {g: t.eval(np.ones(SPL), np.ones(R[g]["nd"]), np.ones(LSPL)) for g, t in TW.items()}
        L.append(f"=== Arm {arm} ===")
        for g, t in TW.items():
            r, (m, rd, sm, sr) = R[g], EV[g]
            nt = t.NT.sum(1)
            um, ur = t.U[0].sum() / nt.sum(), 8 + (t.U[1] * nt).sum() / nt.sum()
            i, sav = pick(m, rd, t.cap, sm, sr)
            best, own, bm, tgt = BT[g, arm]
            lo, hi = np.percentile(best, [2.5, 97.5])
            win[arm, g] = sav[i] >= 2 and lo > 0
            si = e8.best(sm, sr, m[i])
            L.append(f"{g}: check E8 U {um:.4f} / {ur:.2f}; {len(t.choices)} learner choices, {np.isfinite(sav).sum()} meet the miss limit")
            L.append(f"   BEST LEARNER {label(t.choices[i])}: miss {m[i]:.4f} [{np.percentile(bm, 2.5):.4f},{np.percentile(bm, 97.5):.4f}] readings {rd[i]:.2f}"
                     f" | simple {r['names'][si]} miss {sm[si]:.4f} readings {sr[si]:.2f} | SAVING {sav[i]:+.2f} [{lo:+.2f},{hi:+.2f}] (this pair kept fixed [{np.percentile(own, 2.5):+.2f},{np.percentile(own, 97.5):+.2f}])"
                     f" -> {'LEARNER WIN' if win[arm, g] else 'no win'}")
            for x, lim in enumerate((0.02, 0.01)):
                j, q = at_target(m, rd, sm, sr, lim)
                L.append(f"   AT TARGET {lim}: learner {label(t.choices[j])} miss {m[j]:.4f} readings {rd[j]:.2f} | simple {r['names'][q]} miss {sm[q]:.4f} readings {sr[q]:.2f}"
                         f" | saving {sr[q] - rd[j]:+.2f} [{np.percentile(tgt[x], 2.5):+.2f},{np.percentile(tgt[x], 97.5):+.2f}]")
            for lab, sel in (("fixed", [c[1] == "fixed" and not c[0].startswith("LOCAL") for c in t.choices]), ("calibrated", [c[1] != "fixed" for c in t.choices]),
                             ("LOCAL", [c[0].startswith("LOCAL") for c in t.choices]), ("SEQ", [c[0].startswith("SEQ") for c in t.choices]),
                             ("SIM", [c[0].startswith("SIM") for c in t.choices]), ("PEAK", [c[0].startswith("PEAK") for c in t.choices]), ("TREE", [c[0].startswith("TREE") for c in t.choices])):
                v = np.where(sel, sav, -np.inf)
                j = np.lexsort((m, -v))[0]
                L.append(f"   best {lab}: " + (f"{label(t.choices[j])} miss {m[j]:.4f} readings {rd[j]:.2f} saving {v[j]:+.2f}" if np.isfinite(v[j]) else "none meets the miss limit"))
            q = t.wt / (t.wt @ r["cnt"])
            for n, v in r["ceil"].items():
                cm = v @ q
                sv = np.where(cm <= 0.02, need(sm, sr, cm) - (nB(n) + np.arange(13)), -np.inf)
                j = sv.argmax()
                L.append(f"   ceiling {n} (trained on this tower, not deployable): " + (f"K={j} miss {cm[j]:.4f} readings {nB(n) + j} saving {sv[j]:+.2f}" if np.isfinite(sv[j]) else "none"))
            ok = np.array([c[1] == "fixed" for c in t.choices])
            L.append("   lowest miss at readings, learner / simple: " + ", ".join(f"{b}: {m[ok & (rd <= b)].min():.4f}/{sm[sr <= b + 1e-9].min():.4f}" for b in range(8, 21)))
            ch = t.choices[i]
            if arm == "R":
                L.append("   raw / floor-subtracted miss, " + extra_kpis(g, ch, r["names"][si], t.wt))
                if ch[1] == "fixed" and ch[0] in r["fixb"]:
                    for b in range(3):
                        dn = r["NB"][b] @ t.wt
                        a, x = r["fixb"][ch[0]][ch[2], b] @ t.wt / dn, r["SB"][:, b] @ t.wt / dn
                        L.append(f"   true SNR bin {('<3', '3-6', '>=6')[b]} dB: learner miss {a:.4f}, saving {need(x, sr, a) - rd[i]:+.2f}")
            rows.append(pd.DataFrame([dict(arm=arm, tower=g, learner=c[0], rule=c[1], k=c[2], miss=a, reads=b, saving=v) for c, a, b, v in zip(t.choices, m, rd, sav)]))
        L.append("Deployable (chosen on the other two towers, miss <= 0.02 at both, fewest readings):")
        for g in R:
            o = [h for h in R if h != g]
            txt = []
            for lab, a, b, nm in (("learner", 0, 1, [label(c) for c in TW[g].choices]), ("simple", 2, 3, R[g]["names"])):
                mx = np.maximum(EV[o[0]][a], EV[o[1]][a])
                j = np.lexsort((mx, np.where(mx <= 0.02, (EV[o[0]][b] + EV[o[1]][b]) / 2, np.inf)))[0]
                txt.append(f"{lab} {nm[j]}: miss {EV[g][a][j]:.4f} readings {EV[g][b][j]:.2f}" if mx[j] <= 0.02 else f"{lab}: none qualifies")
            L.append(f"   {g}: " + " | ".join(txt))
        for lab, a, b, nm in (("learner", 0, 1, [label(c) for c in TW["A"].choices]), ("simple", 2, 3, R["A"]["names"])):
            mx, rx = np.max([EV[g][a] for g in R], 0), np.max([EV[g][b] for g in R], 0)
            j = np.lexsort((mx, np.where(mx <= 0.02, rx, np.inf)))[0]
            L.append(f"   one {lab} for all three towers (chosen with hindsight): {nm[j]} worst miss {mx[j]:.4f}, most readings {rx[j]:.2f}")
        L.append("")
    d = pd.concat(rows, ignore_index=True)
    d.to_csv(HERE / "results.csv.gz", index=False)
    core = d[(d.arm == "R") & (d.rule == "fixed") & d.learner.str.match(r"^\d")].copy()
    core["nb"] = core.learner.map(nB)
    core = core[core.nb + core.k == 13]
    for i, n in enumerate(("pattern", "size", "goal")):
        core[n] = core.learner.str.split().str[i]
    core["aug"] = core.learner.str.contains("aug")
    L.append("Core family, mean miss at 13 readings (arm R):")
    for n in ("pattern", "size", "goal", "aug"):
        L += ["   " + n + ": " + "; ".join(f"{v} " + "/".join(f"{x:.4f}" for x in row) for v, row in core.pivot_table(index=n, columns="tower", values="miss").iterrows()) + "  (A/B/E)"]
    w = [g for g in R if win["R", g]]
    L.append(f"\nOUTCOME: learner win at {w or 'no tower'} -> {'1 MESSAGE WRONG' if len(w) == 3 else '2 IT DEPENDS' if w else '3 MESSAGE HOLDS'} (arm T: {[g for g in R if win['T', g]]})")
    L.append(f"Runtime of the comparison {time.time() - t0:.0f} s.")
    (HERE / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit("no options")
    main()

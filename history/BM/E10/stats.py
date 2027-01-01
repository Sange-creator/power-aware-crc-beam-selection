"""E10 tests and tables from the saved counts. Rules: BM/E10/PROTOCOL.md sections 4-8.
Run after e10.py: python3 BM/E10/stats.py"""
import re

import numpy as np
import pandas as pd

import e10
from e10 import ALPHAS, DRAWS, HERE, OUT, RULES, SIG, SMOKE, SPL, TOLS, L9, e1

BOOT = 1000
DEST = OUT if SMOKE else HERE
PRIM = SIG.index(float(re.search(r"PRIMARY SIGMA ([\d.]+)", (HERE / "n0.txt").read_text())[1]))
ALL = RULES + ("BOR",)
TD = (np.arange(SPL) + 6) % DRAWS  # test draw of each split


def load():
    R = {}
    for g in e1.TOWERS:
        for p in L9.PAT:
            z = dict(np.load(OUT / f"{g}_{p.replace('/', '-')}.npz"))
            r = R.setdefault(g, dict(T=z["T"], cnt=z["cnt"].astype(float), L={}))
            assert np.array_equal(r["T"], z["T"])
            for i, n in enumerate(z["names"]):
                r["L"][str(n)] = dict(C=z["C"][i], K=z["K"][i].astype(int), loss=z["loss"][i], nB=int(z["nB"]))
            if "ref" in z:
                r["ref"] = z["ref"]
    return R


def curve(r, n, si, ti):
    return r["L"][n]["C"][si, :, ti].sum((0, 2)) / (DRAWS * r["cnt"].sum())


def lists(R, g, n, si, ti, qi, ai):
    """K per split for every rule."""
    out = {ru: R[g]["L"][n]["K"][si, ri, ti, qi, ai] for ri, ru in enumerate(RULES)}
    c = np.maximum(*[curve(R[h], n, si, ti) for h in R if h != g])
    ok = np.flatnonzero(c <= ALPHAS[qi] + 1e-12)
    out["BOR"] = np.full(SPL, ok[0] if len(ok) else 64 - R[g]["L"][n]["nB"])
    return out


def evaluate(R, g, n, si, ti, qi, ai, view=None):
    r, l = R[g], R[g]["L"][n]
    T = r["T"][ai].astype(float)
    nt = T @ r["cnt"]
    out = {}
    for ru, k in lists(R, g, n, si, ti, qi, ai).items():
        X = l["C"][si, TD, ti if view is None else view, k] * T
        out[ru] = dict(X=X, miss=X.sum() / nt.sum(), se=e1.ratio_mcse(X.sum(1), nt), reads=l["nB"] + (k * nt).sum() / nt.sum(),
                       full=(k == 64 - l["nB"]).mean(), bad=(X.sum(1) / nt > 0.04).mean(), loss=(l["loss"][si][k] * nt).sum() / nt.sum())
    return out


def main():
    R = load()
    nets = [n for n in R["A"]["L"] if not n.startswith("interp")]
    assert len(nets) == 24
    rows, S = [], {}
    for ai, arm in enumerate(e1.ARMS):
        for si, sd in enumerate(SIG):
            for ti, tol in enumerate(TOLS):
                for qi, al in enumerate(ALPHAS):
                    if (ti or qi) and (ai or si not in (0, PRIM, 3)):
                        continue
                    for g in R:
                        E = {n: evaluate(R, g, n, si, ti, qi, ai) for n in R[g]["L"]}
                        for n in E:
                            rows += [dict(arm=arm, sigma=sd, tol=tol, alpha=al, tower=g, learner=n, rule=ru, **{k: v for k, v in e.items() if k != "X"}) for ru, e in E[n].items()]
                        nt = R[g]["T"][ai] @ R[g]["cnt"]
                        for ru in ALL:
                            Xm = np.mean([E[n][ru]["X"] for n in nets], 0)
                            m = np.array([E[n][ru]["miss"] for n in nets])
                            se = np.array([E[n][ru]["se"] for n in nets])
                            S[arm, sd, tol, al, g, ru] = dict(X=Xm, mean=Xm.sum() / nt.sum(), se=e1.ratio_mcse(Xm.sum(1), nt), worst=m.max(), over=int((m > al + 2 * se).sum()),
                                                              reads=np.median([E[n][ru]["reads"] for n in nets]), full=np.mean([E[n][ru]["full"] for n in nets]),
                                                              bad=np.mean([E[n][ru]["bad"] for n in nets]), loss=np.mean([E[n][ru]["loss"] for n in nets]))
    d = pd.DataFrame(rows)
    d.to_csv(DEST / "results.csv.gz", index=False)
    s0 = SIG[PRIM]
    L = [f"E10. MEASURED DEVELOPMENT DATA with computer-added reading noise. 24 networks, {SPL} splits. Primary sigma {s0} dB."
         + (" SMOKE RUN ON SHUFFLED POWERS." if SMOKE else ""), ""]

    def line(k):
        v = S[k]
        return (f"mean miss {v['mean']:.4f} (se {v['se']:.4f}), worst network {v['worst']:.4f}, over target {v['over']}/24, median readings {v['reads']:.1f}, "
                f"reads everything {v['full']:.0%}, runs above 0.04 {v['bad']:.0%}, mean loss {v['loss']:.3f} dB")
    H1, H3 = {}, {}
    for arm in e1.ARMS:
        for sd in SIG:
            L.append(f"=== arm {arm}, sigma {sd}{' (PRIMARY)' if sd == s0 and arm == 'R' else ''}, 1 dB, target 0.02 ===")
            for ru in ALL:
                for g in R:
                    ci = ""
                    if sd == s0:
                        X, T = S[arm, sd, 1, 0.02, g, ru]["X"], R[g]["T"][e1.ARMS.index(arm)] * R[g]["cnt"]
                        c = np.flatnonzero(T.sum(0))
                        _, lo, hi = e1.boot(X[:, c], T[:, c], *e1.boot_draws(SPL, len(c), np.random.default_rng([153_000, e1.TOWERS.index(g)]), BOOT))
                        ci = f" CI [{lo:.4f},{hi:.4f}]"
                    L.append(f"{ru:9s} {g}: {line((arm, sd, 1, 0.02, g, ru))}{ci}")
                v = [S[arm, sd, 1, 0.02, g, ru] for g in R]
                H1[arm, sd, ru] = all(x["mean"] <= 0.02 + 2 * x["se"] and x["worst"] <= 0.03 for x in v)
                H3[arm, sd, ru] = all(x["reads"] <= 20 for x in v)
            L.append("   safe (H1 rule): " + ", ".join(f"{ru} {'yes' if H1[arm, sd, ru] else 'no'}" for ru in ALL)
                     + " | median readings <= 20 everywhere: " + ", ".join(f"{ru} {'yes' if H3[arm, sd, ru] else 'no'}" for ru in ALL)
                     + " | towers where borrowing is unsafe: " + (", ".join(g for g in R if S[arm, sd, 1, 0.02, g, "BOR"]["over"] >= 6) or "none"))
            L.append("")
    L.append("=== Other tolerances and targets, arm R ===")
    for sd in dict.fromkeys((0.0, s0, 0.3)):
        for tol in TOLS:
            for al in ALPHAS:
                if tol > 1 or al > 0.02:
                    for ru in ("C1", "C2", "C3", "BOR"):
                        L.append(f"sigma {sd} tol {tol} dB target {al} {ru:3s}: " + " | ".join(
                            f"{g} mean {S['R', sd, tol, al, g, ru]['mean']:.4f} worst {S['R', sd, tol, al, g, ru]['worst']:.4f} over {S['R', sd, tol, al, g, ru]['over']} readings {S['R', sd, tol, al, g, ru]['reads']:.1f}" for g in R))
    L.append("\n=== What C1 thinks against the truth (mean over 24 networks, arm R) ===")
    for si, sd in enumerate(SIG):
        L.append(f"sigma {sd}: " + " | ".join(f"{g} measured {np.mean([evaluate(R, g, n, si, 0, 0, 0, 3)['C1']['miss'] for n in nets]):.4f} true {S['R', sd, 1, .02, g, 'C1']['mean']:.4f}" for g in R))
    L.append("\n=== No training (all samples; calibrated: arm R) ===")
    for si, sd in enumerate(SIG):
        L.append(f"sigma {sd}: " + " | ".join(f"{g} every 4th +-2 (20 readings) {R[g]['ref'][0, si].sum() / DRAWS / R[g]['cnt'].sum():.4f}, 13-reading search {R[g]['ref'][1, si].sum() / DRAWS / R[g]['cnt'].sum():.4f}, "
                                              f"full sweep {curve(R[g], nets[0], si, 0)[-1]:.4f}" for g in R))
        for n in ("interp 6/1", "interp 8/3"):
            for ru in ("C1", "C2", "C3", "BOR"):
                q = d[(d.arm == "R") & (d.sigma == sd) & (d.tol == 1) & (d.alpha == .02) & (d.learner == n) & (d.rule == ru)].set_index("tower")
                L.append(f"   {n} {ru}: " + " | ".join(f"{g} miss {q.miss[g]:.4f} readings {q.reads[g]:.1f}" for g in R))
    L.append("\n=== Checks ===")
    same = all(np.array_equal(v["K"][0, 0], v["K"][0, ri]) for g in R for v in R[g]["L"].values() for ri in range(4))
    L.append(f"1a. sigma 0: C0, C1, C2, C3 give the same K: {same}")
    if not SMOKE:
        o = pd.read_csv(HERE.parent / "E9" / "results.csv.gz")
        o = o[(o.arm == "R") & (o.rule == "calibrated")].set_index(["tower", "learner"]).miss
        z = d[(d.arm == "R") & (d.sigma == 0) & (d.tol == 1) & (d.alpha == .02) & (d.rule == "C1") & d.learner.isin(nets)]
        df = np.array([abs(o[t, n] - m) / np.hypot(s, s / np.sqrt(2)) for t, n, m, s in zip(z.tower, z.learner, z.miss, z.se)])
        L.append(f"1b. sigma 0 against E9 calibrated miss: {(df <= 2).sum()} of {len(df)} within 2 SE, largest {df.max():.2f} SE")
    L.append("2. C0 is safe at sigma: " + ", ".join(f"{sd} {'yes' if H1['R', sd, 'C0'] else 'NO'}" for sd in SIG))
    L.append("3. full sweep at 0.5 dB: " + ", ".join(f"{g} {curve(R[g], nets[0], 4, 0)[-1]:.4f}" for g in R) + " (Review 4: 0.0114, 0.0157, 0.0166)")
    h1 = [ru for ru in ("C1", "C2", "C3") if H1["R", s0, ru]]
    un = [g for g in R if S["R", s0, 1, 0.02, g, "BOR"]["over"] >= 6]
    h3 = [ru for ru in h1 if H3["R", s0, ru]]
    out = "3 CALIBRATION FAILS" if not h1 else "4 BORROWING IS FINE" if len(un) < 2 else "1 CLAIM SURVIVES" if h3 else "2 SAFE BUT COSTLY"
    nx = SIG[min(PRIM + 1, len(SIG) - 1)]
    L += ["", f"H1 safe practical rules: {h1 or 'none'}", f"H2 borrowing unsafe at: {un or 'none'} (needs two)", f"H3 worth the cost: {h3 or 'none'}", f"OUTCOME: {out}",
          f"At the next sigma {nx}: safe rules {[ru for ru in ('C1', 'C2', 'C3') if H1['R', nx, ru]] or 'none'}"]
    (DEST / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

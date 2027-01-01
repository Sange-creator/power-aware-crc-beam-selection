"""EXPLORATORY (written after P0 C1/C2 results; not pre-registered). Development scenarios only.
(1) Scenario 3 lag optimum sat at the window edge (L=-6): widen to +-20 samples for all scenarios.
(2) A2 (borrowed cutoff fails) held only in group B, which contains scenario 3: recompute group B local/borrowed
    misses with scenario 3 removed (B = {4}), and with scenario 3 positions shifted by its best lag.
Run: python3 P0/exploratory_lag.py
"""
import importlib.util, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ck", HERE / "checks.py"); ck = importlib.util.module_from_spec(spec); spec.loader.exec_module(ck)
w6, load, GROUPS, mc = ck.w6, ck.load, ck.GROUPS, ck.mc
out = ["EXPLORATORY P0 follow-up (after seeing C1/C2)."]
best_lag = {}
for i in ck.SCEN:
    xy, power, seq = load(i); best = power.argmax(1)
    brg = np.arctan2(xy[:, 1], xy[:, 0]); rel = np.angle(np.exp(1j * (brg - np.angle(np.mean(np.exp(1j * brg))))))
    idx = [np.flatnonzero(seq == v) for v in pd.unique(seq)]
    step = np.median(np.concatenate([np.linalg.norm(np.diff(xy[ix], axis=0), axis=1) for ix in idx if len(ix) > 1]))
    res = {}
    for L in range(-20, 21):
        b, r = [], []
        for ix in idx:
            n = len(ix)
            if n <= abs(L): continue
            j = np.arange(max(0, -L), min(n, n - L)); b.append(best[ix[j]]); r.append(rel[ix[j + L]])
        if sum(len(x) for x in b) < 200: continue
        res[L] = abs(pd.Series(np.concatenate(b)).corr(pd.Series(np.concatenate(r)), method="spearman"))
    Lb = max(res, key=res.get); best_lag[i] = Lb
    out.append(f"scen {i}: best L {Lb:+d} = {Lb*step:+.1f} m, rho {res[Lb]:.4f} vs L=0 {res[0]:.4f}; " + " ".join(f"{L:+d}:{v:.3f}" for L, v in res.items() if L % 2 == 0))

def shifted(i, L):
    """Positions re-paired with beams: row t gets position of row t+L within its sequence (rows without a partner dropped)."""
    xy, power, seq = load(i); keep, src = [], []
    for v in pd.unique(seq):
        ix = np.flatnonzero(seq == v); n = len(ix)
        j = np.arange(max(0, -L), min(n, n - L)); keep += list(ix[j]); src += list(ix[j + L])
    keep, src = np.array(keep), np.array(src)
    return xy[src], power[keep], seq[keep]

def run_B(datasets, label):
    src = [i for g, s in GROUPS.items() if g != "B" for i in s]; pooled = []
    for i in src:
        xy, P, seq = load(i)
        for dr in range(ck.SOURCE_DRAWS):
            pool = w6.one_per_sequence(seq, np.random.default_rng(100 * i + dr))
            pooled.append(ck.score(ck.labels_of(P[pool], ck.TOLS["1dB"]), ck.lookup_pred(xy, P, pool[:6], pool))[6:])
    kb = ck.quant(np.concatenate(pooled)); per = {"local": [], "borrowed": []}
    for split in range(100):
        m = {"local": [0, 0], "borrowed": [0, 0]}
        for t, (xy, P, seq) in datasets.items():
            pool = w6.one_per_sequence(seq, np.random.default_rng(1000 * t + split))
            S = ck.score(ck.labels_of(P[pool], ck.TOLS["1dB"]), ck.lookup_pred(xy, P, pool[:6], pool))
            kl = ck.quant(S[6:15]); kl = 64 if np.isinf(kl) else kl
            for rule, k in (("local", kl), ("borrowed", kb)):
                m[rule][0] += (S[15:] > k).sum(); m[rule][1] += len(S) - 15
        for rule in per: per[rule].append(m[rule][0] / m[rule][1])
    out.append(f"group B {label}: local {mc(per['local'])[0]:.3f} ({mc(per['local'])[1]:.3f}) | borrowed {mc(per['borrowed'])[0]:.3f} ({mc(per['borrowed'])[1]:.3f}), k_borrowed {kb:.0f}")

run_B({3: load(3), 4: load(4)}, "as in C2 (3+4)")
run_B({4: load(4)}, "scenario 4 only")
run_B({3: shifted(3, best_lag[3]), 4: load(4)}, f"scenario 3 lag-corrected (L={best_lag[3]:+d})")
txt = "\n".join(out) + "\n"; (HERE / "exploratory_lag.txt").write_text(txt); print(txt)

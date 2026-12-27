"""SIMULATED. Main setting again with separately written stopping, fallback and averaging; it reads only traces and city files. Other random draws than test.py."""
import math
from pathlib import Path
from statistics import NormalDist

import numpy as np

H, O = Path(__file__).resolve().parent, Path(__file__).resolve().parents[2] / "Sim/out/deepmimo"
TW = [("Pokhara", f"g10_pokhara_{a}", i) for a in (4, 5, 8) for i in range(3)] + [(n, d, i) for n, d in (("Biratnagar", "g9_biratnagar"), ("Bharatpur", "g18_bharatpur"), ("Butwal", "g18_butwal")) for i in range(3)]
S, B, D1 = 1., 4, .001
Phi, c = NormalDist(), math.sqrt(2) * NormalDist().inv_cdf(1 - .001 / 255)
res = {m: {} for m in ("v3_0", "v3_1", "v3_2", "rival")}
for j, (city, d, i) in enumerate(TW):
    P = np.load(O / d / f"g4_bs{i}gps3.npz")
    pw, tile = 10 * np.log10(P["P"]), P["tile"]
    g = np.random.default_rng(900 + j)
    users = []
    for s in range(8):  # the draw of users stated in ../G28/data.py
        r = np.random.default_rng([2800, s])
        p = r.permutation(len(tile))
        f = r.permutation(np.unique(tile[p], return_index=True)[1])
        users.append(p[f[25:194]])
    for m in res:
        z = np.load(H / f"trace_{m}_{j}_1.0_4_25.npz")
        cost = miss = cnt = 0
        for s in range(8):
            ok, q = z["ok"][s], np.clip(z["p"][s].astype(float), 1e-6, 1 - 1e-6)
            x, n = pw[users[s]], len(ok)
            cut = .1 if m != "rival" else .2
            sc = np.log(q) - np.log1p(-q) - cut * 4 * np.arange(1, 19)
            low = np.array([min([v for v, o in zip(a, b) if not o], default=np.inf) for a, b in zip(sc, ok)])
            for _ in range(40):
                o = g.permutation(n)
                cal, te = o[:19], o[19:]
                lam = np.sort(low[cal])[0 if g.random() < D1 * 2 / .05 else 1]
                for u in te:
                    h = np.flatnonzero(sc[u] < lam)
                    cnt += 1
                    if len(h):
                        cost += 4 * (h[0] + 1)
                        miss += not ok[u, h[0]]
                        continue
                    v = x[u] + g.normal(0, S, 256)
                    keep = np.flatnonzero(v >= v.max() - c * S)
                    k = len(keep) - 1
                    rep = 0
                    while k and k * (1 - Phi.cdf(math.sqrt(rep / 2) / S)) > D1:
                        rep += 1
                    b = keep[np.argmax(x[u][keep] + g.normal(0, S / math.sqrt(max(rep, 1)), k + 1))]
                    cost += 72 + 256 + rep * (k + 1)
                    miss += x[u, b] < x[u].max() - 1
        res[m].setdefault(city, []).append((cost / cnt, miss / cnt))
L = []
for m, r in res.items():
    y = np.mean([np.mean(v, 0) for v in r.values()], 0)
    L.append(f"{m:6s} readings {y[0]:.1f} misses {y[1]:.4f}")
print("\n".join(L))
(H / "recheck.txt").write_text("Main setting, 1 dB, 4 per round, 25 local sweeps, 40 draws\n" + "\n".join(L) + "\n")

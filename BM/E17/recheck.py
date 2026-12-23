"""Independent plain-loop recomputation of the base setting for scenario 7 (P-named and N-APS), without e16/e17 code."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "E11"))
import stage2 as s2  # loader only
S = int(sys.argv[1]) if len(sys.argv) > 1 else 7
xy, P, seq = s2.load(S)
cfg = json.loads((H.parent / "E16/frozen.json").read_text())
n, ids = len(P), sorted(set(seq))
y = [int(np.argmax(r)) for r in P]
good = [[r[b] >= max(r) * 10 ** -.1 for b in range(64)] for r in P]
dist = np.sqrt(((xy[:, None] - xy[None]) ** 2).sum(2))
anc = [any(dist[i, j] <= .25 and seq[j] != seq[i] for j in range(n)) for i in range(n)]
num = den = 0
for i in range(n):
    if anc[i]:
        dr = {}
        for j in np.flatnonzero(dist[i] <= .25):
            if seq[j] != seq[i]:
                dr.setdefault(seq[j], []).append(y[j] == y[i])
        num, den = num + np.mean([np.mean(v) for v in dr.values()]), den + 1
for name in ("N-APS", "P-named"):
    K, w = cfg[name]
    tot = []
    for rep in range(20):
        perm = np.random.default_rng(rep).permutation(len(ids))
        u = {d: perm[i] / len(ids) for i, d in enumerate(ids)}
        tr = [i for i in range(n) if u[seq[i]] < .5]
        def order(i):
            nb = sorted(tr, key=lambda j: dist[i, j])[:K]
            v = [np.exp(-dist[i, j] / w) + 1e-6 for j in nb]
            p = [0.] * 64
            for j, a in zip(nb, v):
                p[y[j]] += a / sum(v)
            for b in range(64):
                p[b] += 1e-3 * sum(a for j, a in zip(nb, v) if good[j][b]) / sum(v)
            o = sorted(range(64), key=lambda b: -p[b])
            before, c = [], 0
            for b in o:
                before.append(c)
                c += p[b]
            if name == "P-named":
                before[0] = -1
            ok = [good[i][b] if name == "P-named" else b == y[i] for b in o]
            return before, before[ok.index(True)]
        cal = sorted(order(i)[1] for i in range(n) if .5 <= u[seq[i]] < .75)
        q = cal[min(int(np.ceil(.9 * (len(cal) + 1))), len(cal)) - 1]
        for i in range(n):
            if u[seq[i]] >= .75 and anc[i]:
                b, s = order(i)
                tot.append((sum(x <= q + 1e-9 for x in b), s <= q + 1e-9))
    z, c = np.mean(tot, 0)
    r = pd.read_csv(H / "results.csv").query("scenario == @S and setting == 'base' and method == @name").iloc[0]
    print(f"scenario {S} {name}: plain loop size {z:.3f} coverage {c:.4f} ratio {z * (num / den) / c ** 2:.3f} | e17 {r['size']:.3f} {r.coverage:.4f} {r.ratio:.3f}")
    assert abs(z - r["size"]) < .02 and abs(c - r.coverage) < .002

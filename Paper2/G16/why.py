"""MEASURED, after the result, exploratory. Why does drive order break Lookup? Development sites A, B, E and used sites, no setting changed."""
import numpy as np

import robust as X

G = X.G
for g in X.OF:
    t = G.site(g)
    d, a, y = t["d"], t["a"], t["y"]
    n = d.max() + 1
    e = d < 25
    sl = np.polyfit(a[e], y[e], 1)
    res = y - np.polyval(sl, a)
    k = [np.median(res[d == i]) for i in range(n)]
    s = X.R.NEW.get(g) or {"A": (1, 2), "B": (3, 4), "E": (7,)}[g]
    print(g, "scenarios", s, "drives", n, "| beam offset from early fit, median per quarter of the drives:", [round(float(np.median(v)), 1) for v in np.array_split(k, 4)], "| spread within quarter:", [round(float(np.std(v)), 1) for v in np.array_split(k, 4)], "| range m:", [round(float(np.median(t["r"][np.isin(d, v)])), 0) for v in np.array_split(np.arange(n), 4)])
    M = {}
    for s_ in range(100):
        c, ca, te, w = X.split(g, 1301, s_, 25, 19, True)
        f = G.other("Lookup", X.C.dev(g), t, c, np.r_[ca, te])
        m, _ = G.safe(t["P"][np.r_[ca, te]], t["E"][np.r_[ca, te]], G.ranking(f, 4), True)
        for i in np.unique(d[te]):
            M.setdefault(i, []).append(m[d[te] == i].mean())
    v = [np.mean(M[i]) for i in sorted(M)]
    print("   Lookup misses over later drives, in fifths:", [round(float(np.mean(x)), 3) for x in np.array_split(v, min(5, len(v)))], "worst drive", round(max(v), 2))

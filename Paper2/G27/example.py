"""MEASURED. One request for the method figure: Site 1, split 0, the first test sample whose climb takes at least two steps. python3 example.py"""
import numpy as np

import rest as R

t = R.G.site("A")
c, ca, te, w = R.split6("A", 1301, 0)
s = R.G.other("Lookup", R.Q.C.dev("A"), t, c, np.r_[ca, te])
rk = R.G.ranking(s, 4)
k = R.cal(R.K.X.walk(t["P"][ca], t["E"][ca], rk[:19], t["P"][ca])[0])
for i, r, f in zip(te, rk[19:], s[19:]):
    p, seen, path = t["P"][i], list(r[:k]), [max(r[:k], key=lambda j: t["P"][i][j])]
    extra = []
    while True:
        near = [j for j in (path[-1] - 1, path[-1] + 1) if 0 <= j < 64]
        extra += [j for j in near if j not in seen + extra]
        b = max(near, key=lambda j: p[j])
        if p[b] <= p[path[-1]]:
            break
        path.append(b)
    if len(path) >= 3:
        break
np.savez(R.H / "example.npz", db=t["dB"][i], score=f / f.max(), first=seen, extra=extra, path=path, X=R.xy(t, c), x=R.xy(t, np.array([i]))[0], k=k)
print(k, seen, extra, path)

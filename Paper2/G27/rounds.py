"""MEASURED, added after rest.py link was seen (exploratory). Feedback rounds of the chosen fixed search, and the cost of a round at which Lookup stops being faster.
Window, side and interpolation searches: one round for the grid, one for all further beams. Halving: one more round per step. python3 rounds.py"""
import re

import numpy as np

import rest as R

G, Q, B = R.G, R.Q, R.B
N = {g: G.simple(g)[0] for g in R.OF}


def count(name):
    s = int(re.match(r"s(\d+)o", name)[1])
    if name.endswith("halving"):
        h, n = -(-s // 2), 2
        while h > 1:
            h, n = -(-h // 2), n + 1
        return n
    return 1 if name.endswith("win0") else 2


def one(g, s):
    c, ca, te, w = R.split6(g, 1301, s)
    p, (m, r, _) = Q.path(g, c), Q.fixed(g)
    n = Q.quant(np.where(np.array([m[k, ca] if k >= 0 else np.ones(19, bool) for k in p]), np.arange(1, B)[:, None], 0).max(0) + 1)
    return (1, B) if n >= B else (count(N[g][p[n - 1]]), (w * r[p[n - 1], te]).sum())


Z = {g: np.array([one(g, s) for s in range(100)]) for g in R.OF}
L = np.load(R.H / "link.npz")
for g in Z:
    assert np.allclose(Z[g][:, 1], L[g][:, 10]), g
out, D = ["MEASURED, exploratory, 100 splits. Feedback rounds per request"], []
for s, v in R.SITE.items():
    a, b = (np.mean([L[t][:, k].mean() for t in v]) for k in (1, 29))
    f, d = (np.mean([Z[t][:, k].mean() for t in v]) for k in (1, 0))
    D.append((a, b, f, d))
    out.append(f"   {s}: Lookup {b:.2f} rounds, {a:.2f} readings; chosen fixed {d:.2f} rounds, {f:.2f} readings; equal time if a round costs {(f - a) / (b - d):.1f} readings")
a, b, f, d = np.mean(D, 0)
out.append(f"mean: Lookup {b:.2f} rounds, chosen fixed {d:.2f} rounds; equal time if a round costs {(f - a) / (b - d):.1f} readings")
(R.H / "rounds.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))

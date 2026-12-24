"""MEASURED, exploratory, after the opening. How far does the best beam move per metre, and how well does a neighbour's best beam serve?
python3 why.py"""
import numpy as np

import fresh as F

L = ["MEASURED, exploratory, after the opening. Pairs of samples from different drives at most 3 m apart"]
for n, s in (("fresh", (6,)), ("1", (1, 2)), ("2", (3, 4)), ("3", (7,)), ("4", (5,)), ("5", (8, 9)), ("6", (32, 33)), ("6b", (34,))):
    move, loss = [], []
    for v in s:
        x, P, q = F.powers() if v == 6 else F.K.load(v)
        z = np.random.default_rng(1).permutation(len(x))[:600]
        db, y = 10 * np.log10(P / P.max(1, keepdims=True)), P.argmax(1)
        for i in z:
            d = np.hypot(*(x - x[i]).T)
            j = np.flatnonzero((d <= 3) & (q != q[i]))
            if len(j):
                k = np.random.default_rng(i).choice(j)
                move.append(abs(y[k] - y[i])), loss.append(db[i, y[k]] < -1)
    L.append(f"   Site {n}: {len(move)} pairs, best beam differs by {np.mean(move):.1f} on average (median {np.median(move):.0f}); neighbour's best beam misses 1 dB in {np.mean(loss):.0%}")
(F.H / "why.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))

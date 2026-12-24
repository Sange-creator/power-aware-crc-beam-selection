"""Theorem 1 and Proposition 2 on made-up losses that go up and down with the length. python3 check_theorem.py"""
import numpy as np

z = np.random.default_rng(0)
B, T = 64, 40000
for n, a in ((19, .1), (9, .1), (39, .1), (19, .05), (8, .1)):
    r = int(np.ceil((1 - a) * (n + 1) - 1e-9))
    out = []
    for shape in ("spread", "ties", "rare"):
        # a request: random misses at random lengths, never at length B
        p = {"spread": np.linspace(.6, .02, B), "ties": np.where(np.arange(B) < 6, .5, .01), "rare": np.full(B, .002)}[shape].copy()
        p[-1] = 0
        L = z.random((T, n + 1, B)) < p if n < 20 else (z.random((T // 4, n + 1, B)) < p)
        S = np.where(L, np.arange(1, B + 1), 0).max(2) + 1
        k = np.sort(S[:, :n], 1)[:, r - 1] if r <= n else np.full(len(S), B)
        miss = L[np.arange(len(S)), n, k - 1].mean()
        out.append(f"{shape} {miss:.4f}, P(S > k*) {(S[:, n] > k).mean():.4f}")
        assert (S[:, n] > k).mean() <= a + 4 * np.sqrt(a / len(S))
    print(f"n = {n}, target {a}, rank {r}:", "; ".join(out))
u = np.sort(z.random((400000, 19)), 1)[:, 17]
print("Beta(2, 18): mean", (1 - u).mean().round(4), "above .1", (1 - u > .1).mean().round(3), "above .2", (1 - u > .2).mean().round(3))

"""SIMULATED, exploratory, after the result. Same searches, calibration users redrawn 100 times per split: is a mean above 10% chance? Also: every method at its own best cut."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from run import CITIES, CUTS, D_ERR, H, N, SET, g29, load

M, R = ["BeamCount", "rival", "v3_0", "v3_1", "v3_2"], 100
PRE = [2, 2, 3, 3, 3]


def tower(a):
    ci, tw, s, b = a
    db = np.load(H.parent / f"G28/matched/{CITIES[ci]}_{tw}_0.5.npz")["db"].astype(float)
    o, g = np.zeros((len(M), len(CUTS), 2)), np.random.default_rng([41, ci, tw])
    for j in range(8):
        n = db.shape[1]
        F = g29.shortlist(db[j], s, D_ERR / 2, D_ERR / 2, np.random.default_rng([42, ci, tw, j]))[:2] if s else (np.zeros(n, bool), np.full(n, 256))
        P = [g.permutation(n) for _ in range(R)]
        for q, m in enumerate(M):
            ok, p = [x[j] for x in load(m, ci, tw, s, b)]
            p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
            T = ok.shape[1]
            for c, cut in enumerate(CUTS):
                sc = np.log(p / (1 - p)) - cut * b * np.arange(1, T + 1)
                for i in P if c == PRE[q] else P[:20]:
                    for rank, w in ((1, D_ERR / .05), (2, 1 - D_ERR / .05)) if s else ((2, 1.),):
                        k = g29.early(ok[i], sc[i], rank)
                        t = i[N:]
                        hit, f = ok[t, np.maximum(k, 1) - 1], k == 0
                        o[q, c] += w / len(P if c == PRE[q] else P[:20]) / 8 * np.array([np.where(f, F[1][t] + (T * b if s else 0), k * b).mean(), np.where(f, F[0][t], ~hit).mean()])
    return o


if __name__ == "__main__":
    L, g = ["Exploratory. Readings (misses) with calibration users redrawn 100 times; [best cut chosen afterwards for that method, 20 redraws]"], np.random.default_rng(0)
    with ProcessPoolExecutor(4) as ex:
        for s, b in SET:
            X = np.stack(list(ex.map(tower, [(c, t, s, b) for c in range(5) for t in range(3)]))).reshape(5, 3, len(M), len(CUTS), 2)
            m = X.mean((0, 1))
            best = m[..., 0].argmin(1)
            L.append(f"\nnoise {s} dB, {b} per round")
            r = min((0, 1), key=lambda q: m[q, best[q], 0])
            for q, nm in enumerate(M):
                y = X[:, :, q, PRE[q]]
                x = f"{nm:10s} {m[q, PRE[q], 0]:6.1f} ({m[q, PRE[q], 1]:.4f}) worst tower {y[..., 1].max():.3f}, over 10% {(y[..., 1] > .1).sum():2d}/15 [best cut {CUTS[best[q]]}: {m[q, best[q], 0]:.1f} ({m[q, best[q], 1]:.4f})]"
                if q > 1:
                    A, B = X[:, :, q, PRE[q], 0], X[:, :, r, best[r], 0]
                    z = [(g.integers(0, 5, 5)[:, None], g.integers(0, 3, (5, 3))) for _ in range(4000)]
                    v = [1 - A[i].mean() / B[i].mean() for i in z]
                    x += f" | preset cut against {M[r]} at its best cut: {1 - A.mean() / B.mean():.1%} [{np.quantile(v, .025):.1%}, {np.quantile(v, .975):.1%}], towers {(A < B).sum()}/15"
                L.append(x)
            print("\n".join(L[-6:]), flush=True)
    (H / "resplit.txt").write_text("\n".join(L) + "\n")

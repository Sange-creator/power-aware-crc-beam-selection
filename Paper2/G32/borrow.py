"""SIMULATED, exploratory, after G31. Is local calibration needed? The stopping threshold is copied from other cities instead of set with 19 local users. Stored searches only, nothing is trained or tuned."""
import sys
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[1:1] = [str(H.parent / d) for d in ("G31", "G30", "G29")]
import run  # noqa: E402

NEPAL = ["Pokhara"] * 9 + ["Biratnagar"] * 3 + ["Bharatpur"] * 3 + ["Butwal"] * 3


def curve(ok, p, cut, b):
    """Lowest score at a failing step for every user, and scores."""
    p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
    s = np.log(p / (1 - p)) - cut * b * np.arange(1, p.shape[-1] + 1)
    return np.where(ok, np.inf, s).min(-1).ravel(), s.reshape(-1, s.shape[-1]), ok.reshape(-1, ok.shape[-1])


def early(s, ok, lam):
    go = s < lam
    k = go.argmax(1)
    return (go.any(1) & ~ok[np.arange(len(k)), k]).mean(), go.any(1).mean()


L = ["Exploratory, SIMULATED. Share of users served a bad beam by early stopping (target 10%; the fallback adds at most 0.2 points). Threshold copied from other cities, 10% there."]
for s, b in ((0., 1), (.5, 4), (1., 4)):
    L.append(f"\nnoise {s} dB, {b} per round")
    for m in ("v3_0", "v3_1", "v3_2", "rival"):
        cut = .05 if m == "rival" else .1
        D = [[curve(*run.load(m, c, t, s, b), cut, b) for t in range(3)] for c in range(5)]
        N = []
        for j in range(18):
            z = np.load(H.parent / f"G31/trace_{m}_{j}_{s}_{b}_25.npz")
            N.append(curve(z["ok"], z["p"], cut, b))
        lam = lambda C: np.quantile(np.concatenate([x[0] for c in C for x in c]), .1)  # noqa: E731
        d = np.array([[early(x[1], x[2], lam([D[k] for k in range(5) if k != c]))[0] for x in D[c]] for c in range(5)]).ravel()
        e = np.array([early(x[1], x[2], lam(D))[0] for x in N])
        L.append(f"{m:6s} development, four other cities: mean {d.mean():.3f}, towers {d.min():.3f} to {d.max():.3f}, over 12% {(d > .12).sum()}/15 | Nepal, from the five development cities: mean {e.mean():.3f}, towers {e.min():.3f} to {e.max():.3f}, over 12% {(e > .12).sum()}/18")
(H / "borrow.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))

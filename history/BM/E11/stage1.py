"""E11 stage 1 (EXPLORATORY): retest agreement of the best-beam label. MEASURED dev scenarios 1, 2, 3, 4, 7.
Rules: BM/E11/PROTOCOL.md. Run: python3 BM/E11/stage1.py"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E8"))
from e8 import e1  # noqa: E402


def episodes(xy, seq, d=0.05):
    """Episode id per sample: runs of one drive with every step <= d metres. Returns ids and step lengths."""
    step = np.r_[np.inf, np.hypot(*np.diff(xy, axis=0).T)]
    step[1:][seq[1:] != seq[:-1]] = np.inf
    return np.cumsum(step > d) - 1, step


def runs(ep, m, lag=1):
    """Start indices i where samples i, i+lag, ..., i+(m-1)lag share one episode."""
    i = np.arange(max(len(ep) - (m - 1) * lag, 0))
    return i[ep[i] == ep[i + (m - 1) * lag]]


def cluster_ci(v, c, B=2000, seed=0):
    """Mean of v, cluster bootstrap interval, and the mean with equal weight per cluster."""
    u, k = np.unique(c, return_inverse=True)
    s, n = np.bincount(k, v), np.bincount(k)
    w = np.random.default_rng(seed).multinomial(len(u), np.full(len(u), 1 / len(u)), B)
    return v.mean(), *np.percentile(w @ s / (w @ n), [2.5, 97.5]), (s / n).mean()


def analyse(name, xy, P, seq, d=0.05):
    ep, step = episodes(xy, seq, d)
    y, db = P.argmax(1), 10 * np.log10(P / P.max(1, keepdims=True))
    i = runs(ep, 2)
    if len(i) < 20:
        return [f"{name}: only {len(i)} same-place pairs"]
    a = (y[i] == y[i + 1]).astype(float)
    r2, lo, hi, eq = cluster_ci(a, ep[i])
    L = [f"{name}: {len(P)} samples, {len(i)} pairs in {len(np.unique(ep[i]))} episodes; R2 {r2:.3f} [{lo:.3f},{hi:.3f}], per episode {eq:.3f}; limit <= sqrt(R2) {r2 ** .5:.3f}"]
    for m in (3, 5):
        t = runs(ep, m)
        if len(t) >= 20:
            r = np.all([y[t] == y[t + k] for k in range(1, m)], 0).mean()
            L.append(f"   m={m}: {len(t)} runs, all agree {r:.3f}, limit <= {r ** (1 / m):.3f}")
    L.append("   lag: " + ", ".join(f"{g}: {(y[j] == y[j + g]).mean():.3f} (n {len(j)})" for g in (1, 2, 3, 5, 10) for j in [runs(ep, 2, g)] if len(j) >= 20))
    r = np.arange(len(i))
    L.append("   best beam of one sweep within x dB in the next: " + ", ".join(f"{x} dB {(db[i + 1][r, y[i]] >= -x).mean():.3f}" for x in (.5, 1, 2, 3))
             + f"; index change when different: median {np.median(np.abs(y[i] - y[i + 1])[a == 0]) if (a == 0).any() else 0:.0f}, within 2: {(np.abs(y[i] - y[i + 1])[a == 0] <= 2).mean():.2f}")
    pof = 10 * np.log10(P.max(1) / P.min(1))[i]
    L.append("   by peak/floor: " + ", ".join(f"{n} {a[q].mean():.3f} (n {q.sum()})" for n, q in (("<3", pof < 3), ("3-6", (pof >= 3) & (pof < 6)), (">=6", pof >= 6)) if q.sum() >= 20))
    k = np.flatnonzero(np.isfinite(step))
    b = np.digitize(step[k], [0.01, 0.05, .2, .5, 1, 2])
    L.append("   agreement by movement: " + ", ".join(f"{n} m {(y[k][b == q] == y[k - 1][b == q]).mean():.3f} (n {(b == q).sum()})" for q, n in enumerate(("<0.01", "-0.05", "-0.2", "-0.5", "-1", "-2", ">2")) if (b == q).sum() >= 20))
    return L


if __name__ == "__main__":
    # check of the bound on toy labels
    rng = np.random.default_rng(1)
    p = rng.dirichlet(np.full(5, .5), 20000)
    C = p.max(1).mean()
    assert (p ** 2).sum(1).mean() <= C <= (p ** 3).sum(1).mean() ** (1 / 3) <= (p ** 2).sum(1).mean() ** .5
    L = ["E11 stage 1. EXPLORATORY, MEASURED dev data."]
    for s in (1, 2, 3, 4, 7):
        xy, P, seq = e1.guarded_load(s)
        L += analyse(f"scenario {s}", np.asarray(xy, float), np.asarray(P, float), np.asarray(seq))
    (HERE / "stage1.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

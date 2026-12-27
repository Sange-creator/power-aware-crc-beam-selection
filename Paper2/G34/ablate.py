"""PROTOCOL.md. python3 ablate.py (reads the traces of ../G33)"""
import os
import sys
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G33"))
os.chdir(H.parent / "G33")
import data64 as D  # noqa: E402

CUT, L = {"net": .05, "rival": .02}, []
SITES = ("A", "B", "E", "F", "H", "C1", "C2")
OLD = {**np.load("../G13/dev.npz"), **np.load("../G13/results.npz")}
W = {g: [D.measured(g, tuple(x for x in "ABE" if x != g), s)[1] for s in range(100)] for g in SITES}


def say(*a):
    L.append(" ".join(map(str, a)))
    print(L[-1])


def score(p, cut, b):
    p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p)) - cut * b * np.arange(1, p.shape[1] + 1)


def common(ok, b):
    """One number of rounds for all users: second largest of (last failing round + 1) over the 19 calibration users."""
    T = ok.shape[1]
    need = np.sort([np.flatnonzero(~o).max() + 2 if (~o).any() else 1 for o in ok[:19]])[17]
    if need > T:
        return np.zeros(len(ok) - 19, bool), np.full(len(ok) - 19, 64), np.full(len(ok) - 19, 64 // b)
    return ~ok[19:, need - 1], np.full(len(ok) - 19, need * b), np.full(len(ok) - 19, need)


def copied(ok, p, cut, b, lam):
    s = score(p, cut, b)[19:]
    go = s < lam
    k = np.where(go.any(1), go.argmax(1), -1)
    return np.where(k < 0, False, ~ok[19:][np.arange(len(k)), k]), np.where(k < 0, 64, (k + 1) * b), np.where(k < 0, 64 // b, k + 1)


def main():
    kern = np.array([OLD[f"{g}_6"][:, 0, 1].mean() for g in SITES])
    six = lambda v: np.r_[v[:5], v[5:].mean(0, keepdims=True)]  # noqa: E731
    kern, rng = six(kern), np.random.default_rng(0)
    say("MEASURED, exploratory. Sites A B E F H C; network = mean of 3 runs. misses / readings / rounds")
    for m in ("net", "rival"):
        for b in (1, 4):
            z = np.load(f"trace_sim_{m}_{b}_25.npz")
            n, lam = len(z.files) // 2, []
            for r in range(len(z["ok0"])):
                f = np.sort(np.concatenate([np.where(z[f"ok{i}"][r], np.inf, score(z[f"p{i}"][r], CUT[m], b)).min(1) for i in range(n)]))
                lam.append(f[int(.1 * (len(f) + 1)) - 1])
            R = np.zeros((3, len(SITES), 3))
            for j, g in enumerate(SITES):
                z = np.load(f"trace_{g}_{m}_{b}_25.npz")
                for s in range(100):
                    for r in range(len(z["ok0"])):
                        ok, p, w = z[f"ok{s}"][r], z[f"p{s}"][r], W[g][s]
                        for a, x in enumerate((D.stop(ok, p, CUT[m], b), common(ok, b), copied(ok, p, CUT[m], b, lam[r]))):
                            R[a, j] += np.array([(v * w).sum() for v in x]) / 100 / len(z["ok0"])
            R = np.stack([six(x) for x in R])
            say(f"\n{'network' if m == 'net' else 'BeamCount-64'}, {b} per round")
            for a, t in enumerate(("stop per user, local threshold", "one length for all, local", "stop per user, threshold copied from simulation")):
                say(f"  {t:48s} misses", (100 * R[a, :, 0]).round(1), "readings", R[a, :, 1].round(1), "mean", R[a, :, 1].mean().round(2), "rounds", R[a, :, 2].mean().round(2))
            i = rng.integers(0, 6, (4000, 6))
            q = 1 - R[0, i, 1].mean(1) / R[1, i, 1].mean(1)
            say(f"  stop per user against one length: {1 - R[0, :, 1].mean() / R[1, :, 1].mean():.1%} fewer readings, sites redrawn", np.percentile(q, [2.5, 97.5]).round(3), "sites better", int((R[0, :, 1] < R[1, :, 1]).sum()))
            e, d = R[0, :, 1].mean(), R[0, :, 2].mean()
            say("  cost against the kernel list, c =", " ".join(f"{c}: {e + c * d:.1f}/{kern.mean() + c:.1f}" for c in (0, .5, 1, 2, 4)), f"| equal at c = {(kern.mean() - e) / (d - 1):.2f} readings per round")
    (H / "summary.txt").write_text("\n".join(L) + "\n")


main()

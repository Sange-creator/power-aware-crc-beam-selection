"""After the marks, no selection: measured intervals, cost with rounds, and the other cuts of the network in simulation."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import g36
sys.path[1:1] = [str(g36.P2 / "G35"), str(g36.P2 / "G33")]
import data64 as D
import g35


def main():
    L, S = [], ("A", "B", "E", "F", "H", "C1", "C2")
    six = lambda v: np.r_[v[:5], v[5:].mean(0, keepdims=True)]  # noqa: E731
    K = {**np.load(g36.P2 / "G13/dev.npz"), **np.load(g36.P2 / "G13/results.npz")}
    cut = json.load(open(g36.P2 / "G35/cut64.json"))["gp"]
    N, G = np.zeros((7, 3, 3)), np.zeros((7, 3))
    for i, g in enumerate(S):
        z, y = np.load(f"trace_real_{g}.npz"), np.load(g36.P2 / f"G35/trace_real_{g}_4.npz")
        for j in range(100):
            w = D.measured(g, tuple(x for x in "ABE" if x != g), j)[1]
            for r in range(3):
                N[i, r] += np.array([(v * w).sum() for v in D.stop(z[f"ok{j}"][r], z[f"p{j}"][r], .05, 4)]) / 100
            G[i] += np.array([(v * w).sum() for v in D.stop(y[f"gp_ok{j}"], y[f"gp_p{j}"], cut, 4)]) / 100
    k = np.array([[K[f"{g}_6"][:, 0, 0].mean(), K[f"{g}_6"][:, 0, 1].mean()] for g in S])
    N, G, k = six(N), six(G), six(k)
    n = N.mean(1)
    ix = np.random.default_rng(0).integers(0, 6, (4000, 6))
    for nm, b in (("GP-UCB", G[:, 1]), ("kernel list", k[:, 1])):
        L.append(f"MEASURED, 4 per round, network joint picks against {nm}: {1 - n[:, 1].mean() / b.mean():+.1%} {np.percentile(1 - n[ix, 1].mean(1) / b[ix].mean(1), [2.5, 97.5]).round(3)}, sites fewer {(n[:, 1] < b).sum()}/6, runs " + " ".join(f"{1 - N[:, r, 1].mean() / b.mean():+.1%}" for r in range(3)))
    L.append(f"kernel list by site: readings {k[:, 1].round(1)} misses {k[:, 0].round(3)}")
    L.append(f"mean readings {n[:, 1].mean():.2f}, rounds {n[:, 2].mean():.2f}; the list ({k[:, 1].mean():.2f} in 1 round) is cheaper only if a round costs more than {(k[:, 1].mean() - n[:, 1].mean()) / (n[:, 2].mean() - 1):.1f} readings; by site " + " ".join(f"{a:.1f}" for a in (k[:, 1] - n[:, 1]) / (n[:, 2] - 1)))
    X = [("dev", (c, t), s, 4) for s in (.5, 1.) for c in range(5) for t in range(3)]
    with ProcessPoolExecutor(4) as ex:
        R = np.stack([r[0] for r in ex.map(g36.tower, X)]).reshape(2, 15, 7, 6, 3).mean(1)
    for a, s in enumerate((.5, 1.)):
        L.append(f"SIMULATED {s} dB by cut {g35.CUTS}: network " + " ".join(f"{v[0]:.1f} ({v[1]:.3f})" for v in R[a, 2:5].mean(0)) + " | GP-UCB " + " ".join(f"{v[0]:.1f} ({v[1]:.3f})" for v in R[a, 5]))
    open("extra.txt", "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

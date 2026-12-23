"""MEASURED, development sites, after the result. G12's split design with each search option of Point and Lookup. python3 why.py"""
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import real2 as R

if __name__ == "__main__":
    K = json.load(open(R.H.parent / "G12/tuned.json"))
    N = json.load(open(R.H / "tuned.json"))
    L = []
    with ProcessPoolExecutor(4) as ex:
        for g in R.DEV:
            src = tuple(x for x in R.DEV if x != g)
            O = [o for o in R.G.OTHERS if o[2] and o[0] != "Free"]
            Z = R.run(ex, 25, g, src, 1201, 100, [K[f"{g} 25"]["kernel"], N[g]["kernel"]] + O)[..., 1].mean(0)
            L.append(f"{g}, 25 drives: kernel G12 {Z[0]:.1f}, kernel G13 {Z[1]:.1f}; " + " ".join(f"{o[0]}/{o[1]} {v:.1f}" for o, v in zip(O, Z[2:])) + f"; G12 used Point/{K[f'{g} 25']['Point'][1]}")
    Q = {**np.load(R.H / "dev.npz"), **np.load(R.H / "results.npz")}
    M = {g: Q[f"{g}_6"][..., 1].mean(0) for g in ("A", "B", "E", "F", "H", "C1", "C2")}
    M["C"] = (M.pop("C1") + M.pop("C2")) / 2
    A = np.array(list(M.values()))
    L += ["Six sites, G13 design (exploratory summary)", "site " + " ".join(R.NAMES)] + [f"{g} " + " ".join(f"{v:.1f}" for v in m) for g, m in M.items()] + ["mean " + " ".join(f"{v:.2f}" for v in A.mean(0))]
    for i, n in ((0, "kernel"), (2, "Point"), (3, "Lookup")):
        L.append(f"{n} against model-free: " + " ".join(f"{v:+.0%}" for v in 1 - A[:, i] / A[:, 1]) + f", fewer at {(A[:, i] < A[:, 1]).sum()} of 6")
    L.append("kernel against Lookup: " + " ".join(f"{v:+.0%}" for v in 1 - A[:, 0] / A[:, 3]) + " | against Point: " + " ".join(f"{v:+.0%}" for v in 1 - A[:, 0] / A[:, 2]))
    (R.H / "why.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

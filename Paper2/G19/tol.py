"""MEASURED. PROTOCOL.md part 2. ALPHA=.05 TOL=1 python3 tol.py. Same code as G16 with another target or tolerance."""
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
ALPHA, TOL = float(os.environ.get("ALPHA", .1)), float(os.environ.get("TOL", 1))
_f = H.parent / "G16/robust.py"
_t = _f.read_text()
assert _t.count("10 ** -.1") == 3
X = {"__name__": "robust_tol", "__file__": str(_f)}
exec(compile(_t.replace("10 ** -.1", repr(10 ** (-TOL / 10))), str(_f), "exec"), X)
X["A"] = ALPHA


def job(a):
    return X["job"](a)


if __name__ == "__main__":
    L, w, Z = [f"MEASURED, six used sites, exploratory. Target {ALPHA:.0%}, tolerance {TOL} dB, 25 + 19 sweeps, random splits"], 0, {}
    with ProcessPoolExecutor(2) as ex:
        for g in X["OF"]:
            Z[g] = np.array(list(ex.map(job, [(g, s, ("S", 25, 19, 0)) for s in range(100)], chunksize=5)))
    if (ALPHA, TOL) == (.1, 1):
        old = np.load(H.parent / "G16/results_0.npz")
        assert all(np.allclose(Z[g], old[f"S_25_19_0_{g}"]) for g in Z)
        L.append("standard setting equals G16")
    for s, v in X["SITE"].items():
        z = np.mean([Z[t] for t in v], 0)
        mi, lim, rd = z[..., 0].mean(0), ALPHA + 2 * z[..., 0].std(0) / 10, z[..., 1].mean(0)
        j = min([i for i in (2, 3) if mi[i] <= lim[i]] or [3], key=lambda i: rd[i])
        sv = 1 - rd[0] / rd[j]
        w += sv >= .1 and mi[0] <= lim[0]
        L.append(f"   {s}: " + ", ".join(f"{n} {rd[i]:.1f} ({mi[i]:.3f}{'' if mi[i] <= lim[i] else ' OVER'})" for i, n in enumerate(X["N"])) + f" | Lookup against {X['N'][j]} {sv:+.1%}")
    L.append(f"Lookup safe and at least 10% shorter at {w} of 6")
    (H / f"tol_{ALPHA}_{TOL:g}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

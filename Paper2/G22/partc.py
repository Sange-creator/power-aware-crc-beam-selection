"""MEASURED. PROTOCOL.md part c. python3 partc.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parent / "G19")]
import lag as K  # noqa: E402  (removes the lag for everything imported below)
import refresh as R  # noqa: E402

A, SITE, OF = K.A, K.SITE, K.OF


def job(a):
    return R.job(a[1:]) if a[0] == "role" else K.W.job(a[1:])


def rows(Z, names):
    L, n = [], np.zeros(len(names), int)
    for s, v in SITE.items():
        D = [Z[t].mean(0) for t in v]
        mi, rd = np.mean([x[..., 0].mean(0) for x in D], 0), np.mean([x[..., 1].mean(0) for x in D], 0)
        ok = mi <= A + 2 * np.sqrt(np.sum([x[..., 0].var(0, ddof=1) / len(x) for x in D], 0)) / len(v)
        n += ok
        L.append(f"   {s}: " + ", ".join(f"{x} {rd[i]:.1f} ({mi[i]:.3f}{'' if ok[i] else ' OVER'})" for i, x in enumerate(names)))
    return L + ["   within the limit: " + ", ".join(f"{x} {k}" for x, k in zip(names, n)) + " of 6"]


if __name__ == "__main__":
    old, L, S = np.load(H / "results.npz"), [f"MEASURED, exploratory, lag removed: {K.FIX}"], {}
    with ProcessPoolExecutor(4) as ex:
        Z = {g: np.array(list(ex.map(job, [("role", g, s) for s in range(30)]))) for g in OF}
        for g in OF:
            assert np.allclose(Z[g][:, :, 0], old[f"roll0_{g}"][:30, :, 0]) and np.allclose(Z[g][:, :, 3], old[f"roll1_{g}"][:30, :, 0]), g
        L += ["Which sweeps are renewed, Lookup, one sweep per drive, 30 draws"] + rows(Z, R.V)
        S |= {f"role_{g}": z for g, z in Z.items()}
        for k in (2, 4):
            Z = {g: np.array(list(ex.map(job, [("roll", g, s, k) for s in range(30 if g == "H" else 100)], chunksize=5))) for g in OF}
            L += [f"One sweep every {k} drives"] + rows(Z, K.W.N)
            S |= {f"roll{k}_{g}": z for g, z in Z.items()}
    np.savez_compressed(H / "partc.npz", **S)
    (H / "rerun_refresh.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

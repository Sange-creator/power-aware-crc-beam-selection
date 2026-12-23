"""SIMULATED. After the result: where do the misses above 10% come from? Version S, 3 m error, same splits as g8.py."""
import os
import numpy as np
os.environ["G4_DAMAGE"] = "gps3"
import g8
import s1
import models as M
from concurrent.futures import ProcessPoolExecutor

def job(a):
    P, ends, sc, los, fm, fr = a
    ok, _ = s1.table(P, sc, ends)
    ks = s1.hr.kstar(ok)
    q0 = s1.hr.quantile(ks[:19], .1)                       # own list, no switch
    ks = np.where(ks > 43, np.inf, ks)
    q = s1.hr.quantile(ks[:19], .1)
    own = np.nan if not np.isfinite(q0) else (~ok[19:, int(q0) - 1]).mean()
    return fm.mean(), not np.isfinite(q), own

if __name__ == "__main__":
    T = [M.load("S", i) for i in range(3)]
    J = []
    for t in T:
        for c, ca, te in s1.splits(t, 3, 100):
            q = np.r_[ca, te]
            J.append((t["P"][q].astype(float), t, c, q))
    with ProcessPoolExecutor(4) as ex:
        F = list(ex.map(s1.fr_, [j[0] for j in J], chunksize=10))
        for nc in (6, 25):
            A = [(P, s1.climb_ends(P), s1.simple(t, c[:nc], q)["Hybrid"], None, *f) for (P, t, c, q), f in zip(J, F)]
            R = np.array(list(ex.map(job, A, chunksize=10)), float)
            sw = R[:, 1] == 1
            print(f"Hybrid, {nc} sweeps: model-free search misses {R[:, 0].mean():.3f} over all splits, {R[sw, 0].mean():.3f} in the {sw.mean():.0%} of splits that switch to it; own list always used: miss {np.nanmean(R[:, 2]):.3f}")

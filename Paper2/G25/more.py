"""MEASURED. PROTOCOL.md follow-up: 400 new splits with the paper's own code. python3 more.py [recorded]"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
RAW = len(sys.argv) > 1 or os.environ.get("RAW") == "1"  # Site 2 as recorded
os.environ["RAW"] = str(int(RAW))
sys.path[:0] = [str(H.parent / k) for k in ("G22", "G23", "G18")]
import lag as K  # noqa: E402
if RAW:
    K.FIX.clear()
import loo as O  # noqa: E402
import parts as P  # noqa: E402

R = K.Q.R
_split = R.split6
R.split6 = lambda g, seed, s: _split(g, *((seed, s) if s < 100 else (7000 + s // 100, s % 100)))
assert K.X.R is R and P.X.R is R


def job(a):
    k, g, s = a
    return K.Q.job((g, s)) if k == "split" else O.job(("split", g, s))[0] if k == "loo" else P.job(("random", g, s))


if __name__ == "__main__":
    Z = {}
    with ProcessPoolExecutor(4) as ex:
        for k in ("split",) if RAW else ("split", "loo", "parts"):
            for g in ("B",) if RAW else K.OF:
                Z[f"{k}_{g}"] = np.array(list(ex.map(job, [(k, g, s) for s in range(500)], chunksize=10)))
    if RAW:
        old = np.load(H.parent / "G15/results.npz")["B"]
        assert np.allclose(Z["split_B"][:100], old)
        np.savez_compressed(H / "recorded.npz", **Z)
        a, b = (Z["split_B"][s].mean(0) for s in (slice(100), slice(None)))
        print("B as recorded, 100 and 500 splits: Lookup", a[6].round(3), b[6].round(3), "chosen", a[3].round(3), b[3].round(3))
        sys.exit()
    old, old18 = np.load(H.parent / "G22/results.npz"), np.load(H.parent / "G22/parts.npz")
    for g in K.OF:
        assert np.allclose(Z[f"split_{g}"][:100], old[f"split_{g}"]) and np.allclose(Z[f"parts_{g}"][:100], old18[f"random_{g}"]), g
    np.savez_compressed(H / "more.npz", **Z)
    N, L, worst = K.Q.N, ["MEASURED, lag removed. Paper's code: first 100 splits (as printed), 400 new ones, all 500"], 0
    short = 0
    for s, v in K.SITE.items():
        z = np.mean([Z[f"split_{t}"] for t in v], 0)
        a, b, c = z[:100].mean(0), z[100:].mean(0), z.mean(0)
        riv = c[:5, 1].min()
        sv = 1 - c[6, 1] / riv
        short += sv >= .1 and c[6, 0] <= .1
        worst = max(worst, np.abs(c[[3, 4, 6, 7], 1] / a[[3, 4, 6, 7], 1] - 1).max(), np.abs(b[[3, 4, 6, 7], 1] / a[[3, 4, 6, 7], 1] - 1).max())
        L.append(f"   {s}: " + "; ".join(f"{N[i]} {a[i, 1]:.2f} / {b[i, 1]:.2f} / {c[i, 1]:.2f} ({100 * c[i, 0]:.1f}%)" for i in (6, 7, 3, 4, 0)) + f" | saving {sv:+.1%} (best rival {N[int(c[:5, 1].argmin())]}), splits in which Lookup needs more {np.mean(z[:, 6, 1] > z[:, 3, 1]):.0%}")
    L.append(f"largest change of a mean {worst:.1%}; Lookup at least 10% shorter and within 10% at {short} of 6")
    m = np.mean([np.mean([Z[f"loo_{t}"].mean(0) for t in v], 0) for v in K.SITE.values()], 0)
    L.append(f"leave-one-out, 500 splits: {m[1]:.2f} readings, {100 * m[0]:.1f}% misses")
    (H / "more.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

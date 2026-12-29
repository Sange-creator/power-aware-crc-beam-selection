"""Best list and fixed search in recorded order (G22), Site 6 mirrored. Own process: G22 repairs scenario 3 itself."""
import multiprocessing as mp
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

P2 = Path(__file__).resolve().parents[1]
sys.path[1:1] = [str(P2 / "G22")]
import lag as K  # noqa: E402

old, C = np.load(P2 / "G22/results.npz"), ("C1", "C2")
for g in C:
    K.W.X.fixed(g, 0), K.W.X.Q.fixed(g)
a = np.array(K.job(("roll0", "C1", 0)))
assert np.abs(a - old["roll0_C1"][0]).max() == 0
for g in C:
    K.G.site(g)["a"] = -K.G.site(g)["a"]
with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex:
    Z = {f"{k}_{g}": np.array(list(ex.map(K.job, [(k, g, s) for s in range(100)], chunksize=5))) for k in ("roll0", "roll1") for g in C}
for n, z in Z.items():
    assert np.abs(z[:, :, 2] - old[n][:, :, 2]).max() == 0  # the fixed search uses no direction
    print(n, "best list, misses and readings, old", old[n][:, :, 1].mean((0, 1)).round(3), "new", z[:, :, 1].mean((0, 1)).round(3))
np.savez(Path(__file__).resolve().parent / "roll.npz", **Z)

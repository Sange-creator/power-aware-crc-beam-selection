"""G64 CPU portion. Three workers alongside one network worker."""

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"
H = Path(__file__).resolve().parent
P = H.parent
sys.path[1:1] = [str(P / d) for d in ("G63", "G48", "G40", "G55")]
import numpy as np
import torch

torch.set_num_threads(1)
torch.backends.mps.is_available = lambda: False
import g63, g48, g40, ei40, g39, order

g63.mirror()
assert order.g51.G is g63.G
g37 = g63.g37
g37.H = g40.H = ei40.H = g48.H = g63.S7.H = H


def play(job):
    kind, g, n = job
    target = H / f"{kind}{n}_{g}.npz"
    if target.exists():
        return
    if kind == "budget":
        g40.gpjob((n, g))
        ei40.play((n, g))
        np.savez(target, **{"list": g40.listjob((n, g))})
    elif kind == "ucb":
        g37.gpjob((g, n))
    elif kind == "lists":
        g48.cpujob(("list", g))
    elif kind == "ordered":
        np.savez(
            target,
            tree=np.stack([order.job((g, s)) for s in reversed(range(10))]),
            gp=np.stack([g63.S7.order_job((g, s)) for s in range(10)]),
        )
    elif kind == "rolling":
        np.savez(
            target,
            count=np.stack([g48.orderjob((g, s, "cpu")) for s in range(10)]).reshape(
                10, 1, -1, 4, 4
            ),
        )
    else:
        count = kind == "count"
        cut = 0.02 if count else g48.ei_cut()
        player = g48.beamcount() if count else None
        rows = []
        for j, t in enumerate(g37.real(g)):
            d, p = (
                player(t, n)
                if count
                else g39.search(64, (t,), t["V"], t["dB"], 0.0, 48, n)
            )
            rows.append(g48.served(g37.D, d, p, cut, n))
            if j == 0:
                trace = {}
            trace[f"ok{j}"] = (d >= -1)[None]
            trace[f"p{j}"] = p[None]
        g48.save(kind + str(n), g, rows)
        np.savez(H / f"trace_{kind}{n}_{g}.npz", **trace)
    if not target.exists():
        np.savez(target, complete=True)
    print(job, flush=True)


if __name__ == "__main__":
    start = time.time()
    (H / "FROZEN.json").write_bytes((P / "G57/FROZEN.json").read_bytes())
    settings = [
        ("ordered", 0),
        ("ei", 4),
        ("ei", 1),
        ("count", 1),
        ("lists", 0),
        ("ucb", 1),
        ("ucb", 4),
        ("rolling", 0),
    ]
    settings.extend(("budget", n) for n in g40.NC)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(play, [(k, g, n) for k, n in settings for g in g63.C]))
    print(time.time() - start)

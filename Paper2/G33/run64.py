"""PROTOCOL.md. python3 run64.py sim <net|rival> | real <site,...> <net|rival> | cut | score"""
import json
import sys
import time

import numpy as np

import data64 as D
from data64 import H

SRC = ("A", "B", "E")
SITES = ("A", "B", "E", "F", "H", "C1", "C2")
SETS = ((1, 25), (4, 25), (1, 0))
CUTS = (0, .02, .05, .1, .2, .4)
NAMES = ("g33_0", "g33_1", "g33_2")
NSIM = 12


def player(what):
    if what == "rival":
        import rival64 as R
        h, B, m = R.frozen()
        B = {**B}

        def f(t, b):
            ok, F = R.run(h, B, t, b)
            return ok[None], R.chance(m, F)[None]
        return f
    import net64
    N = [net64.nets([n]) for n in NAMES if (D.OUT.parent / f"g28_models/{n}.pt").exists()]
    return lambda t, b: tuple(np.stack(x) for x in zip(*[net64.play(n, t, b) for n in N]))


def traces(what, tasks, out):
    f, t0 = player(what), time.time()
    for b, nc in SETS:
        O, P = zip(*[f(t, b) for t in tasks(nc)])
        u = min(o.shape[1] for o in O) if out.startswith("sim") else None
        assert u is None or u > 25
        np.savez(H / f"trace_{out}_{what}_{b}_{nc}.npz", **{f"ok{i}": o for i, o in enumerate(O)}, **{f"p{i}": p.astype(np.float32) for i, p in enumerate(P)})
        print(what, out, b, nc, round(time.time() - t0), "s", flush=True)


def result(what, out, b, nc, cuts, W=None):
    """run x cut x task x (miss, readings, rounds, no stop)"""
    z = np.load(H / f"trace_{out}_{what}_{b}_{nc}.npz")
    n = len(z.files) // 2
    o = np.zeros((len(z["ok0"]), len(cuts), n, 4))
    for i in range(n):
        ok, p = z[f"ok{i}"], z[f"p{i}"]
        w = W[i] if W else np.full(ok.shape[1] - 19, 1 / (ok.shape[1] - 19))
        for r in range(len(ok)):
            for c, cut in enumerate(cuts):
                m, k, d = D.stop(ok[r], p[r], cut, b)
                o[r, c, i] = (m * w).sum(), (k * w).sum(), (d * w).sum(), ((k == 64) * w).sum()
    return o


def simtasks(nc):
    return [D.task(D.raw(n), [50, j, s], nc) for j, n in enumerate(D.names(True)) for s in range(NSIM)]


if __name__ == "__main__":
    if sys.argv[1] == "sim":
        traces(sys.argv[2], simtasks, "sim")
    if sys.argv[1] == "cut":
        C, L = {}, ["SIMULATED development cities, 64 beams: readings (misses) by cut " + str(CUTS)]
        for b, nc in SETS:
            for w in ("net", "rival"):
                o = result(w, "sim", b, nc, CUTS).mean((0, 2))
                L.append(f"{b} per round, {nc:2d} local sweeps {w:6s}" + " ".join(f"{x[1]:.1f} ({x[0]:.3f})" for x in o))
                if (b, nc) == (1, 25):
                    C[w] = CUTS[int(o[:, 1].argmin())]
        for w in ("net", "rival"):
            o = result(w, "sim", 1, 25, [C[w]])[:, 0].reshape(-1, len(D.names(True)), NSIM, 4).mean(2)
            L.append(f"{w} at cut {C[w]}, by run: {o[..., 1].mean(1).round(2)}, misses {o[..., 0].mean(1).round(3)}; by tower " + " ".join(f"{v:.1f}" for v in o[..., 1].mean(0)))
        (H / "cuts.json").write_text(json.dumps(C) + "\n")
        (H / "sim.txt").write_text("\n".join(L) + "\n")
        print("\n".join(L))
    if sys.argv[1] in ("real", "zero"):
        SETS = ((1, 0),) if sys.argv[1] == "zero" else SETS
        for g in sys.argv[2].split(","):
            assert g in SRC or (H / "FROZEN").exists(), "not before the freeze"
            src = tuple(x for x in SRC if x != g)
            traces(sys.argv[3], lambda nc: [D.measured(g, src, s, nc)[0] for s in range(100)], g)
    if sys.argv[1] == "score":
        C, sites = json.load(open(H / "cuts.json")), [g for g in SITES if (H / f"trace_{g}_rival_1_25.npz").exists() and (H / f"trace_{g}_net_1_25.npz").exists()]
        old = {**np.load(H.parent / "G13/dev.npz"), **np.load(H.parent / "G13/results.npz")}
        on = ["kernel", "Free", "Point", "Lookup", "simple"]
        L, R, S = ["MEASURED, exploratory (all sites used before). Readings (misses)"], {}, {}
        for g in sites:
            W = [D.measured(g, tuple(x for x in SRC if x != g), s)[1] for s in range(100)]
            for b, nc in SETS:
                R[g, b, nc] = {w: result(w, g, b, nc, [C[w]], W)[:, 0] for w in ("net", "rival")}
        J = [("C", ["C1", "C2"])] if "C2" in sites else []
        J = [(g, [g]) for g in sites if g[0] != "C"] + J
        for b, nc in SETS:
            L.append(f"\n{b} per round, {nc} local sweeps")
            T = []
            for nm, gs in J:
                x = np.concatenate([np.mean([R[g, b, nc][w] for g in gs], 0) for w in ("net", "rival")])
                rows = [f"net {i}" for i in range(len(x) - 1)] + ["BeamCount-64"]
                M, E, sd = x[..., 0].mean(1), x[..., 1].mean(1), x[..., 0].std(1) / 10
                if (b, nc) == (1, 25):
                    q = np.mean([old[f"{g}_6"][:, :5] for g in gs], 0)
                    rows, M, E, sd = rows + on, np.r_[M, q[..., 0].mean(0)], np.r_[E, q[..., 1].mean(0)], np.r_[sd, q[..., 0].std(0) / 10]
                T.append(np.stack([M, E, M <= .1 + 2 * sd], 1))
                L.append(f"{nm}: " + "  ".join(f"{r} {e:.1f} ({m:.3f}{'' if m <= .1 + 2 * s else ' OVER'})" for r, m, e, s in zip(rows, M, E, sd)) + f" | rounds net {x[:-1, :, 2].mean():.1f}, no stop {x[:-1, :, 3].mean():.3f} against {x[-1, :, 3].mean():.3f}")
            T = np.stack(T)
            L.append("mean: " + "  ".join(f"{r} {v:.2f}" for r, v in zip(rows, T[..., 1].mean(0))))
            if (b, nc) == (1, 25):
                n = rows.index("BeamCount-64")
                ri = min((i for i in range(n, len(rows) - 1) if T[:, i, 2].all()), key=lambda i: T[:, i, 1].mean())
                L.append(f"best single rival: {rows[ri]}. " + "; ".join(f"net {i}: {1 - T[:, i, 1].mean() / T[:, ri, 1].mean():+.1%}, fewer at {(T[:, i, 1] < T[:, ri, 1]).sum()} of {len(J)}, target kept at {int(T[:, i, 2].sum())}" for i in range(n)))
                L.append("best rival of each site, chosen afterwards: " + " ".join(f"{nm} {rows[n + int(np.where(t[n:-1, 2] > 0, t[n:-1, 1], 99).argmin())]} {1 - t[:n, 1].mean() / np.where(t[n:-1, 2] > 0, t[n:-1, 1], 99).min():+.0%}" for (nm, _), t in zip(J, T)))
        (H / "summary.txt").write_text("\n".join(L) + "\n")
        print("\n".join(L))

"""PROTOCOL.md, Amendment 2. python3 order.py run | time"""
import json
import os
import sys
import time

os.environ["OMP_NUM_THREADS"] = "1"
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import numpy as np  # noqa: E402

import g55c as M  # noqa: E402
import g51  # noqa: E402

sys.path.insert(1, str(M.P2 / "G44"))
import g44 as O  # noqa: E402

g51.g37.s2.load = g51.g37.load  # one repair of scenario 3 only (E39)
assert len(g51.G.site("B")["r"]) == 3042, "scenario 3 repaired twice"

fold = lambda g: g if g in "ABE" else "all"  # noqa: E731
kern = lambda g: (json.load(open(M.P2 / "G51/picks.json"))[g] if g in "ABE" else json.load(open(M.H / "list_all.json")))["kernel"]  # noqa: E731


def load(g):
    return M.pickle.load(open(M.H / f"m_V3_{fold(g)}.pkl", "rb")), json.load(open(M.H / f"h_V3_{fold(g)}.json"))["setting"]


def rank(m, h, t):
    F, u, p = M.prepare(m, t)
    o = M.greedy(p, h["c"], h["w"])
    return np.minimum.accumulate(M.prob(m["prefix"], M.prefix(p, o, u)), 1), o


def job(a):
    g, s = a
    (m, h), k, G, R = load(g), kern(g), g51.G, []
    for i, (c, ca, te) in enumerate(O.sets(g, s)):
        if i % 4 not in (0, 2):  # never; every drive
            continue
        t = O.task(g, c, ca, te)
        v = M.oneround(t, *rank(m, h, t))
        n = g51.length(G.site(g), k, O.src(g), c, ca)
        d = -np.take_along_axis(G.site(g)["dB"][te], g51.order(G.site(g), k, O.src(g), c, te)[:, :n], 1).max(1)
        R.append([((x > 1).mean(), y.mean()) for x, y in ((v[0][0], v[0][1]), (v[1][0], v[1][1]), (d, np.full(len(d), n)))])
    return np.array(R).reshape(-1, 2, 3, 2)  # drive, arm, method, (miss, readings)


def run():
    J = [(g, s) for g in O.SITES for s in range(O.draws(g))][::-1]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(job, J))
    Z = {g: np.stack([r for (x, _), r in zip(J, R) if x == g]) for g in O.SITES}
    np.savez(M.H / "order.npz", **Z)
    L = ["MEASURED, exploratory, recorded order, sites A B E F H C"]
    for i, nm in enumerate(("trees, own length", "trees, common length", "tuned list")):
        for a, an in enumerate(("never renewed", "one sweep per drive")):
            v = np.array([Z[g][:, :, a, i].mean((0, 1)) for g in O.SITES])
            v = np.r_[v[:5], [v[5:].mean(0)]]
            L.append(f"{nm:21s} {an:20s} misses {(100 * v[:, 0]).round(1)} kept (12%) at {(v[:, 0] <= .12).sum()} of 6 | readings {v[:, 1].round(1)} mean {v[:, 1].mean():.2f}")
    (M.H / "order.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def clock():
    T = []
    for g in "ABE":
        (m, h), k, G = load(g), kern(g), g51.G
        for j in range(10):
            c, ca, te, _ = g51.g37.M.split6(g, 1301, j)
            t, _ = M.D.measured(g, O.src(g), j)
            G.site(g)
            for q in range(10):
                x = {**t, **{z: t[z][19 + q:20 + q] for z in ("r", "a", "V", "dB")}}
                f = (lambda: rank(m, h, x)), (lambda: g51.order(G.site(g), k, O.src(g), c, te[q:q + 1]))
                T.append([np.median([(lambda s: (y(), time.perf_counter() - s)[1])(time.perf_counter()) for _ in range(3)]) for y in f])
    T = 1000 * np.array(T)
    s = f"ms per request, one thread, trees and list: median {np.median(T, 0).round(2)}, 95th percentile {np.percentile(T, 95, 0).round(2)}, requests {len(T)}"
    (M.H / "time.txt").write_text(s + "\n")
    print(s)


if __name__ == "__main__":
    t0 = time.time()
    {"run": run, "time": clock}[sys.argv[1]]()
    print(round(time.time() - t0), "s")

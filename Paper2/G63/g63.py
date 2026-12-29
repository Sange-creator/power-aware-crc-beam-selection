"""PROTOCOL.md. python3 g63.py check | net | cpu"""
import json
import multiprocessing as mp
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / d) for d in ("G61", "G57", "G46")]
import mixed as MX  # noqa: E402
import g57 as S7  # noqa: E402
import rounds as L6  # noqa: E402

Q, X, g37 = MX.Q, MX.X, MX.g37
G, C = Q.g44.G, ("C1", "C2")
assert G is g37.M.G and G is S7.g44.G and len(G.site("B")["r"]) == 3042


def seen(g):
    """sign of the correlation of beam and direction in every context set, mixed and recorded"""
    t = G.site(g)
    c = [g37.M.split6(g, 1301, j)[0] for j in range(100)] + [x[0] for s in range(Q.g44.draws(g)) for x in Q.g44.sets(g, s)]
    return np.array([np.corrcoef(t["y"][i], t["a"][i])[0, 1] for i in c])


def mirror():
    for g in C:
        G.site(g)["a"] = -G.site(g)["a"]


def net():
    mirror()
    Q.SITES = MX.SITES = S7.SITES = C
    Q.H = MX.H = S7.H = H
    S7.RHO = (14,)
    MX.play()
    Q.net()
    (H / "FROZEN.json").write_text((P2 / "G57/FROZEN.json").read_text())
    (H / "net.npz").rename(H / "order_net.npz")
    S7.net()
    (H / "net.npz").rename(H / "batch_net.npz")


def cpujob(a):
    k, g, s = a
    if k == "gp":  # mixed drives
        import g39
        T, (t, w) = MX.lam("gp"), Q.D.measured(g, g37.src(g), s)
        ok, p = g39.search(64, (t,), t["V"], t["dB"] >= -1, 0., 48, 4)
        x = Q.score_(p, Q.CUT["gp"])
        c = np.sort(X.low(ok[:19], x[:19]))
        return [MX.stats(ok[19:], x[19:], l, w) for l in (c[1], *(T[v][0] for v in Q.LEV), c[0])]
    if k == "ordergp":
        return Q.gpjob((g, s))
    if k == "batchgp":
        return S7.gp_job((g, s))[0]
    if k == "lists":
        return X.lists((g, s))
    if k == "old":
        return L6.job(("old", g, json.load(open(P2 / "G13/tuned.json"))["final 6"]["kernel"], s))
    if k == "new":
        return L6.job(("new", g, json.load(open(P2 / "G37/tuned.json"))["final 6"], s))
    sys.path[1:1] = [str(P2 / "G55")]
    import frozen as F
    if k == "trees":
        return F.M._site(("V3", g, F.M.DEV, [s], "all"))[0]
    h, t = json.load(open(P2 / "G55/list_all.json"))["kernel"], G.site(g)
    c, ca, te, w = g37.M.split6(g, 1301, s)
    n = F.g51.length(t, h, F.M.DEV, c, ca)
    d = -np.take_along_axis(t["dB"][te], F.g51.order(t, h, F.M.DEV, c, te)[:, :n], 1).max(1)
    return F.M.stats(d, np.full(len(d), float(n)), np.ones(len(d)), w)


def cpu():
    mirror()
    J = [(k, g, s) for k in ("gp", "ordergp", "batchgp", "lists", "old", "new", "trees", "tuned") for g in C for s in range(10 if k in ("ordergp", "lists") else 100)]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex:
        R = list(ex.map(cpujob, J, chunksize=2))
    o = {}
    for k in dict.fromkeys(j[0] for j in J):
        for g in C:
            v = [r for r, j in zip(R, J) if j[:2] == (k, g)]
            if k == "ordergp":
                o |= {f"order_{n}_{g}": np.concatenate([x[i] for x in v]) for i, n in enumerate(("ok", "p", "n"))}
            else:
                o[f"{k}_{g}"] = np.array(v)
    np.savez(H / "cpu.npz", **o)


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "check":
        L = ["correlation of beam and direction in the context sweeps, smallest and largest over all draws"]
        for g in Q.SITES:
            r = seen(g)
            L.append(f"  {g}: {r.min():+.2f} to {r.max():+.2f}, {'sign turned' if (r > 0).all() else 'sign kept' if (r < 0).all() else 'MIXED'}")
        (H / "check.txt").write_text("\n".join(L) + "\n")
        print("\n".join(L))
    else:
        {"net": net, "cpu": cpu}[sys.argv[1]]()
    print(sys.argv[1], round(time.time() - t0), "s")

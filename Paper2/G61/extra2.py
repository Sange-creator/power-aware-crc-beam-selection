"""PROTOCOL.md, Amendment 2. python3 extra2.py lists | score"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import g61 as Q

SITES, P2, H = Q.SITES, Q.P2, Q.H
six = lambda v: np.array([*v[:5], (v[5] + v[6]) / 2])  # noqa: E731
low = lambda o, s: np.where(o, np.inf, s).min(-1)  # noqa: E731


def lists(a):
    """Misses of the tuned list and of the trees at every common length: drive x arm x list x 64"""
    sys.path[1:1] = [str(P2 / "G55")]
    import order as R
    g, s = a
    (m, h), k, G, o = R.load(g), R.kern(g), R.g51.G, []
    for c, ca, te in Q.sets(g, s):
        dB = G.site(g)["dB"][te]
        t = Q.g44.task(g, c, ca, te)
        v = []
        for r in (R.g51.order(G.site(g), k, R.O.src(g), c, te), R.rank(m, h, t)[1][19:]):
            v.append(~np.maximum.accumulate(np.take_along_axis(dB, r, 1) >= -1, 1))
        o.append([x.mean(0) for x in v])
    return np.array(o).reshape(-1, 2, 2, o[0][0].shape[0]) if len({x.shape for y in o for x in y}) == 1 else o


def curve(path, runs, cut):
    z = np.load(path)
    return [(z[f"ok{i}"].reshape(runs, -1, 12), Q.score_(z[f"p{i}"].reshape(runs, -1, 12), cut)) for i in range(len(z.files) // 2)]


def levels(T, runs):
    """threshold per level and run; misses at each of the 15 development towers"""
    lam = {a: [Q.level(np.concatenate([low(o[r], s[r]) for o, s in T]), a) for r in range(runs)] for a in Q.LEV}
    tow = {a: np.array([[Q.play(o[r], s[r], lam[a][r])[:, 0].mean() for r in range(runs)] for o, s in T]).mean(1).reshape(15, -1).mean(1) for a in Q.LEV}
    return lam, tow, next(a for a in Q.LEV if tow[a].max() <= .1)


def rec(m, g, lam, runs):
    """recorded order, first sweeps: draw x drive x run x (miss, readings, rounds)"""
    W = np.load(H / f"{m}.npz")
    ok, s, n = W[f"ok_{g}"][:, :, 19:], Q.score_(W[f"p_{g}"], Q.CUT[m])[:, :, 19:], W[f"n_{g}"]
    v = Q.play(ok, s, np.array(lam)[None, :, None, None])
    v = np.concatenate([v, np.where(v[..., 1:] == 64, 13, v[..., 1:] / 4)], -1)
    w = np.arange(10)[None] < n[:, None]
    v = (v * (w / w.sum(1, keepdims=True))[:, None, :, None]).sum(2)
    return v.reshape(Q.g44.draws(g), -1, 2, runs, 3)[:, :, 0]


def score():
    L, held = ["Amendment 2. Sites A B E F H C"], {}
    f = lambda nm, x: L.append(f"{nm:44s} misses {(100 * x[:, 0]).round(1)} mean {100 * x[:, 0].mean():.1f} worst {100 * x[:, 0].max():.1f} | readings {x[:, 1].mean():.2f} rounds {x[:, 2].mean():.2f} | cost at 14: {(x[:, 1] + 14 * x[:, 2]).mean():.1f}")  # noqa: E731
    for m, path in (("net", "G37/trace_net4_sim.npz"), ("gp", "G39/trace_ei4_sim.npz")):
        runs = 3 if m == "net" else 1
        lam, tow, a0 = levels(curve(P2 / path, runs, Q.CUT[m]), runs)
        L.append(f"{m}: worst simulated tower by level " + ", ".join(f"{100 * a:.0f}%: {100 * t.max():.1f}" for a, t in tow.items()) + f" -> level {100 * a0:.0f}%")
        for a in Q.LEV:
            v = [rec(m, g, lam[a], runs) for g in SITES]
            x = six([u.mean((0, 1, 2)) for u in v])
            f(f"  {m} copied {100 * a:.0f}%{' (chosen in simulation)' if a == a0 else ''}, recorded", x)
            if (x[:, 0] <= .1).all():
                held.setdefault(m, (a, x))
            if a == a0:
                chosen = x
                by = np.array([six([u[:, :, r].mean((0, 1)) for u in v])[:, 0] for r in range(runs)])
                win = {g: max(np.convolve(u[..., 0].mean((0, 2)), np.ones(10) / 10, "valid")) for g, u in zip(SITES, v) if u.shape[1] >= 10}
                L.append(f"    worst site by run {(100 * by.max(1)).round(1)}; worst ten drives {({k: round(100 * float(w), 1) for k, w in win.items()})}")
        if m == "net":
            net, a_net = chosen, a0
    Z = np.load(H / "lists.npz")
    for i, nm in enumerate(("tuned list", "trees")):
        c = six([Z[g][:, :, 0, i].mean((0, 1)) for g in SITES])  # site x length
        n = int(np.argmax((c <= .1).all(0))) + 1
        own = np.argmax(c <= .1, 1) + 1
        x = np.c_[c[:, n - 1], np.full(6, n), np.ones(6)]
        f(f"  {nm}, shortest common length that holds", x)
        L.append(f"    shortest length by site {own}, mean {own.mean():.1f}; misses at {8} beams {(100 * c[:, 7]).round(1)}")
        held[nm] = (n, x)
    L.append(f"MARK D: {'MET' if (net[:, 0] <= .1).all() else 'FAILED'} (network, level {100 * a_net:.0f}%, worst site {100 * net[:, 0].max():.1f}%)")
    riv = {k: round(float(v[1][:, 1].mean()), 2) for k, v in held.items() if k != "net"} | {"fixed search": 11.32}
    L.append(f"MARK E: {'MET' if (net[:, 0] <= .1).all() and net[:, 1].mean() < min(riv.values()) else 'FAILED'}: network {net[:, 1].mean():.2f} against {riv}")
    L.append("\nMIXED drives, calibration users as test users, own simulated threshold")
    for nm, d in (("full", None), ("no Tempe", "G45/trace_64_c23"), ("8 cities", "G45/trace_64_c8"), ("3 cities", "G45/trace_64_c3"), ("one ideal signal", "G38/trace_64_plain"), ("no matching", "G38/trace_64_nomatch"), ("no exchange", "G38/trace_64_noattn")):
        p = lambda g: P2 / (f"G37/trace_net4_{g}.npz" if d is None else f"{d}_{g}.npz")  # noqa: E731
        lam, tow, a0 = levels(curve(p("sim"), 3, .05), 3)
        for a in Q.LEV[:3]:
            v = []
            for g in SITES:
                T = curve(p(g), 3, .05)
                v.append(np.mean([[Q.play(o[r, :19], s[r, :19], lam[a][r]).mean(0) for r in range(3)] for o, s in T], (0, 1)))
            x = six(np.array(v))
            L.append(f"  {nm:17s} {100 * a:2.0f}%{'*' if a == a0 else ' '} misses {(100 * x[:, 0]).round(1)} mean {100 * x[:, 0].mean():.1f} | readings {x[:, 1].mean():.2f}")
    (H / "extra2.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "lists":
        J = [(g, s) for g in SITES for s in range(Q.g44.draws(g))][::-1]
        with ProcessPoolExecutor(4) as ex:
            R = list(ex.map(lists, J))
        np.savez(H / "lists.npz", **{g: np.stack([np.asarray(r) for (x, _), r in zip(J, R) if x == g]) for g in SITES})
    else:
        score()

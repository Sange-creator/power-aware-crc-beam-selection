"""PROTOCOL.md, Amendment 3. python3 mixed.py play | score"""
import sys
import time

import numpy as np

import extra2 as X
import g61 as Q

sys.path[1:1] = [str(Q.P2 / "G37")]
import g37  # noqa: E402

SITES, P2, H = Q.SITES, Q.P2, Q.H
g37.s2.load = g37.load  # one repair only (E39)
assert len(Q.g44.G.site("B")["r"]) == 3042


def lam(m):
    r = 3 if m == "net" else 1
    return X.levels(X.curve(P2 / ("G37/trace_net4_sim.npz" if m == "net" else "G39/trace_ei4_sim.npz"), r, Q.CUT[m]), r)[0]


def stats(ok, s, l, w):
    v = Q.play(ok, s, l)
    return np.r_[w @ v, w @ np.where(v[:, 1] == 64, 13, v[:, 1] / 4)]


def play():
    N, pack, rule, g36 = Q.g44.world()
    T, o, t0 = lam("net"), {}, time.time()
    for g in SITES:
        R = np.zeros((3, 100, 5, 3))
        for j in range(100):
            t, w = Q.D.measured(g, g37.src(g), j)
            b = pack(t)
            for r, net in enumerate(N):
                ok, p = g37.lazy(g36, net, *b, 4, rule, .05, T[.01][r])
                s = Q.score_(p, .05)
                loc = np.sort(X.low(ok[:19], s[:19]))[1]
                R[r, j] = [stats(ok[19:], s[19:], l, w) for l in (loc, *(T[a][r] for a in Q.LEV))]
        o[g] = R
        print(g, round(time.time() - t0), "s", flush=True)
    np.savez(H / "mixed_net.npz", **o)


def score():
    o, T = {}, lam("gp")
    for g in SITES:
        z, R = np.load(P2 / f"G39/trace_ei4_{g}.npz"), np.zeros((1, 100, 5, 3))
        for j in range(100):
            w = Q.D.measured(g, g37.src(g), j)[1]
            ok, s = z[f"ok{j}"].reshape(-1, 12), Q.score_(z[f"p{j}"].reshape(-1, 12), Q.CUT["gp"])
            loc = np.sort(X.low(ok[:19], s[:19]))[1]
            R[0, j] = [stats(ok[19:], s[19:], l, w) for l in (loc, *(T[a][0] for a in Q.LEV))]
        o[g] = R
    np.savez(H / "mixed_gp.npz", **o)
    L = ["MEASURED, exploratory, mixed drives, test users, 100 splits. Sites A B E F H C"]
    M = np.load(P2 / "G37/table.npz")["net4"].mean(1)
    for m in ("net", "gp"):
        z = np.load(H / f"mixed_{m}.npz")
        x = np.array([X.six([z[g][:, :, i].mean((0, 1)) for g in SITES]) for i in range(5)])
        if m == "net":
            print("difference from G37, local and 10%:", np.abs(x[0, :, 0] - M[:, 0, 0]).max(), np.abs(x[1, :, 0] - M[:, 2, 0]).max())
            assert np.abs(x[0, :, 0] - M[:, 0, 0]).max() < .003 and np.abs(x[1, :, 0] - M[:, 2, 0]).max() < .003
        for i, nm in enumerate(("local", *(f"copied {100 * a:.0f}%" for a in Q.LEV))):
            L.append(f"{m:4s}{nm:12s} misses {(100 * x[i, :, 0]).round(1)} mean {100 * x[i, :, 0].mean():.1f} worst {100 * x[i, :, 0].max():.1f} | readings {x[i, :, 1].mean():.2f} rounds {x[i, :, 2].mean():.2f} | cost at 14 {(x[i, :, 1] + 14 * x[i, :, 2]).mean():.1f}")
    (H / "mixed.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"play": play, "score": score}[sys.argv[1]]()

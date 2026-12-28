"""PROTOCOL.md. python3 g44.py check | net | gp | score"""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent; P2 = H.parent
sys.path[1:1] = [str(P2 / d) for d in ("G22", "G39", "G33")]
import lag as K  # noqa: E402  (repairs scenario 3)
import data64 as D  # noqa: E402
W, G = K.W, K.G
SITES = ("A", "B", "E", "F", "H", "C1", "C2")
ARMS = ("never", "calibration only", "every drive", "every 4th drive")
src = lambda g: tuple(x for x in "ABE" if x != g)  # noqa: E731
draws = lambda g: 4 if g == "H" else 10  # noqa: E731


def sets(g, s):
    """drive x arm: (context, calibration, test rows)"""
    w = {k: list(W.windows(g, s, k)) for k in (0, 1, 4)}
    d = G.site(g)["d"]; o = []
    for n, m, f in zip(w[0], w[1], w[4]):
        assert n[0] == m[0] == f[0] and np.array_equal(n[3], m[3]) and np.array_equal(n[3], f[3])
        for c, a in ((n[1], n[2]), (n[1], m[2]), (m[1], m[2]), (f[1], f[2])):
            assert max(d[np.r_[c, a]]) < n[0] and len(c) == 25 and len(a) == 19 and not set(c) & set(a)
            o.append((c, a, n[3]))
    return o


def task(g, c, a, te):
    """As data64.measured() for given rows."""
    t = G.site(g)
    ang = (G.aim(t, c, G.slope(src(g))) - 31.5) * D.STEP
    R = 10 * np.log10(t["P"])
    return D.form(R - R[c].min(), t["r"], ang, c, np.r_[a, te])


def result(ok, p, n, cut):
    return [v[:n].mean() for v in D.stop(ok[:19 + n], p[:19 + n], cut, 4)]


def runs(N, pack, rule, g36, T):
    """net x set x (miss, readings, rounds); sets padded to 29 users and played 32 at a time"""
    import torch
    o = np.zeros((len(N), len(T), 3))
    for j in range(0, len(T), 32):
        B = []
        for t, n in T[j:j + 32]:
            q = np.r_[np.arange(19 + n), np.zeros(10 - n, int)]
            B.append(pack(t | {k: t[k][q] for k in ("r", "a", "V", "dB")}))
        b = {k: torch.cat([x[0][k] for x in B]) for k in B[0][0]}; dB, V = (torch.cat([x[i] for x in B]) for i in (1, 2))
        for i, m in enumerate(N):
            ok, p = g36.search(m, b, dB, V, 4, 48, rule)
            for k, (_, n) in enumerate(T[j:j + 32]): o[i, j + k] = result(ok[k], p[k], n, .05)
    return o


def world():
    sys.path[1:1] = [str(P2 / "G36")]
    import g36
    N, pack, _ = g36.world(64)
    return N, pack, g36.rule(64), g36


def gpjob(a):
    import g39
    g, s = a; o = []
    for c, ca, te in sets(g, s):
        t = task(g, c, ca, te)
        o.append(result(*g39.search(64, (t,), t["V"], t["dB"] >= -1, 0., 48, 4), len(te), json.load(open(P2 / "G39/cut64.json"))))
    return np.array(o)


def main(what):
    t0 = time.time()
    if what == "check":
        for g in SITES: sets(g, 0)
        N, pack, rule, g36 = world(); S = sets("A", 0)[:6]
        T = [(task("A", *x), len(x[2])) for x in S]; a = runs(N, pack, rule, g36, T)
        b = np.zeros_like(a)
        for j, (t, n) in enumerate(T):  # one set at a time, no padding
            for i, m in enumerate(N): ok, p = g36.search(m, *pack(t), 4, 48, rule); b[i, j] = result(ok[0], p[0], n, .05)
        print("order and separation of all windows correct; batched against single, largest difference", np.abs(a - b).max())
    if what == "net":
        N, pack, rule, g36 = world(); o = {}
        for g in SITES:
            r = []
            for s in range(draws(g)):
                T = [(task(g, *x), len(x[2])) for x in sets(g, s)]
                r.append(runs(N, pack, rule, g36, T).reshape(3, -1, 4, 3))
            o[g] = np.stack(r); print(g, (100 * o[g][..., 0].mean((0, 1, 2))).round(1), round(time.time() - t0), "s", flush=True)
            np.savez(H / "net.npz", **o)  # draw x net x drive x arm x (miss, readings, rounds)
    if what == "gp":
        J = [(g, s) for g in SITES for s in range(draws(g))]
        with ProcessPoolExecutor(3) as ex: R = list(ex.map(gpjob, J))
        np.savez(H / "gp.npz", **{g: np.stack([r for (x, _), r in zip(J, R) if x == g]).reshape(draws(g), 1, -1, 4, 3) for g in SITES})
    if what == "score":
        L = ["MEASURED, exploratory, drive order, sites A B E F H C. PROTOCOL.md"]
        six = lambda f: np.array([*(f(g) for g in SITES[:5]), (f("C1") + f("C2")) / 2])  # noqa: E731
        n, e, r = np.load(H / "net.npz"), np.load(H / "gp.npz"), np.load(P2 / "G22/results.npz"); X = {}
        for nm, z in (("network", n), ("GP-EI", e)):
            for i, a in enumerate(ARMS): X[nm, a] = six(lambda g: z[g][:, :, :, i].mean((0, 1, 2)))
        for nm, i in (("list", 1), ("fixed search", 2), ("Lookup", 0)):
            for a, k in (("never", 0), ("every drive", 1)): X[nm, a] = six(lambda g: np.r_[r[f"roll{k}_{g}"][:, :, i].mean((0, 1)), np.nan])
        for (nm, a), v in X.items():
            L.append(f"  {nm:12s} {a:17s} misses {(100 * v[:, 0]).round(1)} kept at {(v[:, 0] <= .12).sum()} of 6 | readings {v[:, 1].round(1)} mean {v[:, 1].mean():.2f} | rounds {v[:, 2].mean():.2f}")
        L.append("  network every drive, by training run: " + "; ".join(str((100 * six(lambda g: n[g][:, i, :, 2, 0].mean())).round(1)) for i in range(3)))
        L.append("  SE over later drives, network every drive: " + str((100 * six(lambda g: n[g][:, :, :, 2, 0].mean((0, 1)).std(ddof=1) / n[g].shape[2] ** .5)).round(1)))
        p, l, f = X["network", "every drive"], X["list", "every drive"], X["fixed search", "every drive"]; k = (p[:, 0] <= .12).sum(); sv = 1 - p[:, 1].mean() / l[:, 1].mean()
        L.append(f"MARK 1 repaired: {k} of 6 -> {'MET' if k >= 5 else 'FAILED'}. MARK 2: {100 * sv:.0f}% fewer readings than the renewed list -> {'MET' if sv >= .1 else 'FAILED'}")
        d = f[:, 1] - p[:, 1]
        L.append(f"Price against the renewed fixed search: saves {d.round(1)} readings, one sweep repaid after {(64 / d).round(0)} requests; mean {64 / d.mean():.0f}")
        g = X["GP-EI", "every drive"]; L.append(f"Network against GP-EI, both renewed: {100 * (1 - p[:, 1].mean() / g[:, 1].mean()):.0f}% fewer readings")
        (H / "summary.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
    print(what, round(time.time() - t0), "s", file=sys.stderr)


if __name__ == "__main__": main(sys.argv[1])

"""PROTOCOL.md, Amendment 1. python3 extra.py  (after g61.py net and gp)"""
import numpy as np
import g61 as Q

L = ["Amendment 1. Sites A B E F H C"]
for m in ("net", "gp"):
    runs = 3 if m == "net" else 1
    f = lambda g: np.load(Q.P2 / (f"G37/trace_net4_{g}.npz" if m == "net" else f"G39/trace_ei4_{g}.npz"))  # noqa: E731
    z = f("sim")
    T = [(z[f"ok{i}"].reshape(runs, -1, 12), Q.score_(z[f"p{i}"].reshape(runs, -1, 12), Q.CUT[m])) for i in range(len(z.files) // 2)]
    lam = [Q.level(np.concatenate([np.where(o[r], np.inf, s[r]).min(-1) for o, s in T]), .1) for r in range(runs)]
    n = len(T) // 15
    names = Q.D.names(True)
    assert len(T) % 15 == 0
    q = np.array([[Q.play(o[r], s[r], lam[r])[:, 0].mean() for r in range(runs)] for o, s in T]).mean(1)
    # order of the tasks: see G33/run64.py simtasks()
    L.append(f"{m}: copied threshold, {len(T)} simulated tasks: misses mean {100 * q.mean():.1f}, by task quantiles 10/50/90/max {(100 * np.quantile(q, [.1, .5, .9, 1])).round(1)}")
    for lay, a in (("task index // n", q.reshape(15, n).mean(1)), ("task index % 15", q.reshape(n, 15).mean(0))):
        L.append(f"   tower means if {lay}: {(100 * np.sort(a)).round(1)} above 10% at {(a > .1).sum()} of 15")
    P = np.zeros((7, 100))
    for i, g in enumerate(Q.SITES):
        z = f(g)
        for j in range(100):
            w = Q.D.measured(g, Q.g44.src(g), j)[1]
            ok, s = z[f"ok{j}"].reshape(runs, -1, 12), Q.score_(z[f"p{j}"].reshape(runs, -1, 12), Q.CUT[m])
            for r in range(runs):
                l = np.sort(np.where(ok[r, :19], np.inf, s[r, :19]).min(-1))[1]
                P[i, j] += w @ Q.play(ok[r, 19:], s[r, 19:], l)[:, 0] / runs
    k = np.random.default_rng(61).integers(0, 100, (20000, 7))
    B = np.stack([P[i, k[:, i]] for i in range(7)], 1)
    B = np.c_[B[:, :5], B[:, 5:].mean(1)]
    W, six = np.load(Q.H / f"{m}.npz"), lambda v: np.array([*v[:5], (v[5] + v[6]) / 2])  # noqa: E731
    for rank, nm in ((1, "second smallest"), (0, "smallest")):
        o = []
        for g in Q.SITES:
            ok, s, c = W[f"ok_{g}"], Q.score_(W[f"p_{g}"], Q.CUT[m]), W[f"n_{g}"]
            l = np.sort(np.where(ok[:, :, :19], np.inf, s[:, :, :19]).min(-1), -1)[..., rank]
            v = Q.play(ok[:, :, 19:], s[:, :, 19:], l[..., None, None])
            w = np.arange(10)[None] < c[:, None]
            v = (v * (w / w.sum(1, keepdims=True))[:, None, :, None]).sum(2)
            o.append(v.reshape(Q.g44.draws(g), -1, 2, runs, 2).mean((0, 1, 3)))
        o = np.array(o)
        for i, a in enumerate(("first sweeps", "renewed")):
            x = six(o[:, i])
            L.append(f"   recorded order, {nm} of 19, {a}: misses {(100 * x[:, 0]).round(1)} mean {100 * x[:, 0].mean():.1f}, readings {x[:, 1].mean():.2f}")
            if rank:
                d = np.delete(x[:, 0], 3).mean()
                L.append(f"      random splits reach this six-site mean with share {(B.mean(1) >= x[:, 0].mean()).mean():.4f}; without Site 4 ({100 * d:.1f}) {(np.delete(B, 3, 1).mean(1) >= d).mean():.4f}")
(Q.H / "extra.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))

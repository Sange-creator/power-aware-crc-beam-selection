"""PROTOCOL.md. python3 g43.py net | gp | list | score"""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent; P2 = H.parent
sys.path[1:1] = [str(P2 / d) for d in ("G37", "G39")]
import g37  # noqa: E402
M, D, SITES, S = g37.M, g37.D, g37.SITES, 20
_random, _safe = M.split6, M.G.safe


def order6(g, seed, s):
    """As split6 of G13, but every test drive comes after all drives used for the local sweeps (G16 arm T)."""
    d = M.G.site(g)["d"]; z = np.random.default_rng([43, s])
    rows = [z.permutation(np.flatnonzero(d == k)) for k in range(d.max() + 1)]
    o = np.r_[z.permutation(25), np.arange(25, len(rows))]
    p = [(j, n, k) for k in o[:6] for n, j in enumerate(rows[k])]
    c = np.array([v[0] for v in sorted(p, key=lambda v: v[1])[:25]])
    te = [rows[k][:10] for k in o[25:]]
    assert min(o[25:]) > max(o[:25])
    return z.permutation(c), np.array([rows[k][0] for k in o[6:25]]), np.concatenate(te), np.concatenate([np.full(len(v), 1 / len(v) / len(te)) for v in te])


def tasks(g):
    M.split6 = order6
    return [D.measured(g, g37.src(g), s) for s in range(S)]


def loose(P, E, rank, up):
    """safe() of G12 with the third largest need of the 19 instead of the second."""
    a = M.G.A; M.G.A = .15  # ceil(.85 x 20) = 17th smallest
    try: return _safe(P, E, rank, up)
    finally: M.G.A = a


def gpjob(g):
    import g39
    R = [g39.search(64, (t,), t["V"], t["dB"] >= -1, 0., 48, 4) for t, _ in tasks(g)]
    return g, [D.stop(ok, p, json.load(open(P2 / "G39/cut64.json"))["ei"] if isinstance(json.load(open(P2 / "G39/cut64.json")), dict) else json.load(open(P2 / "G39/cut64.json")), 4) for ok, p in R]


def listjob(a):
    mode, k, g, h, s = a
    M.G.split = order6 if mode == "order" else _random
    M.G.safe = loose if mode == "loose" else _safe
    return M.G.job((g, g37.src(g) if g in M.DEV else M.DEV, 1301, s, [h], 25))[0]


def main(what):
    t0 = time.time()
    if what == "net":
        sys.path[1:1] = [str(P2 / "G36")]
        import g36
        N, pack, _ = g36.world(64); rule = g36.rule(64); o = {}
        z = np.load(P2 / "G37/trace_net4_sim.npz")
        for g in SITES:
            r = np.zeros((3, S, 3))
            for s, (t, w) in enumerate(tasks(g)):
                for i, m in enumerate(N):
                    ok, p = g37.lazy(g36, m, *pack(t), 4, rule, .05, -np.inf)
                    r[i, s] = [(v * w).sum() for v in D.stop(ok, p, .05, 4)]
            o[g] = r; print(g, r.mean((0, 1)).round(3), round(time.time() - t0), "s", flush=True)
        np.savez(H / "net.npz", **o)
    if what == "gp":
        with ProcessPoolExecutor(3) as ex: R = dict(ex.map(gpjob, SITES))
        np.savez(H / "gp.npz", **{g: np.array([[(v * w).sum() for v in o] for o, (_, w) in zip(R[g], tasks(g))]) for g in SITES})
    if what == "list":
        T = {"new": json.load(open(P2 / "G37/tuned.json")), "old": {k: v["kernel"] for k, v in json.load(open(P2 / "G13/tuned.json")).items()}}
        J = [(m, k, g, s) for m in ("order", "strict", "loose") for k in T for g in SITES for s in range(S if m == "order" else 100)]
        with ProcessPoolExecutor(4) as ex:
            R = list(ex.map(listjob, [(m, k, g, T[k][g if g in M.DEV else "final 6"], s) for m, k, g, s in J], chunksize=20))
        o = {}
        for (m, k, g, s), r in zip(J, R): o.setdefault(f"{m}_{k}_{g}", []).append(r)
        np.savez(H / "list.npz", **{k: np.array(v) for k, v in o.items()})
        L = np.load(P2 / "G37/list.npz")
        assert all(np.allclose(o[f"strict_{k}_{g}"], L[f"{k}_{g}"]) for k in T for g in SITES), "strict arm must equal G37"
        print("strict arm equals G37")
    if what == "score":
        L = ["MEASURED, exploratory, six used sites A B E F H C. PROTOCOL.md"]
        six = lambda f: np.array([*(f(g) for g in SITES[:5]), (f("C1") + f("C2")) / 2])  # noqa: E731
        n, e, l = (np.load(H / f"{k}.npz") for k in ("net", "gp", "list"))
        L.append("1. DRIVE ORDER, 25 + 19, misses % | readings | rounds")
        Q = {"network, 4 per round": six(lambda g: n[g].mean((0, 1))), "GP-EI, 4 per round": six(lambda g: e[g].mean(0))} | {f"list, {k} settings": six(lambda g: np.r_[l[f"order_{k}_{g}"].mean(0), 1]) for k in ("new", "old")}
        for k, v in Q.items(): L.append(f"  {k:22s} {(100 * v[:, 0]).round(1)} kept at {(v[:, 0] <= .12).sum()} of 6 | {v[:, 1].round(1)} mean {v[:, 1].mean():.2f} | {v[:, 2].mean():.2f}")
        L.append("  network by training run, misses: " + "; ".join(str((100 * six(lambda g: n[g][i].mean(0)[0])).round(1)) for i in range(3)))
        T = np.load(P2 / "G37/table.npz"); net = T["net4"].mean(1)[:, 0]
        L.append(f"2. SAME MISS RATE, random splits. Network misses {(100 * net[:, 0]).round(1)} readings {net[:, 1].round(1)} mean {net[:, 1].mean():.2f}")
        for k in ("new", "old"):
            a, b = (six(lambda g: l[f"{m}_{k}_{g}"].mean(0)) for m in ("strict", "loose"))
            q = np.clip((net[:, 0] - a[:, 0]) / (b[:, 0] - a[:, 0]), 0, 1); x = a + q[:, None] * (b - a)
            sv = 1 - net[:, 1].mean() / x[:, 1].mean()
            ix = np.random.default_rng(0).integers(0, 6, (4000, 6)); ci = np.percentile(1 - net[ix, 1].mean(1) / x[ix, 1].mean(1), [2.5, 97.5])
            L.append(f"  list, {k}: strict {a[:, 1].mean():.2f} ({100 * a[:, 0].mean():.1f}%), loose {b[:, 1].mean():.2f} ({100 * b[:, 0].mean():.1f}%), mixed {x[:, 1].round(1)} mean {x[:, 1].mean():.2f} ({100 * x[:, 0].mean():.1f}%); saving {100 * sv:.0f}% {(100 * ci).round(0)}; fewer at {(net[:, 1] < x[:, 1]).sum()} of 6; break-even round cost {(x[:, 1].mean() - net[:, 1].mean()) / (net[:, 2].mean() - 1):.1f} readings")
        (H / "summary.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
    print(what, round(time.time() - t0), "s", file=sys.stderr)


if __name__ == "__main__": main(sys.argv[1])

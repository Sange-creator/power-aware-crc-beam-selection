"""PROTOCOL.md. python3 g38.py play64 <variant> | play256 <variant> | score64 | score256"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import variants as V

H, P2 = V.H, V.P2
CUTS = (0, .02, .05, .1, .2, .4)
SITES = ("A", "B", "E", "F", "H", "C1", "C2")
runs = lambda K, v: [k for k in range(3) if v == "full" or (V.CK / v / (f"g33_{k}.pt" if K == 64 else f"{v}_{k}.pt")).exists()]  # noqa: E731


def play64(v):
    sys.path[1:1] = [str(P2 / "G37"), str(P2 / "G36")]
    import g36
    import g37
    _, pack, _ = g36.world(64)
    rule, N = g36.rule(64), [V.load(64, v, k) for k in runs(64, v)]
    one = lambda r: tuple(np.stack(x) for x in zip(*r))  # noqa: E731
    put = lambda x, R: np.savez(H / f"trace_64_{v}_{x}.npz", **{f"ok{j}": r[0] for j, r in enumerate(R)}, **{f"p{j}": np.float32(r[1]) for j, r in enumerate(R)})  # noqa: E731
    put("sim", [one([[u[0] for u in g36.search(m, *pack(t), 4, 48, rule)] for m in N]) for t in g37.sim()])
    z = np.load(H / f"trace_64_{v}_sim.npz")
    lam = [g37.simlam(z, r, .05, 4) for r in range(len(N))]
    for g in SITES:
        put(g, [one([g37.lazy(g36, m, *pack(t), 4, rule, .05, lam[r]) for r, m in enumerate(N)]) for t in g37.real(g)])


def score64():
    sys.path[1:1] = [str(P2 / "G37")]
    import g37
    six = lambda x: np.concatenate([x[:5], x[5:].mean(0, keepdims=True)])  # noqa: E731
    W = {g: [g37.D.measured(g, g37.src(g), j)[1] for j in range(100)] for g in SITES}
    L, X, S = ["MEASURED, exploratory. 64 beams, 4 per round, joint picks, 25 + 19 local sweeps, 100 splits, sites A B E F H C"], {}, {}
    for v in ("full", *V.OF[64]):
        f = lambda x: np.load(P2 / f"G37/trace_net4_{x}.npz" if v == "full" else H / f"trace_64_{v}_{x}.npz")  # noqa: E731
        z = f("sim")
        n = len(z["ok0"])
        lam = [g37.simlam(z, r, .05, 4) for r in range(n)]
        S[v] = np.array([[np.mean([g37.D.stop(z[f"ok{i}"][r], z[f"p{i}"][r], c, 4)[1].mean() for i in range(len(z.files) // 2)]) for c in CUTS] for r in range(n)])
        R = np.zeros((7, n, 100, 2, 3))
        for i, g in enumerate(SITES):
            z = f(g)
            for j, w in enumerate(W[g]):
                for r in range(n):
                    o = g37.stop3(z[f"ok{j}"][r], z[f"p{j}"][r], .05, 4, lam[r])
                    R[i, r, j] = [[(a * w).sum() for a in o[q]] for q in (0, 2)]
        X[v] = six(R).mean(2)  # site, run, local/copied, miss/readings/rounds
        m = X[v][:, :, 0]
        L.append(f"{v:8s} readings {m[..., 1].mean():.2f} runs {m[..., 1].mean(0).round(2)} rounds {m[..., 2].mean():.2f} | sites {m[..., 1].mean(1).round(1)} misses % {(100 * m[..., 0].mean(1)).round(1)} | copied threshold, worst site by run % {(100 * X[v][:, :, 1, 0].max(0)).round(1)}"
                 f" | SIMULATED towers {S[v][:, 2].mean():.2f} runs {S[v][:, 2].round(2)}, best cut {S[v].mean(0).min():.2f}")
    ix = np.random.default_rng(0).integers(0, 6, (4000, 6))
    a = X["full"][:, :, 0, 1]
    for v in V.OF[64]:
        b = X[v][:, :, 0, 1]
        d, ci = b.mean() / a.mean() - 1, np.percentile(b.mean(1)[ix].mean(1) / a.mean(1)[ix].mean(1) - 1, [2.5, 97.5])
        L.append(f"{v} against full: {d:+.1%} {ci.round(3)} readings, more at {(b.mean(1) > a.mean(1)).sum()} of 6 sites; every run worse {b.mean(0).min() > a.mean(0).max()}, every run better {b.mean(0).max() < a.mean(0).min()}; simulated {S[v][:, 2].mean() / S['full'][:, 2].mean() - 1:+.1%}")
    np.savez(H / "table64.npz", **X)
    (H / "summary64.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def play256(v):
    sys.path[1:1] = [str(P2 / "G36")]
    import g36
    _, pack, g30 = g36.world(256)
    h, t0 = g36.rule(256), time.time()
    for k in runs(256, v):
        m = V.load(256, v, k)
        for s in (.5, 1.):
            for ci in range(5):
                for tw in range(3):
                    x = g30.inputs(ci, tw, s)
                    r = [g36.search(m, *pack(x[0], *[a[j:j + 4] for a in x[1:]], s), 4, 72, h) for j in (0, 4)]
                    ok, p = [np.concatenate(a) for a in zip(*r)]
                    np.savez(H / f"trace_256_{v}_{k}_{ci}_{tw}_{s}.npz", ok=ok, p=p)
            print(v, k, s, round(time.time() - t0), "s", flush=True)


def tower(a):
    """../G35/g35.py tower(), development cities, for the networks in M: M x cut x (readings, misses, fallback)"""
    M, x, s = a
    b = 4
    sys.path[1:1] = [str(P2 / d) for d in ("STRESS_G30", "G30", "G28", "G29", "G31")]
    import data
    import stress as st
    y = np.load(P2 / f"G28/matched/{st.CITIES[x[0]]}_{x[1]}_0.5.npz")
    db, pk = y["db"], data.load(st.CITIES[x[0]], x[1], "gps3")["pk"][y["q"]].astype(float)
    Z = [np.load(P2 / f"G36/trace_dev_v3_{k}_{x[0]}_{x[1]}_{s}.npz" if v == "full" else H / f"trace_256_{v}_{k}_{x[0]}_{x[1]}_{s}.npz") for v, k in M]
    Z = [(z["ok"], z["p"]) for z in Z]
    o, g = np.zeros((len(M), len(CUTS), 3)), np.random.default_rng([61, *x])
    for j in range(8):
        D = db[j].astype(float)
        n = len(D)
        g1 = np.random.default_rng([62, *x, j])
        e = st.terminal(D, pk[j], s, g1)
        c1 = st.K + st.T1[0] * st.T1[1]
        F0, F1 = st.g29.shortlist(D, s, st.D_ERR / 2, st.D_ERR / 2, g1)[:2]
        P = [g.permutation(n) for _ in range(st.R)]
        for q, (ok, p) in enumerate(Z):
            ok, p = ok[j], np.clip(p[j].astype(float), 1e-6, 1 - 1e-6)
            T = ok.shape[1]
            for c, cut in enumerate(CUTS):
                sc = np.log(p / (1 - p)) - cut * b * np.arange(1, T + 1)
                C, low = np.where(ok, np.inf, sc).min(1), np.minimum.accumulate(sc, 1)
                for i in P:
                    ca, te = i[:19], i[19:]
                    for al, w in ((0, st.D_ERR / .05), (1, 1 - st.D_ERR / .05)):
                        E = e[ca].sum()
                        if E > al:
                            r, f, k = F1[te].astype(float), F0[te], np.zeros(len(te), int)
                        else:
                            hit = low[te] < np.sort(C[ca][~e[ca]])[al - E]
                            k = np.where(hit.any(1), hit.argmax(1) + 1, 0)
                            r = np.where(k > 0, k * b, c1 + T * b)
                            f = np.where(k > 0, ~ok[te, np.maximum(k, 1) - 1], e[te])
                        o[q, c] += w / st.R / 8 * np.array([r.mean(), f.mean(), (k == 0).mean()])
    return o


def score256():
    M = [(v, k) for v in ("full", *V.OF[256]) for k in runs(256, v) if v == "full" or (H / f"trace_256_{v}_{k}_4_2_1.0.npz").exists()]
    L, g, out = ["SIMULATED development cities, 256 beams, 4 per round, joint picks, calibrated fallback. Means of five cities, cut 0.1"], np.random.default_rng(0), {}
    J = [(M, (c, t), s) for s in (1., .5) for c in range(5) for t in range(3)]
    with ProcessPoolExecutor(3) as ex:
        R = np.stack(list(ex.map(tower, J))).reshape(2, 5, 3, len(M), len(CUTS), 3)
    for i, s in enumerate((1., .5)):
        A = R[i]
        out[str(s)] = A
        m, F = A.mean((0, 1)), [q for q, x in enumerate(M) if x[0] == "full"]
        L.append(f"\nnoise {s} dB{'   <- main' if s == 1 else ''}")
        for q, (v, k) in enumerate(M):
            L.append(f"{v} {k}: {m[q, 3, 0]:5.1f} ({m[q, 3, 1]:.3f}) fallback {m[q, 3, 2]:.3f}, worst tower {A[:, :, q, 3, 1].max():.3f}, by city {A[:, :, q, 3, 0].mean(1).round(1)}; best cut {CUTS[m[q, :, 0].argmin()]}: {m[q, :, 0].min():.1f}")
        a = A[:, :, F, 3, 0].mean(2)
        for v in V.OF[256]:
            Q = [q for q, x in enumerate(M) if x[0] == v]
            if not Q:
                continue
            b, B = A[:, :, Q, 3, 0].mean(2), []
            for _ in range(4000):
                y = g.integers(0, 5, 5)[:, None], g.integers(0, 3, (5, 3))
                B.append(b[y].mean() / a[y].mean() - 1)
            L.append(f"   {v} ({len(Q)} run{'s' * (len(Q) > 1)}) against full: {b.mean() / a.mean() - 1:+.1%} [{np.quantile(B, .025):.1%}, {np.quantile(B, .975):.1%}], more in {(b.mean(1) > a.mean(1)).sum()} of 5 cities; every run worse {m[Q, 3, 0].min() > m[F, 3, 0].max()}, every run better {m[Q, 3, 0].max() < m[F, 3, 0].min()}; best cuts {m[Q][:, :, 0].min(1).mean() / m[F][:, :, 0].min(1).mean() - 1:+.1%}")
    np.savez(H / "table256.npz", M=[f"{v}_{k}" for v, k in M], **out)
    (H / "summary256.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    t0, w = time.time(), sys.argv[1]
    globals()[w](*sys.argv[2:])
    print(w, round(time.time() - t0), "s", file=sys.stderr)

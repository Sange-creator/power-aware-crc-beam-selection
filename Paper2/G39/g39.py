"""PROTOCOL.md. python3 g39.py tune <64|256> <shard> <seconds> | trees <64|256> | sim | real | dev | nepal | score64 | score dev | score nepal"""
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import ei

H, P2 = ei.H, ei.P2
sys.path[1:1] = [str(P2 / "G35")]
import fit  # noqa: E402

CUTS = (0, .02, .05, .1, .2, .4)
SET = ((0., 1), (.5, 1), (1., 1), (.5, 4), (1., 4))
SITES = ("A", "B", "E", "F", "H", "C1", "C2")
I = dict(dev=[np.arange(3 * i, 3 * i + 3) for i in range(5)], nepal=[np.arange(9), np.arange(9, 12), np.arange(12, 15), np.arange(15, 18)])
_C = {}


def cached(k, f):
    if k not in _C:
        _C[k] = f()
    return _C[k]


rows = lambda K, s: sorted((json.loads(x) for q in H.glob(f"tune{K}_[{s}].jsonl") for x in open(q)), key=lambda r: r["score"])  # noqa: E731


def tune(K, k, sec):
    """As ../G35/fit.py, same towers and objective."""
    K, k = int(K), int(k)
    S, n = fit.world(K)[1](), 0
    g, t0 = np.random.default_rng([39, K, k]), time.time()
    with open(H / f"tune{K}_{k}.jsonl", "a") as f:
        while time.time() - t0 < float(sec):
            h = dict(ei.G0) if n == 0 and k == 0 else ei.draw(g)
            if k > 2:
                h = {a: v * float(np.exp(g.normal(0, .3))) if a != "lo" else v for a, v in rows(K, "0-2" if k < 6 else "0-5")[n % 4]["setting"].items()}
            n += 1
            o = [ei.gp(h, Z, ep, V, good, s, 32 if K == 64 else 48, extra=x)[0] for Z, ep, x, V, good, s in S]
            v = [np.where(a.any(1), a.argmax(1) + 1, 40).mean() if K == 64 else 1 - a[:, 7:].mean() for a in o]
            f.write(json.dumps(dict(score=float(np.mean(v)), setting=h)) + "\n")
            f.flush()
    # the setting of GP-UCB with its own rule, for comparison
    if k == 0:
        import pub
        h = pickle.load(open(P2 / f"G35/gp{K}.pkl", "rb"))[0]
        o = [pub.gp(h, Z, ep, V, good, s, 32 if K == 64 else 48, extra=x)[0] for Z, ep, x, V, good, s in S]
        print("GP-UCB score", np.mean([np.where(a.any(1), a.argmax(1) + 1, 40).mean() if K == 64 else 1 - a[:, 7:].mean() for a in o]).round(4))
    print(K, k, n, "draws", rows(K, "0-9")[0])


def trees(K):
    from sklearn.ensemble import HistGradientBoostingClassifier as HG
    K, t0 = int(K), time.time()
    h, X, Y, T, g = rows(K, "0-9")[0]["setting"], [], [], 48 if K == 64 else 72, np.random.default_rng(1)
    for Z, ep, x, V, good, s in fit.world(K)[2]():
        ok, F = ei.gp(h, Z, ep, V, good, s, T, extra=x)
        j = np.unique(np.r_[np.arange(10), g.integers(0, T, 14)])
        X.append(F[:, j].reshape(-1, F.shape[2])), Y.append(~ok[:, j].ravel())
    X, Y = np.concatenate(X), np.concatenate(Y)
    m = HG(max_iter=400, learning_rate=.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.).fit(X, Y)
    pickle.dump((h, m), open(H / f"ei{K}.pkl", "wb"))
    print(K, len(X), "states, misses", Y.mean().round(3), "log loss", -np.log(np.where(Y, *m.predict_proba(X).T[::-1])).mean().round(3), round(time.time() - t0), "s", h)


def search(K, args, V, good, s, T, b):
    prior, (h, m) = cached(K, lambda: (fit.world(K)[0], pickle.load(open(H / f"ei{K}.pkl", "rb"))))
    Z, ep, x = prior(*args)
    ok, F = ei.gp(h, Z, ep, V, good, s, T, b, x)
    return ok, m.predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(ok.shape).astype(np.float32)


def job(a):
    kind, x, s, b = a
    if kind in ("sim", "real"):
        sys.path[1:1] = [str(P2 / "G37")]
        import g37
        R = [search(64, (t,), t["V"], t["dB"] >= -1, 0., 48, b) for t in (g37.sim() if kind == "sim" else g37.real(x))]
        name = f"ei{b}_{x}"
    else:
        sys.path[1:1] = [str(P2 / d) for d in ("G30", "G28", "G29", "G31")]
        if kind == "dev":
            import run as g30
            t, cx, q, db, V = g30.inputs(*x, s)
        else:
            import test as g31
            t, cx, q, db, V = g31.inputs(x, s)
        R = [search(256, (t, cx[j], q[j]), V[j], db[j] >= -1, s, 72, b) for j in range(8)]
        name = f"{kind}_{tag(x)}_{s}_{b}"
    np.savez(H / f"trace_{name}.npz", **{f"ok{j}": r[0] for j, r in enumerate(R)}, **{f"p{j}": r[1] for j, r in enumerate(R)})


tag = lambda x: "_".join(map(str, x)) if isinstance(x, tuple) else str(x)  # noqa: E731
places = lambda kind: [(c, t) for c in range(5) for t in range(3)] if kind == "dev" else list(range(18))  # noqa: E731


def play(J):
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(job, J))


def tower(a):
    """../G35/g35.py tower() for GP-UCB, GP-EI and the three networks: method x cut x (readings, misses, fallback)"""
    kind, x, s, b = a
    sys.path[1:1] = [str(P2 / d) for d in ("STRESS_G30", "G30", "G28", "G29", "G31")]
    import data
    import stress as st
    u, e_ = np.load(P2 / f"G35/trace_{kind}_{tag(x)}_{s}_{b}.npz"), np.load(H / f"trace_{kind}_{tag(x)}_{s}_{b}.npz")
    S = [[(u[f"gp_ok{j}"], u[f"gp_p{j}"]) for j in range(8)], [(e_[f"ok{j}"], e_[f"p{j}"]) for j in range(8)]]
    if kind == "dev":
        y = np.load(P2 / f"G28/matched/{st.CITIES[x[0]]}_{x[1]}_0.5.npz")
        db, pk, key = y["db"], data.load(st.CITIES[x[0]], x[1], "gps3")["pk"][y["q"]].astype(float), x
        f = [P2 / (f"G36/trace_dev_v3_{k}_{tag(x)}_{s}.npz" if b == 4 else f"G30/trace_v3_{k}_{tag(x)}_{s}_{b}.npz") for k in range(3)]
    else:
        import test as g31
        t, _, q, db, _ = g31.inputs(x, 0.)
        pk, key = t["pk"][q].astype(float), (x, 0)
        f = [P2 / f"G31/trace_v3_{k}_{x}_{s}_{b}_25.npz" for k in range(3)]
    for z in map(np.load, f):
        ok, p = z["ok"], z["p"]
        S.append([(ok[j], p[j]) for j in range(8)])
    o, g = np.zeros((5, len(CUTS), 3)), np.random.default_rng([61, *key])
    for j in range(8):
        D = db[j].astype(float)
        n = len(D)
        g1 = np.random.default_rng([62, *key, j])
        e = st.terminal(D, pk[j], s, g1) if s else np.zeros(n, bool)
        c1 = st.K + st.T1[0] * st.T1[1] if s else st.K
        F0, F1 = st.g29.shortlist(D, s, st.D_ERR / 2, st.D_ERR / 2, g1)[:2] if s else (np.zeros(n, bool), np.full(n, st.K))
        P = [g.permutation(n) for _ in range(st.R)]
        for q in range(5):
            ok, p = S[q][j]
            p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
            T = ok.shape[1]
            for c, cut in enumerate(CUTS):
                sc = np.log(p / (1 - p)) - cut * b * np.arange(1, T + 1)
                C, low = np.where(ok, np.inf, sc).min(1), np.minimum.accumulate(sc, 1)
                for i in P:
                    ca, te = i[:19], i[19:]
                    for al, w in ((0, st.D_ERR / .05), (1, 1 - st.D_ERR / .05)) if s else ((1, 1.),):
                        E = e[ca].sum()
                        if E > al:
                            r, f_, k = F1[te].astype(float), F0[te], np.zeros(len(te), int)
                        else:
                            hit = low[te] < np.sort(C[ca][~e[ca]])[al - E]
                            k = np.where(hit.any(1), hit.argmax(1) + 1, 0)
                            r = np.where(k > 0, k * b, c1 + (T * b if s else 0))
                            f_ = np.where(k > 0, ~ok[te, np.maximum(k, 1) - 1], e[te])
                        o[q, c] += w / st.R / 8 * np.array([r.mean(), f_.mean(), (k == 0).mean()])
    return o


def score(kind):
    X, J = places(kind), I[kind]
    cm = lambda x: np.mean([x[i].mean(0) for i in J], 0)  # noqa: E731
    L, out, g = [f"SIMULATED {kind}, 256 beams, calibrated fallback, readings (misses), means of cities. Rivals with their best cut on these cities, network cut 0.1"], {}, np.random.default_rng(0)
    with ProcessPoolExecutor(4) as ex:
        for s, b in SET:
            A = out[f"{s}_{b}"] = np.stack(list(ex.map(tower, [(kind, x, s, b) for x in X])))
            m = cm(A)
            c = [int(m[q, :, 0].argmin()) for q in (0, 1)] + [3] * 3
            Y = [A[:, 0, c[0]], A[:, 1, c[1]], A[:, 2:, 3].mean(1)]
            L.append(f"\nnoise {s} dB, {b} per round{', network with joint picks' if kind == 'dev' and b == 4 else ''}")
            for nm, y, k in zip(("GP-UCB", "GP-EI", "network"), Y, (CUTS[c[0]], CUTS[c[1]], .1)):
                L.append(f"{nm:8s} {cm(y)[0]:5.1f} ({cm(y)[1]:.3f}) fallback {cm(y)[2]:.3f} cut {k}, worst tower {y[:, 1].max():.3f}, by city " + " ".join(f"{y[i, 0].mean():.1f}" for i in J))
            for a, d in ((1, 0), (2, 1), (2, 0)):
                v = []
                for _ in range(4000):
                    w = [g.choice(J[u], len(J[u])) for u in g.integers(0, len(J), len(J))]
                    v.append(1 - sum(Y[a][i, 0].mean() for i in w) / sum(Y[d][i, 0].mean() for i in w))
                n = ("GP-UCB", "GP-EI", "network")
                L.append(f"   {n[a]} against {n[d]}: {1 - cm(Y[a])[0] / cm(Y[d])[0]:+.1%} [{np.quantile(v, .025):.1%}, {np.quantile(v, .975):.1%}]")
    np.savez(H / f"table_{kind}.npz", **out)
    (H / f"summary_{kind}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def simcut():
    """Cut on the SIMULATED development towers, 1 per round, as G35."""
    sys.path[1:1] = [str(P2 / "G37")]
    import g37
    z = np.load(H / "trace_ei1_sim.npz")
    n = len(z.files) // 2
    o = [np.mean([[v.mean() for v in g37.D.stop(z[f"ok{i}"], z[f"p{i}"], c)[:2]] for i in range(n)], 0) for c in CUTS]
    c = CUTS[int(np.argmin([x[1] for x in o]))]
    (H / "cut64.json").write_text(json.dumps(c) + "\n")
    print("SIMULATED development, 64 beams, readings (misses) by cut", [f"{x[1]:.2f} ({x[0]:.3f})" for x in o], "->", c)


def score64():
    sys.path[1:1] = [str(P2 / "G37")]
    import g37
    six = lambda v: np.concatenate([v[:5], v[5:].mean(0, keepdims=True)])  # noqa: E731
    W = {g: [g37.D.measured(g, g37.src(g), j)[1] for j in range(100)] for g in SITES}
    L, X = ["MEASURED, exploratory, scenario 3 repaired. Sites A B E F H C, 25 + 19 local sweeps, 100 splits"], {}
    for nm, d, cut in (("gp", P2 / "G37", json.load(open(P2 / "G35/cut64.json"))["gp"]), ("ei", H, json.load(open(H / "cut64.json")))):
        for b in (1, 4):
            z = np.load(d / f"trace_{nm}{b}_sim.npz")
            f = []  # threshold with 10% misses on the simulated development towers, as g37.simlam()
            for i in range(len(z.files) // 2):
                ok, p = z[f"ok{i}"].reshape(-1, 48 // b), z[f"p{i}"].reshape(-1, 48 // b)
                f.append(np.where(ok, np.inf, g37.logodds(p) - cut * b * np.arange(1, 48 // b + 1)).min(1))
            f = np.sort(np.concatenate(f))
            lam = f[int(.1 * (len(f) + 1)) - 1]
            R = np.zeros((7, 3, 100, 3))
            for i, g in enumerate(SITES):
                z = np.load(d / f"trace_{nm}{b}_{g}.npz")
                for j, w in enumerate(W[g]):
                    ok, p = z[f"ok{j}"].reshape(-1, 48 // b), z[f"p{j}"].reshape(-1, 48 // b)
                    R[i, :, j] = [[(v * w).sum() for v in o] for o in g37.stop3(ok, p, cut, b, lam)]
            X[f"{nm}{b}"] = m = six(R)
            q = m.mean(2)
            L.append(f"{dict(gp='GP-UCB', ei='GP-EI')[nm]}, {b} per round, cut {cut}: readings {q[:, 0, 1].round(1)} mean {q[:, 0, 1].mean():.2f}, rounds {q[:, 0, 2].mean():.2f}, misses % {(100 * q[:, 0, 0]).round(1)}, kept at {(q[:, 0, 0] <= .1 + 2 * m[:, 0, :, 0].std(1) / 10).sum()} of 6 | copied threshold misses % {(100 * q[:, 2, 0]).round(1)} | one common length {q[:, 1, 1].mean():.2f}")
    T = np.load(P2 / "G37/table.npz")
    f = {k: X[k][:, 0, :, 1].mean(1) for k in X} | {k: T[k][:, :, 0, 1].mean(1) for k in ("net1", "net4", "count1", "gp1", "gp4") if k not in X} | {"list": T["old"][..., 1].mean(1)}
    ix = np.random.default_rng(0).integers(0, 6, (4000, 6))
    for a, c in (("net4", "ei4"), ("net1", "ei1"), ("count1", "ei1"), ("ei4", "gp4"), ("ei1", "gp1"), ("ei4", "list"), ("net4", "gp4")):
        L.append(f"{a} against {c}: {1 - f[a].mean() / f[c].mean():+.1%} {np.percentile(1 - f[a][ix].mean(1) / f[c][ix].mean(1), [2.5, 97.5]).round(3)} fewer at {(f[a] < f[c]).sum()} of 6")
    L.append(f"check: GP-UCB in the table of G37 {T['gp1'][:, 0, 0, 1].mean():.3f} {T['gp4'][:, 0, 0, 1].mean():.3f}, here {f['gp1'].mean():.3f} {f['gp4'].mean():.3f}")
    np.savez(H / "table64.npz", **X)
    (H / "summary64.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    t0, w = time.time(), sys.argv[1]
    if w == "sim":
        play([("sim", "sim", 0., b) for b in (4, 1)])
        simcut()
    elif w == "real":
        play([("real", g, 0., b) for b in (4, 1) for g in SITES])
    elif w in ("dev", "nepal"):
        play([(w, x, s, b) for s, b in SET[::-1] for x in places(w)])
    else:
        globals()[w](*sys.argv[2:])
    print(w, round(time.time() - t0), "s", file=sys.stderr)

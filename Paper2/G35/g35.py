"""PROTOCOL.md. python3 g35.py real | dev | nepal : traces of both rivals. python3 g35.py score real | dev | nepal"""
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
CUTS = (0, .02, .05, .1, .2, .4)
SET = ((0., 1), (.5, 1), (1., 1), (.5, 4), (1., 4))
SITES = ("A", "B", "E", "F", "H", "C1", "C2")
_C = {}


def cached(k, f):
    if k not in _C:
        _C[k] = f()
    return _C[k]


def tools(K):
    import fit
    import pub
    prior = fit.world(K)[0]
    h, m = pickle.load(open(H / f"gp{K}.pkl", "rb"))
    return pub, prior, h, m


def searches(K, args, V, D, pk, good, s, T, b, seed):
    """GP and 2PHT&S for one split: success and miss chance."""
    pub, prior, h, m = cached(K, lambda: tools(K))
    Z, ep, x = prior(*args)
    ok, F = pub.gp(h, Z, ep, V, good, s, T, b, x)
    p = m.predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(ok.shape)
    o2, p2, d2 = pub.phases(V, D, pk, good, s, 64 if K == 64 else 144, b, seed=seed)
    return dict(gp_ok=ok, gp_p=p, pht_ok=o2, pht_p=p2, pht_done=d2)


def job(a):
    kind, x, s, b = a
    R = []
    if kind == "real":
        sys.path[1:1] = [str(P2 / "G33")]
        import data64 as D
        for j in range(100):
            t, _ = D.measured(x, tuple(y for y in "ABE" if y != x), j)
            R.append(searches(64, (t,), t["V"], t["V"].astype(float), np.zeros(len(t["V"])), t["dB"] >= -1, 0., 48, b, j))
        name = f"real_{x}_{b}"
    else:
        sys.path[1:1] = [str(P2 / d) for d in ("G30", "G28", "G29", "G31")]
        if kind == "dev":
            import run as g30
            t, cx, q, db, V = g30.inputs(*x, s)
            name = f"dev_{x[0]}_{x[1]}_{s}_{b}"
        else:
            import test as g31
            t, cx, q, db, V = g31.inputs(x, s)
            name = f"nepal_{x}_{s}_{b}"
        for j in range(8):
            R.append(searches(256, (t, cx[j], q[j]), V[j], db[j].astype(float), t["pk"][q[j]].astype(float), db[j] >= -1, s, 72, b, j))
    np.savez(H / f"trace_{name}.npz", **{f"{k}{j}": v.astype(np.float32) if v.dtype != bool else v for j, r in enumerate(R) for k, v in r.items()})
    return name


def jobs(kind):
    if kind == "real":
        return [("real", g, 0., b) for b in (1, 4) for g in SITES]
    X = [(c, t) for c in range(5) for t in range(3)] if kind == "dev" else range(18)
    return [(kind, x, s, b) for s, b in SET[::-1] for x in X]


# ---------------------------------------------------------------- scoring, 256 beams, as STRESS_G30/stress.py table()
def tower(a):
    kind, x, s, b = a
    sys.path[1:1] = [str(P2 / d) for d in ("STRESS_G30", "G30", "G28", "G29", "G31")]
    import data
    import stress as st
    M = ["BeamCount", "rival", *st.NET, "gp", "pht"]
    z = np.load(H / f"trace_{kind}_{'_'.join(map(str, x)) if kind == 'dev' else x}_{s}_{b}.npz")
    if kind == "dev":
        y = np.load(P2 / f"G28/matched/{st.CITIES[x[0]]}_{x[1]}_0.5.npz")
        db, pk_all, key = y["db"], data.load(st.CITIES[x[0]], x[1], "gps3")["pk"][y["q"]].astype(float), x
        old = {m: st.g30.load(m, *x, s, b) for m in M[:5]}
    else:
        import test as g31
        t, _, q, db, _ = g31.inputs(x, 0.)
        pk_all, key = t["pk"][q].astype(float), (x, 0)
        old = {}
        for m in M[:5]:
            y = np.load(P2 / f"G31/trace_{dict(BeamCount='old').get(m, m)}_{x}_{s}_{b}_25.npz")
            old[m] = y["ok"], y["p"]
    o, g, fix = np.zeros((len(M), len(CUTS), 3)), np.random.default_rng([61, *key]), np.zeros(2)
    for j in range(8):
        D = db[j].astype(float)
        n = len(D)
        g1 = np.random.default_rng([62, *key, j])
        e = st.terminal(D, pk_all[j], s, g1) if s else np.zeros(n, bool)
        c1 = st.K + st.T1[0] * st.T1[1] if s else st.K
        F0, F1 = st.g29.shortlist(D, s, st.D_ERR / 2, st.D_ERR / 2, g1)[:2] if s else (np.zeros(n, bool), np.full(n, st.K))
        P = [g.permutation(n) for _ in range(st.R)]
        d = z[f"pht_done{j}"]
        k = np.where(d.any(1), d.argmax(1), -1)  # as published, common fallback if it has not stopped
        fix += np.array([np.where(k < 0, d.shape[1] * b + c1, (k + 1) * b).mean(), np.where(k < 0, e, ~z[f"pht_ok{j}"][np.arange(n), k]).mean()]) / 8
        for q, m in enumerate(M):
            ok, p = (old[m][0][j], old[m][1][j]) if m in old else (z[f"{m}_ok{j}"], z[f"{m}_p{j}"])
            p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
            T = ok.shape[1]
            for c, cut in enumerate(CUTS):
                sc = np.log(p / (1 - p)) - cut * b * np.arange(1, T + 1)
                C = np.where(ok, np.inf, sc).min(1)
                low = np.minimum.accumulate(sc, 1)
                for i in P:
                    ca, te = i[:19], i[19:]
                    for al, w in ((0, st.D_ERR / .05), (1, 1 - st.D_ERR / .05)) if s else ((1, 1.),):
                        E = e[ca].sum()
                        if E > al:
                            r, f, k = F1[te].astype(float), F0[te], np.zeros(len(te), int)
                        else:
                            hit = low[te] < np.sort(C[ca][~e[ca]])[al - E]
                            k = np.where(hit.any(1), hit.argmax(1) + 1, 0)
                            r = np.where(k > 0, k * b, c1 + (T * b if s else 0))
                            f = np.where(k > 0, ~ok[te, np.maximum(k, 1) - 1], e[te])
                        o[q, c] += w / st.R / 8 * np.array([r.mean(), f.mean(), (k == 0).mean()])
    return o, fix


def score256(kind):
    M = ["BeamCount", "BeamCount with noise", "net 0", "net 1", "net 2", "GP-UCB", "2PHT&S calibrated"]
    I = [np.arange(3 * i, 3 * i + 3) for i in range(5)] if kind == "dev" else [np.arange(9), np.arange(9, 12), np.arange(12, 15), np.arange(15, 18)]
    cm = lambda x: np.mean([x[i].mean(0) for i in I], 0)  # noqa: E731
    g, L = np.random.default_rng(0), [f"SIMULATED {'development cities' if kind == 'dev' else 'Nepal cities (used before)'}, 256 beams, calibrated fallback. Readings (misses) fallback share; means of cities"]
    X = [x for x in jobs(kind)]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(tower, X))
    for s, b in SET:
        k = [i for i, x in enumerate(X) if x[2:] == (s, b)]
        A, fx = np.stack([R[i][0] for i in k]), np.stack([R[i][1] for i in k])
        m = cm(A)
        L.append(f"\nnoise {s} dB, {b} per round{'   <- main' if (s, b) == (1., 4) else ''}")
        c = [int(m[q, :, 0].argmin()) if q not in (2, 3, 4) else CUTS.index(.1) for q in range(len(M))]
        for q, nm in enumerate(M):
            L.append(f"{nm:22s} {m[q, c[q], 0]:6.1f} ({m[q, c[q], 1]:.3f}) {m[q, c[q], 2]:.3f} cut {CUTS[c[q]]}, worst tower {A[:, q, c[q], 1].max():.3f}, by city " + " ".join(f"{A[i, q, c[q], 0].mean():.1f}" for i in I))
        L.append(f"2PHT&S as published    {cm(fx)[0]:6.1f} ({cm(fx)[1]:.3f})")
        N = A[:, 2:5, c[2], 0].mean(1)
        for q in (5, 6, 0, 1):
            B, v = A[:, q, c[q], 0], []
            for _ in range(4000):
                d = [g.choice(I[u], len(I[u])) for u in g.integers(0, len(I), len(I))]
                v.append(1 - sum(N[i].mean() for i in d) / sum(B[i].mean() for i in d))
            L.append(f"   network (mean of 3, {cm(N[:, None])[0]:.1f}) against {M[q]}: {1 - cm(N[:, None])[0] / cm(B[:, None])[0]:+.1%} [{np.quantile(v, .025):.1%}, {np.quantile(v, .975):.1%}], runs " + " ".join(f"{1 - m[r, c[r], 0] / m[q, c[q], 0]:+.0%}" for r in (2, 3, 4)))
    return L


def score_real():
    sys.path[1:1] = [str(P2 / "G33")]
    import data64 as D
    import run64
    C, L = dict(net=.05, rival=.02), ["MEASURED, exploratory (all sites used before), 64 beams, 25 + 19 local sweeps, 100 splits. Readings (misses). Sites A B E F H C"]
    six = lambda v: np.r_[v[:5], v[5:].mean(0, keepdims=True)]  # noqa: E731
    W = {g: [D.measured(g, tuple(x for x in "ABE" if x != g), s)[1] for s in range(100)] for g in SITES}
    cut = json.load(open(H / "cut64.json"))
    for b in (1, 4):
        Q = {"network (mean of 3)": [], "BeamCount-64": [], "GP-UCB": [], "2PHT&S calibrated": [], "2PHT&S as published": []}
        for g in SITES:
            Q["network (mean of 3)"].append(run64.result("net", g, b, 25, [C["net"]], W[g])[:, 0].mean(0))
            Q["BeamCount-64"].append(run64.result("rival", g, b, 25, [C["rival"]], W[g])[0, 0])
            z = np.load(H / f"trace_real_{g}_{b}.npz")
            for m, nm in (("gp", "GP-UCB"), ("pht", "2PHT&S calibrated")):
                Q[nm].append(np.array([[(v * w).sum() for v in D.stop(z[f"{m}_ok{j}"], z[f"{m}_p{j}"], cut[m], b)] + [0] for j, w in enumerate(W[g])]))
            v = []
            for j, w in enumerate(W[g]):
                ok, d = z[f"pht_ok{j}"][19:], z[f"pht_done{j}"][19:]
                k = np.where(d.any(1), d.argmax(1), d.shape[1] - 1)
                v.append([(w * ~ok[np.arange(len(k)), k]).sum(), (w * (k + 1) * b).sum(), (w * (k + 1)).sum(), 0])
            Q["2PHT&S as published"].append(np.array(v))
        Q = {k: six(np.stack(v)) for k, v in Q.items()}
        L.append(f"\n{b} per round")
        for nm, v in Q.items():
            m, e = v.mean(1), v[..., 0].std(1) / 10
            L.append(f"{nm:20s} mean {m[:, 1].mean():5.2f}, rounds {m[:, 2].mean():4.1f} | " + "  ".join(f"{x[1]:.1f} ({x[0]:.3f}{'' if x[0] <= .1 + 2 * y else ' OVER'})" for x, y in zip(m, e)))
        i = np.random.default_rng(0).integers(0, 6, (4000, 6))
        for a in ("network (mean of 3)", "BeamCount-64"):
            for r in ("GP-UCB", "2PHT&S calibrated"):
                x, y = Q[a][..., 1].mean(1), Q[r][..., 1].mean(1)
                L.append(f"   {a} against {r}: {1 - x.mean() / y.mean():+.1%} {np.percentile(1 - x[i].mean(1) / y[i].mean(1), [2.5, 97.5]).round(3)}, fewer at {(x < y).sum()} of 6")
    return L


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "score":
        L = score_real() if sys.argv[2] == "real" else score256(sys.argv[2])
        (H / f"summary_{sys.argv[2]}.txt").write_text("\n".join(L) + "\n")
        print("\n".join(L))
    elif sys.argv[1] == "cut64":  # cut on the simulated development towers, 1 per round, as G33
        sys.path[1:1] = [str(P2 / "G33")]
        import data64 as D
        import run64
        R = [searches(64, (t,), t["V"], t["V"].astype(float), np.zeros(len(t["V"])), t["dB"] >= -1, 0., 48, 1, 0) for t in run64.simtasks(25)]
        o = {m: [np.mean([[v.mean() for v in D.stop(r[m + "_ok"], r[m + "_p"], c)[:2]] for r in R], 0) for c in CUTS] for m in ("gp", "pht")}
        (H / "cut64.json").write_text(json.dumps({m: CUTS[int(np.argmin([x[1] for x in v]))] for m, v in o.items()}) + "\n")
        T = "SIMULATED development, 64 beams, 1 per round, readings (misses) by cut\n" + "\n".join(m + " " + " ".join(f"{x[1]:.2f} ({x[0]:.3f})" for x in v) for m, v in o.items())
        (H / "sim64.txt").write_text(T + "\n")
        print(T)
    else:
        with ProcessPoolExecutor(4) as ex:
            for n in ex.map(job, jobs(sys.argv[1])):
                pass
    print(round(time.time() - t0), "s", file=sys.stderr)

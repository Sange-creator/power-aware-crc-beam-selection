"""SIMULATED. PROTOCOL.md. python3 stress.py play <B|C1|C2> <v3_0|v3_1|v3_2|rival> : traces.  python3 stress.py score <A|A2|BC> : tables."""
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[1:1] = [str(H.parent / d) for d in ("G30", "G28", "G29", "G31")]
import run as g30  # noqa: E402
from run import CITIES, CUTS, D_ERR, K, N, g29  # noqa: E402

NET = ("v3_0", "v3_1", "v3_2")
MARK = {"BeamCount": .05, "rival": .05} | {m: .1 for m in NET}
KIND = {"B": ((.5, .5), (1., 1.)), "C1": ((.5, 1.),), "C2": ((.5, -1.),)}  # noise told, true noise (-1: receiver noise)
R = 40
T1 = (8, 8)  # beams kept after the scan, extra readings of each


def read(D, pk, s, g, m=1):
    """Mean in dB of m fresh readings of powers D (dB under the best, over the floor by pk)."""
    if s >= 0:
        return D + pk[..., None] + s / np.sqrt(m) * g.standard_normal(D.shape)
    p, o = 10 ** ((D + pk[..., None]) / 10), 0.
    for _ in range(m):  # power of signal plus unit floor noise over 4 symbols
        n = g.standard_normal((4, 2, *D.shape)) / np.sqrt(2)
        o = o + 10 * np.log10(((np.sqrt(p) + n[:, 0]) ** 2 + n[:, 1] ** 2).mean(0))
    return o / m


def noisy_context(t, cx, s, g):
    """The local sweeps cx are single noisy scans."""
    t = {k: v.copy() if k in ("dB", "pk", "P") else v for k, v in t.items()}
    v = np.maximum(read(t["dB"][cx].astype(float), t["pk"][cx].astype(float), s, g), 0)
    t["pk"][cx] = v.max(1)
    t["dB"][cx] = v - v.max(1, keepdims=True)
    t["P"][cx] = 10 ** (t["dB"][cx] / 10)
    return t


def play(kind, m):
    t0 = time.time()
    if m == "rival":
        import kstop
        import rival
        h, tree = json.load(open(g30.H / "tuned.json")), pickle.load(open(g30.H / "count.pkl", "rb"))
    else:
        G = g30.nets([m])
    for told, true in KIND[kind]:
        for ci in range(5):
            for tw in range(3):
                t, cx, q, db, V = g30.inputs(ci, tw, 1.)
                pk, OK, P, LB = t["pk"][q].astype(float), [], [], []
                if kind != "B" and true < 0:
                    V = np.stack([np.maximum(read(db[j].astype(float), pk[j], true, np.random.default_rng([51, ci, tw, j])), 0) for j in range(8)]).astype(np.float32)
                if kind == "B" and true != 1:
                    V = g30.inputs(ci, tw, true)[4]
                for j in range(8):
                    u = noisy_context(t, cx[j], true, np.random.default_rng([52, ci, tw, j])) if kind == "B" else t
                    ref = read(db[j].astype(float), pk[j], true, np.random.default_rng([53, ci, tw, j]))  # one noisy scan for the label
                    ref = (ref - ref.max(1, keepdims=True)).astype(np.float32)
                    for k, truth in enumerate((db[j], ref) if kind == "B" else (db[j],)):  # the truth only marks success
                        if m == "rival":
                            w = dict(u, dB=u["dB"].copy())
                            w["dB"][q[j]] = truth
                            ok, F = rival.run(h, w, cx[j], q[j], told, V=V[j], batch=4)
                            p = kstop.chance(tree, F)
                        else:
                            ok, p = [x[0] for x in g30.play(G, u, cx[j:j + 1], q[j:j + 1], truth[None], V[j:j + 1], told, 4)]
                        if k == 0:
                            OK.append(ok), P.append(p)
                        else:
                            assert np.array_equal(p, P[-1]), "the label must not change the search"
                            LB.append(ok)
                np.savez(H / f"trace_{kind}_{m}_{ci}_{tw}_{told}.npz", ok=np.stack(OK), p=np.stack(P), label=np.stack(LB or OK))
        print(kind, m, told, true, f"{time.time() - t0:.0f} s", flush=True)


def terminal(D, pk, s, g):
    """T1: a scan, then the strongest beams again. Failure for each user."""
    i = np.argsort(-read(D, pk, s, g), 1)[:, :T1[0]]
    E = np.take_along_axis(D, i, 1)
    b = np.take_along_axis(i, read(E, pk, s, g, max(T1[1], 1)).argmax(1)[:, None], 1)[:, 0]
    return D.max(1) - D[np.arange(len(D)), b] > 1


def table(a):
    """method x cut x (readings, miss, fallback, T0 used, search readings, old rule: readings, miss)."""
    kind, told, true, b, M, ci, tw = a
    if kind == "A2":  # stored searches of the one-time test; ci is the tower number
        import test as g31
        t, _, q_, db_, _ = g31.inputs(ci, 0.)
        z, pk_all = dict(db=db_), t["pk"][q_].astype(float)
    else:
        import data
        z = np.load(H.parent / f"G28/matched/{CITIES[ci]}_{tw}_0.5.npz")
        pk_all = data.load(CITIES[ci], tw, "gps3")["pk"][z["q"]].astype(float)
    o, g = np.zeros((len(M) + 1, len(CUTS), 7)), np.random.default_rng([61, ci, tw])
    for j in range(8):
        D, pk = z["db"][j].astype(float), pk_all[j]
        n = len(D)
        g1 = np.random.default_rng([62, ci, tw, j])
        e = terminal(D, pk, true, g1) if true else np.zeros(n, bool)
        c1 = K + T1[0] * T1[1] if true else K
        if true > 0:
            v = g29.shortlist(D, told, D_ERR / 2, D_ERR / 2, g1) if told == true else wrong_shortlist(D, told, true, g1)
        elif true < 0:
            v = wrong_shortlist(D, told, true, g1, pk)
        else:
            v = np.zeros(n, bool), np.full(n, K)
        F0, F1 = v[:2]
        P = [g.permutation(n) for _ in range(R)]
        for q, m in enumerate([*M, None]):
            if m:
                if kind == "A":
                    ok, p = [x[j] for x in g30.load(m, ci, tw, told, b)]
                    lab = ok
                elif kind == "A2":
                    w = {"BeamCount": "old", "rival": "rival"}.get(m, m)
                    y = np.load(H.parent / f"G31/trace_{w}_{ci}_{told}_{b}_25.npz")
                    ok = lab = y["ok"][j]
                    p = y["p"][j]
                else:
                    y = np.load(H / f"trace_{'B' if kind[0] == 'B' else kind}_{m}_{ci}_{tw}_{told}.npz")
                    ok, p = y["ok"][j], y["p"][j]
                    lab = y["label"][j] if kind == "B2" else ok
                p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
                T = ok.shape[1]
            for c, cut in enumerate(CUTS if m else CUTS[:1]):
                if m:
                    sc = np.log(p / (1 - p)) - cut * b * np.arange(1, T + 1)
                    C = np.where(lab, np.inf, sc).min(1)
                    low = np.minimum.accumulate(sc, 1)
                for i in P:
                    ca, te = i[:N], i[N:]
                    for al, w in ((0, D_ERR / .05), (1, 1 - D_ERR / .05)) if true else ((1, 1.),):
                        E = e[ca].sum()
                        t0 = E > al
                        f, r, s_ = F0[te] if t0 else e[te], F1[te] if t0 else np.full(len(te), c1), 0.
                        k = np.zeros(len(te), int)
                        if m and not t0:
                            lam = np.sort(C[ca][~e[ca]])[al - E]
                            hit = low[te] < lam
                            k = np.where(hit.any(1), hit.argmax(1) + 1, 0)
                        if m:
                            r = np.where(k > 0, k * b, r + (0 if t0 else T * b if true else 0))
                            f = np.where(k > 0, ~ok[te, np.maximum(k, 1) - 1], f)
                            s_ = 0. if t0 else np.where(k > 0, k * b, T * b).mean()
                            lam2 = np.sort(C[ca])[al]  # rule of G30, for comparison
                            hit = low[te] < lam2
                            k2 = np.where(hit.any(1), hit.argmax(1) + 1, 0)
                            old = np.where(k2 > 0, k2 * b, F1[te] + (T * b if true else 0)).mean(), np.where(k2 > 0, ~ok[te, np.maximum(k2, 1) - 1], F0[te]).mean()
                        else:
                            old = F1[te].mean(), F0[te].mean()
                        o[q, c] += w / R / 8 * np.array([r.mean(), f.mean(), (k == 0).mean(), t0, s_, *old])
    return o


def wrong_shortlist(D, told, true, g, pk=None):
    """T0 planned for the stated noise while the readings have the true noise."""
    import math
    pk = np.zeros(len(D)) if pk is None else pk
    c = math.sqrt(2) * told * -g29.ND.inv_cdf(D_ERR / 2 / (K - 1))
    v = read(D, pk, true, g)
    keep = v >= v.max(1, keepdims=True) - c
    n = keep.sum(1)
    M = np.array([0] + [g29.repeats(i - 1, told, D_ERR / 2) for i in range(1, K + 1)])[n]
    b = np.empty(len(D), int)
    for u in range(len(D)):
        w = np.flatnonzero(keep[u])
        b[u] = w[read(D[u:u + 1, w], pk[u:u + 1], true, g, max(int(M[u]), 1)).argmax()]
    return D.max(1) - D[np.arange(len(D)), b] > 1, K + n * M


def ci95(A, B, g):
    from scipy.stats import t
    v = []
    for _ in range(4000):
        i, k = g.integers(0, 5, 5)[:, None], g.integers(0, 3, (5, 3))
        v.append(1 - A[i, k].mean() / B[i, k].mean())
    x = np.log(A.mean(1) / B.mean(1))
    h = t.ppf(.975, 4) * x.std(ddof=1) / 5 ** .5
    return np.quantile(v, [.025, .975]), 1 - np.exp([x.mean() + h, x.mean() - h])


def nepal(ex, g):
    """Part A2: means of city means, as in G31."""
    M, I = ["BeamCount", "rival", *NET], [np.arange(9), np.arange(9, 12), np.arange(12, 15), np.arange(15, 18)]
    cm, L, S = lambda x: np.mean([x[i].mean(0) for i in I], 0), ["\nA2. Stored searches of G31, 18 Nepal towers, means of city means"], {}
    for s, b in g30.SET:
        X = S[f"A2_{s}_{b}"] = np.stack(list(ex.map(table, [("A2", s, s, b, M, j, 0) for j in range(18)])))
        m = cm(X)
        q, c = np.unravel_index(m[:2, :, 0].argmin(), (2, len(CUTS)))
        L.append(f"\nA2: noise {s} dB, {b} per round. Best rival {M[q]} cut {CUTS[c]}: {m[q, c, 0]:.1f} ({m[q, c, 1]:.4f}), fallback {m[q, c, 2]:.3f}, G30 rule {m[:2, :, 5].min():.1f}; no search {m[-1, 0, 0]:.1f} ({m[-1, 0, 1]:.4f})")
        B, k = X[:, q, c, 0], CUTS.index(.1)
        for nm, A in [("mean of 3", X[:, 2:5, k].mean(1))] + [(n, X[:, 2 + i, k]) for i, n in enumerate(NET)]:
            v = []
            for _ in range(4000):
                d = [g.choice(I[u], len(I[u])) for u in g.integers(0, 4, 4)]
                v.append(1 - sum(A[i, 0].mean() for i in d) / sum(B[i].mean() for i in d))
            a = cm(A)
            L.append(f"{nm:10s} {a[0]:6.1f} ({a[1]:.4f}) {a[2]:.3f} T0 {a[3]:.3f} | search part {a[4]:.1f} | worst tower {A[:, 1].max():.3f} | G30 rule {a[5]:.1f} ({a[6]:.4f}) | saving {1 - a[0] / cm(B[:, None])[0]:.1%} [{np.quantile(v, .025):.1%}, {np.quantile(v, .975):.1%}], cities {sum(A[i, 0].mean() < B[i].mean() for i in I)}/4, towers {(A[:, 0] < B).sum()}/18")
        print("\n".join(L[-5:]), flush=True)
    return L, S


def score(part):
    g, L, S = np.random.default_rng(0), [f"STRESS_G30. SIMULATED development, 15 towers, 8 splits, {R} redraws of the calibration users. Readings (misses); fallback share; T0 share"], {}
    J = [("A", s, s, b) for s, b in g30.SET] if part == "A" else [] if part == "A2" else [("B1", .5, .5, 4), ("B1", 1., 1., 4), ("B2", .5, .5, 4), ("B2", 1., 1., 4), ("C1", .5, 1., 4), ("C2", .5, -1., 4)]
    with ProcessPoolExecutor(4) as ex:
        for kind, told, true, b in J:
            M = (["BeamCount"] if kind == "A" else []) + ["rival", *NET]
            X = np.stack(list(ex.map(table, [(kind, told, true, b, M, c, t) for c in range(5) for t in range(3)]))).reshape(5, 3, len(M) + 1, len(CUTS), 7)
            S[f"{kind}_{told}_{true}_{b}"] = X
            pre = [CUTS.index(MARK[m]) for m in M] + [0]
            m = X.mean((0, 1))
            riv = range(M.index("rival") + 1)
            r = min(riv, key=lambda q: m[q, pre[q], 0])
            rb = min(((q, c) for q in riv for c in range(len(CUTS))), key=lambda x: m[x[0], x[1], 0])
            L.append(f"\n{kind}: told {told} dB, true {'receiver noise' if true < 0 else f'{true} dB'}, {b} per round. Best rival {M[r]}; at its best cut {M[rb[0]]} {CUTS[rb[1]]}: {m[rb[0], rb[1], 0]:.1f}")
            for q, nm in enumerate(M + ["no search"]):
                y = X[:, :, q, pre[q]]
                v = y.mean((0, 1))
                x = f"{nm:10s} {v[0]:6.1f} ({v[1]:.4f}) {v[2]:.3f} {v[3]:.3f} | search part {v[4]:.1f} | worst tower {y[..., 1].max():.3f} | G30 rule {v[5]:.1f} ({v[6]:.4f})"
                if nm in NET:
                    for nr, B in (("preset", X[:, :, r, pre[r], 0]), ("best cut", X[:, :, rb[0], rb[1], 0])):
                        i, k = ci95(y[..., 0], B, g)
                        x += f" | {nr} {1 - y[..., 0].mean() / B.mean():.1%} boot [{i[0]:.1%}, {i[1]:.1%}] t5 [{k[0]:.1%}, {k[1]:.1%}]"
                L.append(x)
            print("\n".join(L[-len(M) - 2:]), flush=True)
        l, z = nepal(ex, g) if part == "A2" else ([], {})
    L += l
    np.savez_compressed(H / f"result_{part}.npz", **S, **z)
    if part == "A":
        L.append("\nReadings until the first good served beam (perfect stop), mean, unfinished counted 72; share unfinished")
        for s, b in g30.SET:
            x = []
            for nm in ("BeamCount", "rival", *NET):
                v = [g30.load(nm, c, t, s, b)[0] for c in range(5) for t in range(3)]
                x.append(f"{nm} {np.mean([np.where(o.any(-1), (o.argmax(-1) + 1) * b, 72).mean() for o in v]):.1f} / {np.mean([(~o.any(-1)).mean() for o in v]):.3f}")
            L.append(f"noise {s}, {b} per round: " + "; ".join(x))
    (H / f"summary_{part}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L[-6:]))


if __name__ == "__main__":
    play(*sys.argv[2:4]) if sys.argv[1] == "play" else score(sys.argv[2])

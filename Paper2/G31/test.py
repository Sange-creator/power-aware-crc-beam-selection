"""SIMULATED. One-time test, PROTOCOL.md. python3 test.py rehearse | freeze | play net|rival|old | score [dev]"""
import hashlib
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
sys.path[1:1] = [str(H.parent / d) for d in ("G30", "G28", "G29")]
import g29  # noqa: E402
import run  # noqa: E402
from run import CUTS, D_ERR, N  # noqa: E402

K, NS, R = 256, 8, 100
NET, OLD = ("v3_0", "v3_1", "v3_2"), ("BeamCount", "BeamCount with noise")
SET = [(0., 1, 25), (.5, 1, 25), (1., 1, 25), (.5, 4, 25), (1., 4, 25), (1., 4, 6), (1., 4, 0)]
MAIN = (1., 4, 25)


def towers():
    import data
    return [(city, c, i) for city, cs in data.TEST.items() for c, i in data.towers(cs)]


def inputs(j, s, ns=NS):
    """Users, true powers and noisy readings of test tower j."""
    import data
    _, c, i = towers()[j]
    t = data.load(c, i, "gps3")
    cx, q = zip(*[(a, np.r_[b, d]) for a, b, d in data.splits(t, 2800, ns, 150)])
    cx, q = np.stack(cx), np.stack(q)
    db = t["dB"][q]
    e = np.stack([np.random.default_rng([3100, j, k]).standard_normal(db[k].shape) for k in range(ns)])
    return t, cx, q, db, np.maximum(db + t["pk"][q, None] + e * s, 0).astype(np.float32)


def play_net(G, t, cx, q, db, V, s, b, nc):
    r = [run.play(G, t, cx[j:j + 4], q[j:j + 4], db[j:j + 4], V[j:j + 4], s, b, nc=nc) for j in range(0, len(q), 4)]
    return [np.concatenate(x) for x in zip(*r)]


def play_count(which, P, t, cx, q, db, V, s, b, nc):
    import beamcount
    import kstop
    import rival
    h, m = P
    r = [rival.run(h, t, cx[j][:nc], q[j], s, V=V[j], batch=b) if which == "rival" else beamcount.run(h, t, cx[j][:nc], q[j], batch=b, observations=V[j])[::2] for j in range(len(q))]
    ok, F = [np.stack(x) for x in zip(*r)]
    return ok, kstop.chance(m, F.reshape(-1, *F.shape[2:])).reshape(ok.shape)


def policy(which):
    if which == "rival":
        return json.load(open(run.H / "tuned.json")), pickle.load(open(run.H / "count.pkl", "rb"))
    return json.load(open(H.parent / "G28/tuned_count.json")), pickle.load(open(H.parent / "G28/count_dev.pkl", "rb"))


def files():
    import data
    f = [ROOT / f"Sim/out/g28_models/{n}.pt" for n in NET] + [H / "PROTOCOL.md", H / "test.py"]
    f += [H.parent / "G30" / x for x in ("net.py", "run.py", "rival.py", "tuned.json", "count.pkl")] + [H.parent / "G29/g29.py"]
    f += [H.parent / "G28" / x for x in ("data.py", "kstop.py", "beamcount.py", "beambayes.py", "historical_score.py", "tuned_count.json", "count_dev.pkl", "lib_count.npz")]
    f += [H.parent / "G11" / x for x in ("classical.py", "prior.npy", "tuned_kernel_0.json", "tuned_kernel_6.json", "tuned_kernel_25.json")]
    return f + [data.path(c, i, "gps3") for _, c, i in towers()]


def digest():
    return "\n".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(ROOT)}" for f in files()) + "\n"


def check():
    assert (H / "FROZEN").read_text() == digest(), "a frozen file differs"


def play(what):
    check()
    t0 = time.time()
    P = [(n, run.nets([n])) for n in NET] if what == "net" else [(what, policy(what))]
    for s, b, nc in SET:
        for j in range(len(towers())):
            x = inputs(j, s)
            for n, p in P:
                f = H / f"trace_{n}_{j}_{s}_{b}_{nc}.npz"
                assert not f.exists(), f"{f.name}: the test runs once"
                ok, pr = play_net(p, *x, s, b, nc) if what == "net" else play_count(what, p, *x, s, b, nc)
                np.savez(f, ok=ok, p=pr)
        print(what, s, b, nc, f"{time.time() - t0:.0f} s", flush=True)


def tower(a):
    """method x cut x (readings, miss, fallback, rounds); last method: no search."""
    j, s, b, nc = a
    db = inputs(j, 0.)[3].astype(float)
    M = ("old", "rival", *NET)
    o = np.zeros((len(M) + 1, len(CUTS), 4))
    TR = [np.load(H / f"trace_{m}_{j}_{s}_{b}_{nc}.npz") for m in M]
    TR = [(z["ok"], z["p"]) for z in TR]
    for k in range(NS):
        n, g = db.shape[1], np.random.default_rng([3101, j, k])
        if s:
            F = g29.shortlist(db[k], s, D_ERR / 2, D_ERR / 2, np.random.default_rng([3102, j, k]))[:2]
            no = g29.shortlist(db[k], s, .05, .05, np.random.default_rng([3103, j, k]))[:2]
        else:
            F = no = (np.zeros(n, bool), np.full(n, K))
        o[-1] += np.array([no[1].mean(), no[0].mean(), 1, 2 if s else 1]) / NS
        P = [g.permutation(n) for _ in range(R)]
        for q, (ok, p) in enumerate(TR):
            ok, p = ok[k], np.clip(p[k].astype(float), 1e-6, 1 - 1e-6)
            T = ok.shape[1]
            for c, cut in enumerate(CUTS):
                sc = np.log(p / (1 - p)) - cut * b * np.arange(1, T + 1)
                for i in P:
                    for rank, w in ((1, D_ERR / .05), (2, 1 - D_ERR / .05)) if s else ((2, 1.),):
                        e = g29.early(ok[i], sc[i], rank)
                        t = i[N:]
                        hit, f = ok[t, np.maximum(e, 1) - 1], e == 0
                        o[q, c] += w / R / NS * np.array([np.where(f, F[1][t] + (T * b if s else 0), e * b).mean(), np.where(f, F[0][t], ~hit).mean(), f.mean(), np.where(f, T + (2 if s else 1), e).mean()])
    return o


def classic(j):
    """Rivals with an order fixed before the first reading, no noise: (readings, misses)."""
    import classical as cl
    t, cx, q, _, _ = inputs(j, 0.)
    M, kn, o = np.load(cl.H / "prior.npy"), json.load(open(cl.H / "tuned_kernel_25.json"))["setting"], []
    for k in range(NS):
        P = t["P"][q[k]].astype(float)
        E = cl.search.climb(P)
        S = (np.repeat(cl.FREE[None], len(P), 0), cl.s1.simple(t, cx[k], q[k])["Hybrid"], cl.score(kn, M, t, cx[k], q[k]))
        o.append([[v.mean() for v in cl.safe(P, x, E)[:2]][::-1] for x in S])
    return np.mean(o, 0)


def score():
    check()
    C = np.array([c for c, _, _ in towers()])
    U = list(dict.fromkeys(C))
    I = [np.flatnonzero(C == u) for u in U]
    cm = lambda x: np.mean([x[i].mean(0) for i in I], 0)  # noqa: E731
    g, L, Z, V = np.random.default_rng(31), ["G31. SIMULATED one-time test, 18 towers in Pokhara, Biratnagar, Bharatpur, Butwal. Means of city means, 8 x 100 draws. Readings (misses), fallback share, rounds"], {}, {}
    names = [*OLD, *NET, "no search"]
    pre = [CUTS.index(.05)] * 2 + [CUTS.index(.1)] * 3 + [0]
    with ProcessPoolExecutor(4) as ex:
        for s, b, nc in SET:
            X = np.stack(list(ex.map(tower, [(j, s, b, nc) for j in range(len(C))])))
            Z[f"{s}_{b}_{nc}"] = X
            m = cm(X)
            q, c = np.unravel_index(m[:2, :, 0].argmin(), (2, len(CUTS)))
            B = X[:, q, c]
            A = X[:, 2:5, pre[2]].mean(1)
            Q = [np.concatenate([g.choice(I[k], len(I[k])) for k in g.integers(0, 4, 4)]) for _ in range(4000)]
            # each drawn city counts the same: weight 1 / towers of that city
            w = 1 / np.array([(C == x).sum() for x in C])
            L.append(f"\nnoise {s} dB, {b} per round, {nc} local sweeps | best rival: {OLD[q]}, cut {CUTS[c]}")

            def line(nm, x, cmp=False):
                v, y = cm(x), [x[i, 0].mean() for i in I]
                t = f"{nm:21s} {v[0]:6.1f} ({v[1]:.4f}) {v[2]:.3f} {v[3]:4.1f}  worst tower {x[:, 1].max():.3f}, over 10% {(x[:, 1] > .1).sum():2d}/18  by city " + " ".join(f"{a:.1f}" for a in y)
                if cmp:
                    r = [1 - (w[i] * x[i, 0]).sum() / (w[i] * B[i, 0]).sum() for i in Q]
                    d = (1 - v[0] / cm(B)[0], *np.quantile(r, (.025, .975)), sum(a < B[i, 0].mean() for a, i in zip(y, I)), (x[:, 0] < B[:, 0]).sum())
                    t += f" | saving {d[0]:.1%} [{d[1]:.1%}, {d[2]:.1%}], cities {d[3]}/4, towers {d[4]}/18"
                    V[s, b, nc, nm] = (*d, v[1])
                L.append(t)
            for k in range(2):
                line(names[k], X[:, k, pre[k]])
            line("best rival", B)
            line("NETWORK (mean of 3)", A, True)
            for k in range(2, 5):
                line(names[k], X[:, k, pre[k]], True)
            line("no search", X[:, 5, 0])
        K_ = np.stack(list(ex.map(classic, range(len(C)))))
    L.append("\nno noise, 25 local sweeps, order fixed beforehand: " + "; ".join(f"{n} {a:.1f} ({b:.3f})" for n, (a, b) in zip(("free search", "Hybrid", "kernel"), cm(K_))))
    n = "NETWORK (mean of 3)"
    ok = lambda k: V[(*k, n)][0] >= .1 and V[(*k, n)][1] > 0 and V[(*k, n)][3] >= 3  # noqa: E731
    marks = [all(V[(*k, n)][5] <= (.10 if k[0] else .104) for k in SET[:5]), ok(MAIN), ok((.5, 4, 25)), all(V[(*MAIN, x)][0] > 0 for x in NET)]
    L.append("\nMARKS: " + ", ".join(f"{i + 1} {'met' if v else 'NOT MET'}" for i, v in enumerate(marks)) + f". VERDICT: {'PASSED' if all(marks) else 'FAILED'}")
    np.savez_compressed(H / "result.npz", names=names, cities=C, classic=K_, **Z)
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def rehearse():
    for ci, tw in ((1, 0), (3, 2)):
        for s, b in ((0., 1), (1., 4)):
            x = run.inputs(ci, tw, s)
            for n in ("v3_1", "rival", "old"):
                a = play_net(run.nets([n]), *x, s, b, 25) if n[0] == "v" else play_count(n, policy(n), *x, s, b, 25)
                e = run.load({"old": "BeamCount"}.get(n, n), ci, tw, s, b)
                print(ci, tw, s, b, n, "success equal:", (a[0] == e[0]).mean(), "largest change of miss chance:", np.abs(a[1] - e[1]).max(), flush=True)
    x = run.inputs(1, 0, 1.)
    for nc in (0, 6):
        for n in ("v3_1", "rival", "old"):
            a = play_net(run.nets([n]), *x, 1., 4, nc) if n[0] == "v" else play_count(n, policy(n), *x, 1., 4, nc)
            print(nc, "local sweeps", n, "success after 5, 18 rounds", a[0][..., 4].mean().round(3), a[0][..., -1].mean().round(3), "finite", np.isfinite(a[1]).all())


if __name__ == "__main__":
    w = sys.argv[1]
    if w == "freeze":
        assert not (H / "FROZEN").exists()
        (H / "FROZEN").write_text(digest())
    if w == "rehearse":
        rehearse()
    if w == "play":
        play(sys.argv[2])
    if w == "score":
        score()

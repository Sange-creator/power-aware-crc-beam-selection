"""PROTOCOL.md. python3 g61.py net | gp | score   (from Paper2/G61 or anywhere)"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / "G44")]
import g44  # noqa: E402

SITES, D = g44.SITES, g44.D
assert len(g44.G.site("B")["r"]) == 3042, "scenario 3 repaired twice"
CUT = dict(net=.05, gp=json.load(open(P2 / "G39/cut64.json")))
LEV = (.1, .05, .02, .01)
STREET = {g: (("A", "F", "H") if g in "AFH" else ("C1", "C2") if g in ("C1", "C2") else (g,)) for g in SITES}


def score_(p, cut):
    p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p)) - cut * 4 * np.arange(1, p.shape[-1] + 1)


def sets(g, s):
    """arms never and every drive"""
    return [x for i, x in enumerate(g44.sets(g, s)) if i % 4 in (0, 2)]


def net():
    import torch
    N, pack, rule, g36 = g44.world()
    o, t0 = {}, time.time()
    for g in SITES:
        O, P, M = [], [], []
        for s in range(g44.draws(g)):
            T = [(g44.task(g, *x), len(x[2])) for x in sets(g, s)]
            for j in range(0, len(T), 32):
                B = []
                for t, n in T[j:j + 32]:
                    q = np.r_[np.arange(19 + n), np.zeros(10 - n, int)]
                    B.append(pack(t | {k: t[k][q] for k in ("r", "a", "V", "dB")}))
                b = {k: torch.cat([x[0][k] for x in B]) for k in B[0][0]}
                dB, V = (torch.cat([x[i] for x in B]) for i in (1, 2))
                r = [g36.search(m, b, dB, V, 4, 48, rule) for m in N]
                O.append(np.stack([v[0] for v in r], 1)), P.append(np.stack([v[1] for v in r], 1)), M.extend(n for _, n in T[j:j + 32])
        o |= {f"ok_{g}": np.concatenate(O), f"p_{g}": np.concatenate(P).astype(np.float32), f"n_{g}": np.array(M)}  # set x run x user x round
        print(g, round(time.time() - t0), "s", flush=True)
    np.savez(H / "net.npz", **o)


def gpjob(a):
    import g39
    g, s = a
    O, P, M = [], [], []
    for x in sets(g, s):
        t, n = g44.task(g, *x), len(x[2])
        ok, p = g39.search(64, (t,), t["V"], t["dB"] >= -1, 0., 48, 4)
        O.append(np.r_[ok, np.ones((10 - n, 12), bool)][None]), P.append(np.r_[p, np.ones((10 - n, 12), np.float32)][None]), M.append(n)
    return np.array(O), np.array(P), np.array(M)


def gp():
    J = [(g, s) for g in SITES for s in range(g44.draws(g))]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(gpjob, J))
    o = {}
    for g in SITES:
        r = [v for (x, _), v in zip(J, R) if x == g]
        o |= {f"{k}_{g}": np.concatenate([v[i] for v in r]) for i, k in enumerate(("ok", "p", "n"))}
    np.savez(H / "gp.npz", **o)


def level(C, a):
    """as g37.simlam()"""
    f = np.sort(C)
    return f[max(int(a * (len(f) + 1)) - 1, 0)]


def play(ok, s, lam):
    go = s < lam
    k = np.where(go.any(-1), go.argmax(-1), -1)
    miss = np.where(k < 0, False, ~np.take_along_axis(ok, np.maximum(k, 0)[..., None], -1)[..., 0])
    return np.stack([miss, np.where(k < 0, 64, 4 * (k + 1))], -1).astype(float)


def score():
    six = lambda v: np.array([*v[:5], (v[5] + v[6]) / 2])  # noqa: E731
    L, X = ["MEASURED, exploratory, used sites A B E F H C. misses % by site, mean | readings"], {}
    say = lambda nm, v: L.append(f"{nm:46s} {(100 * v[:, 0]).round(1)} mean {100 * v[:, 0].mean():.1f}, at most 10% at {(v[:, 0] <= .1).sum()} | {v[:, 1].mean():.2f}")  # noqa: E731
    for m in ("net", "gp"):
        z = {g: np.load(P2 / (f"G37/trace_net4_{g}.npz" if m == "net" else f"G39/trace_ei4_{g}.npz")) for g in ("sim", *SITES)}
        runs = 3 if m == "net" else 1
        tr = lambda q, i: (q[f"ok{i}"].reshape(runs, -1, 12), score_(q[f"p{i}"].reshape(runs, -1, 12), CUT[m]))  # noqa: E731
        low = lambda ok, s: np.where(ok, np.inf, s).min(-1)  # noqa: E731
        T = [tr(z["sim"], i) for i in range(len(z["sim"].files) // 2)]
        Csim = np.concatenate([low(*t) for t in T], 1)  # run x user
        cal = {g: [np.stack(v) for v in zip(*[[a[:, :19] for a in tr(z[g], j)] for j in range(100)])] for g in SITES}  # split x run x 19 x 12
        C = {g: low(*cal[g]) for g in SITES}
        lam = {f"copied, {100 * a:.0f}% in simulation": {g: [level(Csim[r], a) for r in range(runs)] for g in SITES} for a in LEV}

        def pooled(out):
            o = {}
            for g in SITES:
                keep = [x for x in SITES if x not in out(g)]
                o[g] = []
                for r in range(runs):  # equal weight per tower: every tower has 1,900 users
                    o[g].append(level(np.concatenate([C[x][:, r].ravel() for x in keep]), .1))
            return o
        lam["pooled from other sites"] = pooled(lambda g: ("C1", "C2") if g in ("C1", "C2") else (g,))
        lam["pooled, same street left out"] = pooled(lambda g: STREET[g])
        L.append(f"\n{m}: MIXED drives, calibration users as test users")
        for nm, v in lam.items():
            q = np.array([np.mean([play(cal[g][0][:, r], cal[g][1][:, r], v[g][r]).mean((0, 1)) for r in range(runs)], 0) for g in SITES])
            X[m, "mixed", nm] = six(q)
            say(nm, X[m, "mixed", nm])
        W = np.load(H / f"{m}.npz")
        old = np.load(P2 / f"G44/{'net' if m == 'net' else 'gp'}.npz")
        L.append(f"\n{m}: RECORDED order")
        R = {}
        for g in SITES:
            ok, s, n = W[f"ok_{g}"], score_(W[f"p_{g}"], CUT[m]), W[f"n_{g}"]
            Cl = np.sort(low(ok[:, :, :19], s[:, :, :19]), -1)[..., 1]
            w = np.arange(10)[None] < n[:, None]
            w = w / w.sum(1, keepdims=True)
            nd = g44.draws(g)

            def f(th):
                v = play(ok[:, :, 19:], s[:, :, 19:], th[..., None, None])  # set x run x user x 2
                v = (v * w[:, None, :, None]).sum(2)
                return v.reshape(nd, -1, 2, runs, 2).mean((0, 1, 3))  # arm x 2
            a = f(Cl)
            b = old[g][:, :, :, [0, 2], :2].mean((0, 1, 2))
            assert np.abs(a - b).max() < .004, (g, a, b)
            R.setdefault("local", []).append(a)
            for nm, v in lam.items():
                R.setdefault(nm, []).append(f(np.tile(np.array(v[g])[None], (len(n), 1))))
        for nm, v in R.items():
            for i, a in enumerate(("first sweeps", "renewed")):
                X[m, a, nm] = six(np.array(v)[:, i])
                say(f"{nm}, {a}", X[m, a, nm])
    c = "copied, 10% in simulation"
    for k, a in (("A", "first sweeps"), ("B", "renewed")):
        d = X["net", a, "local"][:, 0] - X["net", a, c][:, 0]
        L.append(f"MARK {k}: local minus copied, points {(100 * d).round(1)} mean {100 * d.mean():.1f}: {'MET' if d.mean() < 0 and (d < 0).sum() >= 4 else 'FAILED'}")
    ok = [nm for nm in lam if nm.startswith("copied") and (X["net", "mixed", nm][:, 0] <= .1).all() and X["net", "mixed", nm][:, 1].mean() < 11.3]
    L.append(f"MARK C: {'MET' if not ok else 'FAILED'}, levels that hold at every site with fewer than 11.3 readings: {ok}")
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    t0 = time.time()
    {"net": net, "gp": gp, "score": score}[sys.argv[1]]()
    print(sys.argv[1], round(time.time() - t0), "s")

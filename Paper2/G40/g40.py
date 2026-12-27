"""PROTOCOL.md. python3 g40.py net | gp | list | score"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / "G37")]
import g37  # noqa: E402  repairs the loader of scenario 3

NC, SITES, D, M = (3, 6, 12, 25), g37.SITES, g37.D, g37.M
SUB = [np.random.default_rng([40, i]).permutation(19)[:9] for i in range(10)]
_s = (P2 / "G37/g37.py").read_text()
_a = _s.index("def lazy("), _s.index("def gpjob(")
_l = _s[_a[0]:_a[1]]
assert _l.count("- price).min(1))[1]") == 1
_ns = dict(np=np, logodds=g37.logodds)
exec(_l.replace("- price).min(1))[1]", "- price).min(1))[0]"), _ns)  # play on until the smallest of 19 is passed, which is below the threshold of any 9
lazy = _ns["lazy"]


def task(g, j, nc):
    """As data64.measured(), with facing and floor from the first nc sweeps only."""
    t = M.G.site(g)
    c, ca, te, w = M.split6(g, 1301, j)
    c = c[:nc]
    a = (M.G.aim(t, c, M.G.slope(g37.src(g))) - 31.5) * D.STEP
    R = 10 * np.log10(t["P"])
    return D.form(R - R[c].min(), t["r"], a, c, np.r_[ca, te]), w


def net():
    import torch
    sys.path[1:1] = [str(P2 / "G36")]
    import g36
    N, pack, _ = g36.world(64)
    rule, t0 = g36.rule(64), time.time()

    def pad(t):
        b, dB, V = pack(t)
        n = b["cr"].shape[1]
        f = lambda v: torch.cat([v, v[:, :1].expand(-1, 25 - n, *v.shape[2:])], 1) if n < 25 else v  # noqa: E731
        return b | {k: f(b[k]) for k in ("cr", "cang", "cd", "cpk")} | dict(m=(torch.arange(25, device=dB.device) < n).float()[None]), dB, V
    for nc in NC:
        for g in SITES:
            T = [pad(task(g, j, nc)[0]) for j in range(100)]
            R = [tuple(np.stack(v) for v in zip(*[lazy(g36, m, *t, 4, rule, .05, np.inf) for m in N])) for t in T]
            np.savez(H / f"trace_net_{nc}_{g}.npz", **{f"ok{j}": r[0] for j, r in enumerate(R)}, **{f"p{j}": np.float32(r[1]) for j, r in enumerate(R)})
        print(nc, round(time.time() - t0), "s", flush=True)


def gpjob(a):
    nc, g = a
    sys.path[1:1] = [str(P2 / "G35")]
    import g35
    pub, prior, h, m = g35.cached(64, lambda: g35.tools(64))
    o = {}
    for j in range(100):
        t = task(g, j, nc)[0]
        Z, ep, e = prior(t)
        ok, F = pub.gp(h, Z, ep, t["V"], t["dB"] >= -1, 0., 48, 4, e)
        o[f"ok{j}"], o[f"p{j}"] = ok[None], m.predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(ok.shape)[None].astype(np.float32)
    np.savez(H / f"trace_gp_{nc}_{g}.npz", **o)


def listjob(a):
    """misses and readings: split x (19, then the 9s) x 2"""
    nc, g = a
    G, T = M.G, json.load(open(P2 / "G13/tuned.json"))
    h = T[g if g in M.DEV else "final 6"]["kernel"]
    src, t, o = g37.src(g) if g in M.DEV else M.DEV, G.site(g), np.zeros((100, 11, 2))
    for j in range(100):
        c, ca, te, w = M.split6(g, 1301, j)
        for i, s in enumerate([np.arange(19), *SUB]):
            q = np.r_[ca[s], te]
            G.NCAL = len(s)
            try:
                m, r = G.safe(t["P"][q], t["E"][q], G.ranking(G.kernel(h, src, t, c[:nc], q), h["stride"]), h["up"])
            finally:
                G.NCAL = 19
            o[j, i] = (m * w).sum(), (r * w).sum()
    return o


def sitejob(a):
    """run x split x (19, then the 9s) x (misses, readings, rounds)"""
    k, nc, g = a
    z, cut = np.load(H / f"trace_{k}_{nc}_{g}.npz"), .05 if k == "net" else json.load(open(P2 / "G35/cut64.json"))["gp"]
    n = len(z["ok0"])
    o = np.zeros((n, 100, 11, 3))
    for j in range(100):
        w = D.measured(g, g37.src(g), j)[1]
        for r in range(n):
            ok = z[f"ok{j}"][r]
            T = ok.shape[1]
            s = g37.logodds(z[f"p{j}"][r]) - cut * 4 * np.arange(1, T + 1)
            C = np.where(ok, np.inf, s).min(1)[:19]
            low, u = np.minimum.accumulate(s[19:], 1), np.arange(len(w))
            for i, lam in enumerate([np.sort(C)[1], *[C[x].min() for x in SUB]]):
                hit = low < lam
                e = np.where(hit.any(1), hit.argmax(1), -1)
                o[r, j, i] = (w * np.where(e < 0, False, ~ok[19:][u, e])).sum(), (w * np.where(e < 0, 64, (e + 1) * 4)).sum(), (w * np.where(e < 0, 16, e + 1)).sum()
    return o


def score():
    six = lambda v: np.concatenate([v[:5], v[5:].mean(0, keepdims=True)])  # noqa: E731
    X, L = {}, ["MEASURED, exploratory. 64 beams, six sites A B E F H C, 100 splits, facing and floor from the context sweeps only. Readings (misses %)"]
    with ProcessPoolExecutor(4) as ex:
        for k in ("net", "gp"):
            R = list(ex.map(sitejob, [(k, nc, g) for nc in NC for g in SITES]))
            X[k] = np.stack([six(np.stack(R[7 * i:7 * i + 7])) for i in range(4)])  # context x site x run x split x rule x 3
        R = list(ex.map(listjob, [(nc, g) for nc in NC for g in SITES]))
        X["list"] = np.stack([six(np.stack(R[7 * i:7 * i + 7])) for i in range(4)])[:, :, None]
    ix, f = np.random.default_rng(0).integers(0, 6, (4000, 6)), {}
    for n, sl in ((19, slice(0, 1)), (9, slice(1, 11))):
        for i, nc in enumerate(NC):
            L.append(f"\n{nc} context + {n} calibration sweeps")
            for k in ("net", "gp", "list"):
                v = X[k][i][:, :, :, sl]  # site x run x split x subset x c
                q = v.mean((1, 2, 3))
                f[k, n, nc] = q[:, 1]
                e = v[..., 0].mean((1, 3)).std(1) / 10
                p = v[..., 0]
                L.append(f"{k:5s} {q[:, 1].mean():5.2f} ({100 * q[:, 0].mean():.1f}) sites {q[:, 1].round(1)} misses {(100 * q[:, 0]).round(1)} kept at {(q[:, 0] <= .1 + 2 * e).sum()} of 6; split-sites over 15% {(p > .15).mean():.2f}, over 20% {(p > .2).mean():.2f}" + (f"; runs {v[..., 1].mean((0, 2, 3)).round(2)}, rounds {q[:, 2].mean():.2f}" if k != "list" else ""))
            a, b = f["net", n, nc], min((f[k, n, nc] for k in ("gp", "list")), key=np.mean)
            L.append(f"network against the better rival: {1 - a.mean() / b.mean():+.1%} {np.percentile(1 - a[ix].mean(1) / b[ix].mean(1), [2.5, 97.5]).round(3)}, fewer at {(a < b).sum()} of 6")
    a, b = f["net", 9, 6], f["list", 19, 25]
    L.append(f"\nnetwork with 6 + 9 sweeps {a.mean():.2f} against the list with 25 + 19 {b.mean():.2f}: {1 - a.mean() / b.mean():+.1%} {np.percentile(1 - a[ix].mean(1) / b[ix].mean(1), [2.5, 97.5]).round(3)}, fewer at {(a < b).sum()} of 6")
    np.savez(H / "table.npz", **{k: v.mean(3) if k != "list" else v.mean(3) for k, v in X.items()})
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    t0, w = time.time(), sys.argv[1]
    if w == "gp":
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(gpjob, [(nc, g) for nc in NC for g in SITES]))
    else:
        globals()[w]()
    print(w, round(time.time() - t0), "s", file=sys.stderr)

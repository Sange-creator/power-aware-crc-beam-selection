"""PROTOCOL.md. python3 g37.py net | count | gp | tune | list | score"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
SITES = ("A", "B", "E", "F", "H", "C1", "C2")
sys.path[1:1] = [str(P2 / d) for d in ("G33", "G13", "G12")]
import data64 as D  # noqa: E402
import real2 as M  # noqa: E402
from e17 import s2  # noqa: E402

LAG = {int(k): v for k, v in json.load(open(P2 / "G22/lags.json")).items()}
_raw = s2.load


def load(i):
    """As ../G22/lag.py load()"""
    xy, P, q = _raw(i)
    L = LAG.get(i, 0)
    if not L:
        return xy, P, q
    k, s = [], []
    for v in np.unique(q):
        ix = np.flatnonzero(q == v)
        j = np.arange(max(0, -L), min(len(ix), len(ix) - L))
        k.append(ix[j]), s.append(ix[j + L])
    k, s = np.concatenate(k), np.concatenate(s)
    return xy[s], P[k], q[k]


s2.load = load
src = lambda g: tuple(x for x in "ABE" if x != g)  # noqa: E731
real = lambda g: [D.measured(g, src(g), j)[0] for j in range(100)]  # noqa: E731


def sim():
    import run64
    return run64.simtasks(25)


def save(name, R):
    np.savez(H / f"trace_{name}.npz", **{f"ok{j}": r[0] for j, r in enumerate(R)}, **{f"p{j}": np.float32(r[1]) for j, r in enumerate(R)})


def logodds(p):
    p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def simlam(z, r, cut, b):
    """Threshold with 10% misses on the simulated development towers."""
    f = []
    for i in range(len(z.files) // 2):
        p = z[f"p{i}"][r]
        f.append(np.where(z[f"ok{i}"][r], np.inf, logodds(p) - cut * b * np.arange(1, p.shape[1] + 1)).min(1))
    f = np.sort(np.concatenate(f))
    return f[int(.1 * (len(f) + 1)) - 1]


def lazy(g36, net, b, dB, V, batch, h, cut, lam, T=48):
    """g36.search() for one split. Calibration users are played in full, test users until the local threshold, the copied one and the common length are all decided.
    Later rounds, which no rule reads, are stored as success with miss chance 1."""
    import torch
    cal = lambda v: v[:, :19]  # noqa: E731
    B = {k: cal(v) if k in ("r", "ang") else v for k, v in b.items()}
    ok, p = [x[0] for x in g36.search(net, B, cal(dB), cal(V), batch, T, h)]
    price = cut * batch * np.arange(1, ok.shape[1] + 1)
    low = min(np.sort(np.where(ok, np.inf, logodds(p) - price).min(1))[1], lam)
    need = np.sort([np.flatnonzero(~o).max() + 2 if (~o).any() else 1 for o in ok])[17]
    n = dB.shape[1] - 19
    O, P = np.ones((n, ok.shape[1]), bool), np.ones((n, ok.shape[1]), np.float32)
    on = np.arange(19, 19 + n)
    read = torch.zeros((1, n, dB.shape[2]), dtype=torch.bool, device=dB.device)
    with torch.no_grad():
        for i in range(ok.shape[1] + 1):
            t = torch.as_tensor(on, device=dB.device)
            v = V[:, t]
            z, s, y = net(dict(b, r=b["r"][:, t], ang=b["ang"][:, t], obs=read.float(), val=v * read))
            if i:
                q = torch.sigmoid(s)[0].cpu().numpy()
                O[on - 19, i - 1], P[on - 19, i - 1] = (dB[:, t].gather(2, y.argmax(-1, keepdim=True))[0, :, 0] >= -1).cpu().numpy(), q
                go = np.flatnonzero((logodds(q) - price[i - 1] >= low) | (i < need))
                if not len(go) or i == ok.shape[1]:
                    break
                k = torch.as_tensor(go, device=dB.device)
                on, read, z = on[go], read[:, k], z[:, k]
            read = g36.choose(torch.softmax(torch.where(read, -1e9, z), -1), read, batch, h)
    return np.concatenate([ok, O]), np.concatenate([p, P])


def gpjob(a):
    x, b = a
    sys.path[1:1] = [str(P2 / "G35")]
    import g35
    o = []
    for t in (sim() if x == "sim" else real(x)):
        pub, prior, h, m = g35.cached(64, lambda: g35.tools(64))
        Z, ep, e = prior(t)
        ok, F = pub.gp(h, Z, ep, t["V"], t["dB"] >= -1, 0., 48, b, e)
        o.append((ok[None], m.predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(ok.shape)[None]))
    save(f"gp{b}_{x}", o)


def stop3(ok, p, cut, b, lam):
    """misses, readings, rounds of the test users: local threshold, one common length, copied threshold"""
    p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
    T, n = ok.shape[1], len(ok) - 19
    s = np.log(p / (1 - p)) - cut * b * np.arange(1, T + 1)
    o = [D.stop(ok, p, cut, b)]
    need = np.sort([np.flatnonzero(~v).max() + 2 if (~v).any() else 1 for v in ok[:19]])[17]
    o.append((~ok[19:, need - 1], np.full(n, need * b), np.full(n, need)) if need <= T else (np.zeros(n), np.full(n, 64), np.full(n, 64 // b)))
    go = s[19:] < lam
    k = np.where(go.any(1), go.argmax(1), -1)
    o.append((np.where(k < 0, False, ~ok[19:][np.arange(n), k]), np.where(k < 0, 64, (k + 1) * b), np.where(k < 0, 64 // b, k + 1)))
    return o


def score():
    six = lambda v: np.concatenate([v[:5], v[5:].mean(0, keepdims=True)])  # noqa: E731
    W = {g: [D.measured(g, src(g), j)[1] for j in range(100)] for g in SITES}
    gc = json.load(open(P2 / "G35/cut64.json"))["gp"]
    say = lambda *a: (L.append(" ".join(map(str, a))), print(L[-1]))  # noqa: E731
    L, X = [], {}
    say("MEASURED, exploratory, scenario 3 repaired. Sites A B E F H C, 25 + 19 local sweeps, 100 splits")
    for nm, key, b, cut in (("network", "net1", 1, .05), ("network, joint picks", "net4", 4, .05), ("BeamCount-64", "count1", 1, .02), ("GP-UCB", "gp1", 1, gc), ("GP-UCB", "gp4", 4, gc)):
        z = np.load(H / f"trace_{key}_sim.npz") if key != "net1" and key != "count1" else np.load(P2 / f"G33/trace_sim_{dict(net1='net', count1='rival')[key]}_1_25.npz")
        lam = [simlam(z, r, cut, b) for r in range(len(z["ok0"]))]
        R = np.zeros((7, len(lam), 3, 100, 3))
        for i, g in enumerate(SITES):
            z = np.load(H / f"trace_{key}_{g}.npz")
            for j, w in enumerate(W[g]):
                for r in range(len(lam)):
                    R[i, r, :, j] = [[(v * w).sum() for v in o] for o in stop3(z[f"ok{j}"][r], z[f"p{j}"][r], cut, b, lam[r])]
        X[key] = six(R)
        say(f"\n{nm}, {b} per round")
        for a, t in enumerate(("local threshold", "one common length", "copied threshold")):
            m = X[key][:, :, a].mean((1, 2))
            say(f"  {t:18s} misses % {(100 * m[:, 0]).round(1)} readings {m[:, 1].round(1)} mean {m[:, 1].mean():.2f} rounds {m[:, 2].mean():.2f}")
        e = X[key][:, :, 0, :, 0].mean(1)
        say("  target kept (10% + 2 SE) at", int((e.mean(1) <= .1 + 2 * e.std(1) / 10).sum()), "of 6; runs", X[key][:, :, 0, :, 1].mean((0, 2)).round(2), "copied, by run, worst site", (100 * X[key][:, :, 2, :, 0].mean(2).max(0)).round(1))
    K = np.load(H / "list.npz")
    for k in ("new", "old"):
        m = six(np.stack([K[f"{k}_{g}"] for g in SITES]))
        X[k] = m
        say(f"\nkernel list, {'settings chosen on repaired sites' if k == 'new' else 'old settings'}: misses % {(100 * m[..., 0].mean(1)).round(1)} readings {m[..., 1].mean(1).round(1)} mean {m[..., 1].mean():.2f}")
    ix = np.random.default_rng(0).integers(0, 6, (4000, 6))
    f = {k: X[k][:, :, 0, :, 1].mean((1, 2)) for k in ("net1", "net4", "count1", "gp1", "gp4")} | {k: X[k][..., 1].mean(1) for k in ("new", "old")}
    f |= {k + " common": X[k][:, :, 1, :, 1].mean((1, 2)) for k in ("net1", "net4", "count1", "gp1", "gp4")}
    say("")
    for a, c in (("net4", "new"), ("net4", "old"), ("net4", "gp4"), ("net4", "net4 common"), ("net1", "gp1"), ("count1", "gp1"), ("net1", "count1"), ("net1", "net1 common"), ("count1", "count1 common"), ("gp1", "gp1 common"), ("gp4", "gp4 common"), ("net1", "new"), ("count1", "new"), ("gp4", "new"), ("gp1", "new")):
        say(f"{a} against {c}: {1 - f[a].mean() / f[c].mean():+.1%} {np.percentile(1 - f[a][ix].mean(1) / f[c][ix].mean(1), [2.5, 97.5]).round(3)} fewer at {(f[a] < f[c]).sum()} of 6")
    for k in ("net1", "net4", "count1", "gp1", "gp4"):
        d = X[k][:, :, 0, :, 2].mean((1, 2))
        say(f"{k}: the list is cheaper if a round costs more than {(f['new'].mean() - f[k].mean()) / (d.mean() - 1):.2f} readings; by site {((f['new'] - f[k]) / (d - 1)).round(1)}")
    np.savez(H / "table.npz", **{k: v if k in ("new", "old") else v.mean(3) for k, v in X.items()})
    (H / "summary.txt").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    t0, what = time.time(), sys.argv[1]
    if what == "net":
        sys.path[1:1] = [str(P2 / "G36")]
        import g36
        N, pack, _ = g36.world(64)
        rule = g36.rule(64)
        for x in ("sim", *SITES):
            T = sim() if x == "sim" else real(x)
            for b, h in ((4, rule), (1, g36.OLD)):
                if (x, b) == ("sim", 1) or (x == "sim" and (H / "trace_net4_sim.npz").exists()):
                    continue
                if x == "sim":
                    save("net4_sim", [tuple(np.stack(v) for v in zip(*[[u[0] for u in g36.search(m, *pack(t), b, 48, h)] for m in N])) for t in T])
                    continue
                z = np.load(H / "trace_net4_sim.npz" if b == 4 else P2 / "G33/trace_sim_net_1_25.npz")
                lam = [simlam(z, r, .05, b) for r in range(3)]
                save(f"net{b}_{x}", [tuple(np.stack(v) for v in zip(*[lazy(g36, m, *pack(t), b, h, .05, lam[r]) for r, m in enumerate(N)])) for t in T])
                print(x, b, round(time.time() - t0), "s", flush=True)
            print(x, round(time.time() - t0), "s", flush=True)
    if what == "count":
        import run64
        f = run64.player("rival")
        for x in SITES:
            save(f"count1_{x}", [f(t, 1) for t in real(x)])
    if what == "gp":
        with ProcessPoolExecutor(3) as ex:
            list(ex.map(gpjob, [(x, b) for b in (4, 1) for x in ("sim", *SITES)]))
    if what == "tune":  # G13 tune(), 6-drive design only
        M.H = H
        z, o, G = np.random.default_rng(13), {}, M.G
        hs = [G.draw(z) for _ in range(G.NSET)]
        with ProcessPoolExecutor(4) as ex:
            V = {(v, s): M.run(ex, 6, v, s, 1300, G.NTUNE, hs) for v in M.DEV for s in [tuple(x for x in M.DEV if x != v)] + [tuple(x for x in M.DEV if x not in (g, v)) for g in M.DEV if g != v]}
        best = lambda A: hs[int(np.mean([a.mean(0)[:, 1] for a in A], 0).argmin())]  # noqa: E731
        o["final 6"] = best([V[v, tuple(x for x in M.DEV if x != v)] for v in M.DEV])
        for g in M.DEV:
            o[g] = best([V[v, tuple(x for x in M.DEV if x not in (g, v))] for v in M.DEV if v != g])
        (H / "tuned.json").write_text(json.dumps(o, indent=1) + "\n")
    if what == "list":
        T = {"new": json.load(open(H / "tuned.json")), "old": {k: v["kernel"] for k, v in json.load(open(P2 / "G13/tuned.json")).items()}}
        with ProcessPoolExecutor(4) as ex:
            np.savez(H / "list.npz", **{f"{k}_{g}": M.run(ex, 6, g, src(g) if g in M.DEV else M.DEV, 1301, 100, [T[k][g if g in M.DEV else "final 6"]])[:, 0] for k in T for g in SITES})
    if what == "score":
        score()
    print(what, round(time.time() - t0), "s", file=sys.stderr)

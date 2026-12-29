"""PROTOCOL.md. python3 g57.py simnet | simgp | choose | net | gp | ordernet | ordergp | score"""
import json
import os
import pickle
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

warnings.filterwarnings("ignore")
import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / d) for d in ("G44", "G39", "G36", "G35", "G37", "G33")]
import g37  # noqa: E402  (repairs scenario 3)
import data64 as D  # noqa: E402
import g44  # noqa: E402  (loads a second copy of the same repair)

g37.s2.load = g37.load  # one repair only (E39)
assert len(g44.G.site("B")["r"]) == 3042, "scenario 3 repaired twice"

SITES = ("A", "B", "E", "F", "H", "C1", "C2")
AS, BS, CS, T = range(2, 11), (2, 4, 6, 8), (0, .05, .1, .2, .4), 48
RHO = (14, 28)
counts = lambda a, b: np.arange(a, T + 1, b)  # noqa: E731
src = g37.src


def stop(L, s, n, c, last=None):
    """L: loss, s: log odds of a miss (user x round), n: readings after each round. loss, readings, rounds of users after the first 19."""
    x = s - c * n
    lam = np.sort(np.where(L[:19] > 1, x[:19], np.inf).min(1))[1]
    go = x[19:last] < lam
    any_, k = go.any(1), go.argmax(1)
    r = np.arange(len(k))
    return np.where(any_, L[19:last][r, k], 0.), np.where(any_, n[k], 64.), np.where(any_, k + 1., len(n) + 1.)


# ------------------------------------------------------------------ simulated development towers
def simtask():
    return [D.task(D.raw(n), [57, i, j], nt=40) for j in range(3) for i, n in enumerate(D.names(True))]


def full(net, g36, h, b, dB, V, a, c):
    """All users of a stack of tasks, all rounds"""
    import torch
    read, L, S = torch.zeros_like(dB, dtype=torch.bool), [], []
    n = 0
    with torch.no_grad():
        while True:
            z, s, y = net(dict(b, obs=read.float(), val=V * read))
            if n:
                L.append(-dB.gather(2, y.argmax(-1, keepdim=True))[..., 0]), S.append(s)
            k = c if n else a
            if n + k > T:
                break
            read = g36.choose(torch.softmax(torch.where(read, -1e9, z), -1), read, k, h)
            n += k
    return torch.stack(L, -1).cpu().numpy(), torch.stack(S, -1).cpu().numpy().astype(float)


def nets():
    import g36
    N, pack, _ = g36.world(64)
    return N, pack, g36, g36.rule(64)


def stack(P):
    import torch
    return {k: torch.cat([x[0][k] for x in P]) for k in P[0][0]}, torch.cat([x[1] for x in P]), torch.cat([x[2] for x in P])


def cost(L, S, n):
    """c x rho: mean cost, misses, readings, rounds over tasks"""
    o = []
    for c in CS:
        v = np.array([[x.mean() for x in (d > 1, m, k)] for d, m, k in (stop(l, s, n, c) for l, s in zip(L, S))]).mean(0)
        o.append([*v])
    return np.array(o)


def simnet():
    N, pack, g36, h = nets()
    X = simtask()
    U = [len(t["r"]) for t in X]  # a few towers have fewer users: pad with user 0, cut again before scoring
    P = [pack(t | {k: t[k][np.r_[np.arange(u), np.zeros(59 - u, int)]] for k in ("r", "a", "V", "dB")}) for t, u in zip(X, U)]
    print("users per task", min(U), max(U), flush=True)
    Q = [stack(P[i:i + 15]) for i in range(0, len(P), 15)]
    R = np.zeros((3, len(AS), len(BS), len(CS), 3))
    t0 = time.time()
    for i, a in enumerate(AS):
        for j, b in enumerate(BS):
            for r, m in enumerate(N):
                o = [full(m, g36, h, *q, a, b) for q in Q]
                R[r, i, j] = cost([v[:u] for v, u in zip(np.concatenate([x[0] for x in o]), U)], [v[:u] for v, u in zip(np.concatenate([x[1] for x in o]), U)], counts(a, b))
        print(a, round(time.time() - t0), flush=True)
    np.savez(H / "simnet.npz", R=R)


# ------------------------------------------------------------------ rival
def gp_tools():
    import ei
    import fit
    t = (P2 / "G35/pub.py").read_text()
    for x, y in (('m0 + h["kap"] * np.sqrt(var)', 'logei(m0, var, read, h["kap"])'), ("if i % batch == 0:", "if i in batch[0]:"), ("if (i + 1) % batch:", "if i + 1 not in batch[1]:")):
        assert t.count(x) == 1, x
        t = t.replace(x, y)
    ns = {"__name__": "gp_sched", "logei": ei.logei}
    exec(compile(t, "gp_sched", "exec"), ns)
    prior = fit.world(64)[0]
    hh, m = pickle.load(open(P2 / "G39/ei64.pkl", "rb"))
    return ns["gp"], prior, hh, m


_G = {}


def gp(t, a, b):
    if not _G:
        _G["x"] = gp_tools()
    f, prior, h, m = _G["x"]
    n = counts(a, b)
    Z, ep, e = prior(t)
    L, F = f(h, Z, ep, t["V"], t["dB"], 0., int(n[-1]), ({0, *n[:-1].tolist()}, set(n.tolist())), e)
    return -L, g37.logodds(m.predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(L.shape)), n


def simgp_job(i):
    t, R = simtask()[i], np.zeros((len(AS), len(BS), len(CS), 3))
    for x, a in enumerate(AS):
        for y, b in enumerate(BS):
            L, S, n = gp(t, a, b)
            R[x, y] = cost([L], [S], n)
    return R


def simgp():
    with ProcessPoolExecutor(4) as ex:
        np.savez(H / "simgp.npz", R=np.mean(list(ex.map(simgp_job, range(45))), 0)[None])


def choose():
    o = {}
    for k in ("net", "gp"):
        R = np.load(H / f"sim{k}.npz")["R"].mean(0)
        for rho in RHO:
            C = R[..., 1] + rho * R[..., 2]
            i, j, c = np.unravel_index(C.argmin(), C.shape)
            o[f"{k}{rho}"] = dict(a=AS[i], b=BS[j], c=CS[c], sim_cost=round(C.min(), 3), sim=R[i, j, c].round(3).tolist())
            print(k, rho, o[f"{k}{rho}"], "| 4 and 4 at the old price:", C[2, 1, 1 if k == "net" else 0].round(2), "| best by first size", dict(zip(AS, C.min((1, 2)).round(2))))
    json.dump(o, open(H / "FROZEN.json", "w"), indent=1)


# ------------------------------------------------------------------ measured sites
CASES = [(x, s, a) for x in (.05, .2, .5) for s in (1, 100) for a in (1, 2)]


def stats(d, n, k, w):
    """readings, rounds, miss %, loss, cost 0/14/28, 36 modeled rates (as G51)"""
    co = n + np.array([0, 14, 28])[:, None] * k
    rate = [np.maximum(1 - x * co / 64, 0) @ (w * np.log2(1 + s * 10 ** (-a * d / 10))) for x, s, a in CASES]
    return np.r_[n @ w, k @ w, 100 * ((d > 1) @ w), d @ w, co @ w, np.ravel(rate)]


def lazy(net, g36, h, b, dB, V, a, bb, lam, c):
    """Test users only, until each is served."""
    import torch
    N = dB.shape[1]
    out = np.zeros((3, N))
    out[1], out[2] = 64, len(counts(a, bb)) + 1
    on, read, n, k = torch.arange(N, device=dB.device), torch.zeros_like(dB, dtype=torch.bool), 0, 0
    with torch.no_grad():
        while len(on):
            v = V[:, on]
            z, s, y = net(dict(b, r=b["r"][:, on], ang=b["ang"][:, on], obs=read.float(), val=v * read))
            if n:
                go = torch.as_tensor(s[0].cpu().numpy().astype(float) - c * n < lam, device=dB.device)
                i = on[go].cpu().numpy()
                out[:, i] = np.stack([-dB[:, on].gather(2, y.argmax(-1, keepdim=True))[0, :, 0][go].cpu().numpy(), np.full(len(i), n), np.full(len(i), k)])
                on, read, z = on[~go], read[:, ~go], z[:, ~go]
            m = bb if n else a
            if n + m > T or not len(on):
                break
            read = g36.choose(torch.softmax(torch.where(read, -1e9, z), -1), read, m, h)
            n, k = n + m, k + 1
    return out


def net():
    N, pack, g36, h = nets()
    Z, R, t0 = json.load(open(H / "FROZEN.json")), {}, time.time()
    for g in SITES:
        X = [D.measured(g, src(g), j) for j in range(100)]
        P = [pack(t) for t, _ in X]
        for rho in RHO:
            s = Z[f"net{rho}"]
            o = np.zeros((3, 100, 43))
            for r, m in enumerate(N):
                for i in range(0, 100, 25):
                    q = [({k: (v[:, :19] if k in ("r", "ang") else v) for k, v in p[0].items()}, p[1][:, :19], p[2][:, :19]) for p in P[i:i + 25]]
                    L, S = full(m, g36, h, *stack(q), s["a"], s["b"])
                    x = S - s["c"] * counts(s["a"], s["b"])
                    lam = np.sort(np.where(L > 1, x, np.inf).min(2), 1)[:, 1]
                    for j in range(i, i + 25):
                        p = P[j]
                        o[r, j] = stats(*lazy(m, g36, h, {k: (v[:, 19:] if k in ("r", "ang") else v) for k, v in p[0].items()}, p[1][:, 19:], p[2][:, 19:], s["a"], s["b"], lam[j - i], s["c"]), X[j][1])
            R[f"{g}_{rho}"] = o
            print(g, rho, o.mean((0, 1))[:7].round(2), round(time.time() - t0), flush=True)
    np.savez(H / "net.npz", **R)


def gp_job(a):
    g, j = a
    Z = json.load(open(H / "FROZEN.json"))
    t, w = D.measured(g, src(g), j)
    return [stats(*stop(*gp(t, z["a"], z["b"]), z["c"]), w) for z in (Z["gp14"], Z["gp28"])]


def gpreal():
    J = [(g, j) for g in SITES for j in range(100)]
    with ProcessPoolExecutor(4) as ex:
        o = np.array(list(ex.map(gp_job, J, chunksize=5))).reshape(7, 100, 2, 43)
    np.savez(H / "gp.npz", **{f"{g}_{r}": o[i, None, :, k] for i, g in enumerate(SITES) for k, r in enumerate(RHO)})


def ordernet():
    import g44
    N, pack, g36, h = nets()
    s, R, t0 = json.load(open(H / "FROZEN.json"))["net14"], {}, time.time()
    n = counts(s["a"], s["b"])
    for g in SITES:
        o = []
        for d in range(g44.draws(g)):
            S = [x for i, x in enumerate(g44.sets(g, d)) if i % 4 in (0, 2)]
            v = np.zeros((3, len(S), 3))
            for i in range(0, len(S), 32):
                B = []
                for x in S[i:i + 32]:
                    t, m = g44.task(g, *x), len(x[2])
                    q = np.r_[np.arange(19 + m), np.zeros(10 - m, int)]
                    B.append(pack(t | {k: t[k][q] for k in ("r", "a", "V", "dB")}))
                for r, m in enumerate(N):
                    L, W = full(m, g36, h, *stack(B), s["a"], s["b"])
                    for k, x in enumerate(S[i:i + 32]):
                        y = stop(L[k], W[k], n, s["c"], 19 + len(x[2]))
                        v[r, i + k] = (y[0] > 1).mean(), y[1].mean(), y[2].mean()
            o.append(v.reshape(3, -1, 2, 3))
        R[g] = np.stack(o)
        print(g, (100 * R[g][..., 0].mean((0, 1, 2))).round(1), round(time.time() - t0), flush=True)
    np.savez(H / "ordernet.npz", **R)


def order_job(a):
    import g44
    g, d = a
    s, o = json.load(open(H / "FROZEN.json"))["gp14"], []
    for i, x in enumerate(g44.sets(g, d)):
        if i % 4 in (0, 2):
            y = stop(*gp(g44.task(g, *x), s["a"], s["b"]), s["c"])
            o.append([(y[0] > 1).mean(), y[1].mean(), y[2].mean()])
    return np.array(o).reshape(1, -1, 2, 3)


def ordergp():
    import g44
    J = [(g, d) for g in SITES for d in range(g44.draws(g))]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(order_job, J))
    np.savez(H / "ordergp.npz", **{g: np.stack([r for (x, _), r in zip(J, R) if x == g]) for g in SITES})


def score():
    six = lambda f: np.array([*(f(g) for g in SITES[:5]), (f("C1") + f("C2")) / 2])  # noqa: E731
    Z = {k: np.load(H / f"{k}.npz") for k in ("net", "gp")}
    old, V3, Fz = {g: np.load(P2 / f"G51/{g}.npz") for g in "ABE"}, np.load(P2 / "G55/dev_V3.npz"), np.load(P2 / "G55/frozen.npz")
    X = {"NETWORK, sizes for 14": six(lambda g: Z["net"][f"{g}_14"].mean(0)), "network, sizes for 28": six(lambda g: Z["net"][f"{g}_28"].mean(0)),
         "GP-EI, sizes for 14": six(lambda g: Z["gp"][f"{g}_14"][0]), "GP-EI, sizes for 28": six(lambda g: Z["gp"][f"{g}_28"][0]),
         "network, 4 per round": six(lambda g: old[g]["net4"].reshape(100, 3, -1).mean(1) if g in "ABE" else Fz[g][:, 4]), "tuned list": six(lambda g: old[g]["tuned"] if g in "ABE" else Fz[g][:, 3]),
         "trees, common length": six(lambda g: (V3 if g in "ABE" else Fz)[g][:, 2]), "trees, own length": six(lambda g: (V3 if g in "ABE" else Fz)[g][:, 1])}
    L = ["MEASURED, exploratory, used sites A B E F H C, mixed drives, 100 splits. " + json.dumps(json.load(open(H / "FROZEN.json")))]
    for k, v in X.items():
        m = v.mean(1)
        c = lambda r: (m[:, 0] + r * m[:, 1]).mean().round(1)  # noqa: E731
        L.append(f"{k:22s} cost14 {m[:, 5].round(1)} ABE {m[:3, 5].mean():.2f} FHC {m[3:, 5].mean():.2f} all {m[:, 5].mean():.2f} | misses {m[:, 2].round(1)} mean {m[:, 2].mean():.2f} | readings {m[:, 0].mean():.2f} rounds {m[:, 1].mean():.2f} loss {m[:, 3].mean():.2f} | cost 0 28 56 112 224: {[float(c(r)) for r in (0, 28, 56, 112, 224)]}")
    n, l = X["NETWORK, sizes for 14"], X["tuned list"]
    d = n[..., 5].mean(1) - l[..., 5].mean(1)
    mi = n[3:, :, 2].mean(0)
    p1 = d[3:].mean() < 0 and (d[3:] < 0).sum() >= 2 and mi.mean() <= 10 + 2 * mi.std() / 10
    rate = lambda q, i=1: (100 * (n[..., 7:].mean((0, 1)) / q[..., 7:].mean((0, 1)) - 1)).reshape(12, 3)[:, i]  # noqa: E731
    R = rate(l)
    L += [f"cost at 14 minus tuned list by site {d.round(2)}, FHC {d[3:].mean():.2f}, all {d.mean():.2f}; misses FHC {mi.mean():.2f}", f"PRIMARY {'MET' if p1 else 'FAILED'}",
          f"rate against tuned list at 14, 12 cases: {R.round(2)}", f"BEATS THE LIST {'MET' if p1 and d[:3].mean() < 0 and (R > 0).all() else 'FAILED'}"]
    for k in ("GP-EI, sizes for 14", "network, 4 per round", "trees, common length", "trees, own length"):
        e = n[..., 5].mean(1) - X[k][..., 5].mean(1)
        L.append(f"cost at 14 minus {k}: {e.round(2)} mean {e.mean():.2f}; rate higher in {(rate(X[k]) > 0).sum()} of 12, {rate(X[k]).min():.2f} to {rate(X[k]).max():.2f}")
    ix = np.random.default_rng(57).integers(0, 6, (20000, 6))
    L.append(f"sites redrawn, cost minus tuned list: {np.percentile(d[ix].mean(1), [2.5, 97.5]).round(2)}; by training run {[round(float(six(lambda g: Z['net'][f'{g}_14'][r])[..., 5].mean()), 2) for r in range(3)]}")
    for k in ("ordernet", "ordergp"):
        if (H / f"{k}.npz").exists():
            z = np.load(H / f"{k}.npz")
            for a, an in enumerate(("never renewed", "one sweep per drive")):
                v = six(lambda g: z[g][:, :, :, a].mean((0, 1, 2)))
                L.append(f"recorded order, {k[5:]:3s} {an:20s} misses {(100 * v[:, 0]).round(1)} mean {100 * v[:, 0].mean():.1f}, within 12% at {(v[:, 0] <= .12).sum()} of 6 | readings {v[:, 1].mean():.2f} rounds {v[:, 2].mean():.2f}")
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    t0 = time.time()
    {"simnet": simnet, "simgp": simgp, "choose": choose, "net": net, "gp": gpreal, "ordernet": ordernet, "ordergp": ordergp, "score": score}[sys.argv[1]]()
    print(sys.argv[1], round(time.time() - t0), "s")

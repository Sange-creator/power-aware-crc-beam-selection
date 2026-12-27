"""SIMULATED. python3 evaluate.py <dev|test> <splits> <model names, comma> [nc=25] [noise=0] [batch=1] [out=name]
Plays every method on the same splits. Users 0..18 of each split calibrate, the rest test."""
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import data
import kstop
import rivals
from data import K

TMAX = 72
BN, BT = .1, .05  # chosen on the development cities: cut by count for the network and for the tree rival


def nets(name):
    import torch
    from model import DEV, Search
    from train import CK
    o = []
    for f in sorted(CK.glob(f"{name}_[0-9].pt")):
        d = torch.load(f, weights_only=True)
        o.append(Search(blind="blind" in name))
        o[-1].load_state_dict(d)
        o[-1].to(DEV).eval()
    assert o, name
    return o


def play(N, t, S, noise=0., batch=1, T=TMAX, *, observations=None):
    """S: list of (context, users), all with the same number of users. Returns ok, miss chance per split x user x reads."""
    import torch
    from model import DEV, NC
    n, q = len(S), len(S[0][1])
    f = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32, device=DEV)  # noqa: E731
    U = np.stack([u for _, u in S])
    a = np.arcsin(np.clip(t["ul"], -1, 1))
    b = dict(r=f(t["r"][U]), ang=f(a[U]))
    z = {k: np.zeros((n, NC) + ((K,) if k == "cd" else ()), np.float32) for k in ("cr", "cang", "cd", "cpk", "m")}
    for j, (c, _) in enumerate(S):
        m = len(c)
        for k, v in dict(cr=t["r"], cang=a, cd=t["dB"], cpk=t["pk"], m=np.ones(len(a))).items():
            z[k][j, :m] = v[c]
    b |= {k: f(v) for k, v in z.items()}
    D = f(t["dB"][U])
    V = (D + f(t["pk"][U])[..., None])
    if observations is not None:
        if noise or V.shape != observations.shape or not np.isfinite(observations).all():
            raise ValueError("Expected one finite matched reading per split, user and beam, with noise already applied")
        V = f(observations)
    elif noise:
        V = (V + noise * torch.from_numpy(np.random.default_rng(3).normal(size=tuple(V.shape)).astype(np.float32)).to(DEV)).clamp(min=0)
    read = torch.zeros((n, q, K), dtype=torch.bool, device=DEV)
    ok, sc = [], []
    with torch.no_grad():
        for i in range(0, T + 1, batch):
            b["obs"], b["val"] = read.float(), V * read
            out = [m(b) for m in N]
            if i:
                x = torch.where(read, V, -99.).argmax(-1, keepdim=True)
                ok.append(D.gather(2, x)[..., 0] >= -1)
                sc.append(torch.stack([torch.sigmoid(s) for _, s in out]).mean(0))
            y = torch.stack([torch.softmax(torch.where(read, -1e9, z_), -1) for z_, _ in out]).mean(0)
            read.scatter_(2, torch.where(read, -1., y).topk(batch, -1)[1], True)
    full = (D.gather(2, V.argmax(-1, keepdim=True))[..., 0] >= -1).cpu().numpy()
    ok, sc = torch.stack(ok, -1).cpu().numpy(), torch.stack(sc, -1).cpu().numpy().astype(float)
    return ok, sc + 1e-7 * (T - np.arange(sc.shape[-1])), full


def classic(a):
    """Fixed-order rivals and the sequential classical rival on one split."""
    (c, i), kind, cx, q, h, use, noise = a
    import classical as cl
    t = data.load(c, i, kind)
    P = t["P"][q].astype(float)
    M = np.load(cl.H / "prior.npy")
    E = cl.search.climb(P)
    kn = json.load(open(cl.H / f"tuned_kernel_{len(cx)}.json"))["setting"]
    S = dict(Free=np.repeat(cl.FREE[None], len(q), 0), Hybrid=cl.s1.simple(t, cx, q)["Hybrid"], Kernel=cl.score(kn, M, t, cx, q))
    o = {k: [np.mean(v) for v in cl.safe(P, s, E)[:2]] + [np.nan] for k, s in S.items()}
    ok, s = rivals.run(h, rivals.lib(use), t, cx, q, noise=noise)
    m, k, lam = data.stop(ok, s, full=kstop.full_scan(t, q, noise, 0))
    o["SeqBayes"] = [m.mean(), k.mean(), lam]
    ok, F = kstop.run(t, cx, q, noise=noise)
    tree = pickle.load(open(data.H / f"kstop_{use}.pkl", "rb"))
    s, fu = kstop.chance(tree, F), kstop.full_scan(t, q, noise, 0)
    for nm, b in (("KernelStop", BT), ("KernelStop/one length", 1e3)):
        m, k, lam = kstop.cost(ok, s, b, fu, True)
        o[nm] = [m.mean(), k.mean(), lam]
    return o


def main(where, n, names, nc=25, noise=0., batch=1, out=None, nt=150):
    data.require_noiseless(noise)
    t0 = time.time()
    use = "dev" if where == "dev" else "final"
    C = {c: (c,) for c in data.DEV_CITIES} if where == "dev" else data.TEST
    h = json.load(open(data.H / f"tuned_seq_{use}_25.json"))["setting"]
    seed = 280 if where == "dev" else 2800
    R, W = {}, []
    from train import CK  # noqa: F401
    N = {m: nets(m) for m in names}
    with ProcessPoolExecutor(3) as ex:
        jobs = []
        for city, cs in C.items():
            for c, i in data.towers(cs):
                t = data.load(c, i, "gps3")
                SP = [(a[:nc], np.r_[b, d]) for a, b, d in data.splits(t, seed, n, nt)]
                jobs += [((city, c, i), s, ex.submit(classic, ((c, i), "gps3", cx, q, h, use, noise))) for s, (cx, q) in enumerate(SP)]
                for m, net in N.items():
                    for j in range(0, n, 4):
                        for s, (ok, sc, fu) in enumerate(zip(*play(net, t, SP[j:j + 4], noise, batch))):
                            for nm, b in ((m, BN), (m + "/chance only", 0), (m + "/one length", 1e3)):
                                mi, k, lam = kstop.cost(ok, sc, b, fu, True, batch)
                                R.setdefault((city, c, i), {}).setdefault(nm, {})[j + s] = [mi.mean(), k.mean(), lam]
        for key, s, j in jobs:
            for m, v in j.result().items():
                R.setdefault(key, {}).setdefault(m, {})[s] = v
    T = list(R)
    M = list(dict.fromkeys(m for v in R.values() for m in v))
    A = np.array([[[R[k][m][s] for s in range(n)] for m in M] for k in T])  # tower x method x split x (miss, reads, threshold)
    tag = out or f"{where}_{nc}" + (f"_noise{noise}" if noise else "") + (f"_batch{batch}" if batch > 1 else "")
    np.savez_compressed(data.H / f"res_{tag}.npz", A=A, methods=M, towers=[f"{a}|{c}|{i}" for a, c, i in T])
    ct = np.array([k[0] for k in T])
    L = [f"G28 {where}. SIMULATED. {nc} local sweeps + 19, 3 m error, {n} splits, noise {noise} dB, {batch} readings per round. {time.time() - t0:.0f} s"]
    for j, m in enumerate(M):
        x = A[:, j].mean(1)
        cm = [x[ct == c].mean(0) for c in C]
        L.append(f"{m:20s} readings {np.mean([v[1] for v in cm]):5.1f} [" + " ".join(f"{c.replace('g9_', '')[:9]} {v[1]:5.1f}" for c, v in zip(C, cm)) + f"] miss {x[:, 0].mean():.3f} worst tower {x[:, 0].max():.3f}")
    (data.H / f"res_{tag}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if "=" not in x]
    kw = dict(x.split("=") for x in sys.argv[1:] if "=" in x)
    main(a[0], int(a[1]), a[2].split(",") if len(a) > 2 else [], int(kw.get("nc", 25)), float(kw.get("noise", 0)), int(kw.get("batch", 1)), kw.get("out"))

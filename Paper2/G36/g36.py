"""PROTOCOL.md. python3 g36.py tune <64|256> <seconds> | dev | real | score"""
import json
import sys
import time
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
OLD = dict(c=0., w=1., t=1.)


def choose(y, read, batch, h):
    """y: score of every beam (positive). Marks `batch` new beams per user, each chosen with the earlier ones in mind."""
    import torch
    p = torch.where(read, -1., y.clamp(min=1e-20) ** h["t"])
    if not h["c"]:
        return read.scatter(-1, p.topk(batch, -1)[1], True)
    ix = torch.arange(p.shape[-1], device=p.device)
    for _ in range(batch):
        b = p.argmax(-1, keepdim=True)
        read = read.scatter(-1, b, True)
        p = torch.where(read, -1., p * (1 - h["c"] * torch.exp(-.5 * ((ix - b) / h["w"]) ** 2)))
    return read


def search(net, b, D, V, batch, T, h):
    """One network. b: inputs without the readings. Success and miss chance, set x user x round."""
    import torch
    read, ok, sc = torch.zeros_like(D, dtype=torch.bool), [], []
    with torch.no_grad():
        for i in range(0, T + 1, batch):
            z, s, y = net(dict(b, obs=read.float(), val=V * read))
            if i:
                ok.append(D.gather(2, y.argmax(-1, keepdim=True))[..., 0] >= -1)
                sc.append(torch.sigmoid(s))
            read = choose(torch.softmax(torch.where(read, -1e9, z), -1), read, batch, h)
    return torch.stack(ok, -1).cpu().numpy(), torch.stack(sc, -1).cpu().numpy()


def world(K):
    """nets, pack: task -> inputs, D, V"""
    import torch
    if K == 64:
        sys.path[1:1] = [str(P2 / "G33")]
        import data64 as D6
        import net64 as M
        f = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32, device=M.DEV)  # noqa: E731

        def pack(t):
            pk = t["cV"].max(1)
            return dict(r=f(t["r"])[None], ang=f(np.radians(t["a"]))[None], cr=f(t["cr"])[None], cang=f(np.radians(t["ca"]))[None], cd=f(t["cV"] - pk[:, None])[None], cpk=f(pk)[None],
                        m=torch.ones((1, 25), device=M.DEV), noise=torch.zeros(1, device=M.DEV)), f(t["dB"])[None], f(t["V"])[None]
        return [M.nets([f"g33_{k}"])[0] for k in range(3)], pack, D6
    sys.path[1:1] = [str(P2 / d) for d in ("G30", "G28", "G29")]
    import run as g30
    from net import DEV
    f = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32, device=DEV)  # noqa: E731

    def pack(t, cx, q, db, V, s):
        a = np.arcsin(np.clip(t["ul"], -1, 1))
        return dict(r=f(t["r"][q]), ang=f(a[q]), cr=f(t["r"][cx]), cang=f(a[cx]), cd=f(t["dB"][cx]), cpk=f(t["pk"][cx]), m=torch.ones(cx.shape, device=DEV), noise=torch.full((len(q),), float(s), device=DEV)), f(db), f(V)
    return [g30.nets([f"v3_{k}"])[0] for k in range(3)], pack, g30


def tasks(K, pack, M):
    if K == 64:
        Q = [M.raw(n) for n in M.names(False)]
        return [pack(M.task(Q[j % len(Q)], [44, j], nt=40)) for j in np.random.default_rng(4).permutation(len(Q))[:48]]
    import data
    from beambayes import kind, train_towers
    T, o = train_towers(), []
    for x in [T[j] for j in np.random.default_rng(5).permutation(len(T))[:12]]:
        t = data.load(*x, kind(*x))
        c, ca, te = data.splits(t, 80, 1, 60)[0]
        q = np.r_[ca, te]
        for s in (.5, 1.):
            V = np.maximum(t["dB"][q] + t["pk"][q][:, None] + np.random.default_rng(0).normal(0, 1, (len(q), 256)) * s, 0).astype(np.float32)
            o.append(pack(t, c[None], q[None], t["dB"][q][None], V[None], s))
    return o


def rule(K):
    R = [json.loads(x) for x in open(H / f"tune{K}.jsonl")]
    return min(R, key=lambda r: r["score"])["setting"]


def tower(a):
    """../G35/g35.py tower() with the new traces in place of the old network traces."""
    sys.path[1:1] = [str(P2 / d) for d in ("G35", "STRESS_G30", "G30", "G28", "G29", "G31")]
    import g35
    import stress as st
    if not hasattr(st.g30, "_load"):
        st.g30._load = st.g30.load

        def load(m, ci, tw, s, b):
            if m not in st.NET:
                return st.g30._load(m, ci, tw, s, b)
            z = np.load(H / f"trace_dev_{m}_{ci}_{tw}_{s}.npz")
            return z["ok"], z["p"]
        st.g30.load = load
    return g35.tower(a)


def score():
    sys.path[1:1] = [str(P2 / "G35"), str(P2 / "G33")]
    import data64 as D
    import g35
    import run64
    g35.tower, g35.SET = tower, ((.5, 4), (1., 4))
    L = g35.score256("dev") + ["\nMEASURED, exploratory, 64 beams, 4 per round, 25 + 19 local sweeps. Readings (misses). Sites A B E F H C"]
    six = lambda v: np.r_[v[:5], v[5:].mean(0, keepdims=True)]  # noqa: E731
    Q = {"network, joint picks": [], "network, old picks": [], "GP-UCB": []}
    cut = json.load(open(P2 / "G35/cut64.json"))["gp"]
    for g in g35.SITES:
        W = [D.measured(g, tuple(x for x in "ABE" if x != g), s)[1] for s in range(100)]
        z, y = np.load(H / f"trace_real_{g}.npz"), np.load(P2 / f"G35/trace_real_{g}_4.npz")
        one = lambda ok, p, c, w: [(v * w).sum() for v in D.stop(ok, p, c, 4)]  # noqa: E731
        Q["network, joint picks"].append(np.mean([[one(z[f"ok{j}"][r], z[f"p{j}"][r], .05, w) for j, w in enumerate(W)] for r in range(3)], 0))
        Q["network, old picks"].append(run64.result("net", g, 4, 25, [.05], W)[:, 0, :, :3].mean(0))
        Q["GP-UCB"].append(np.array([one(y[f"gp_ok{j}"], y[f"gp_p{j}"], cut, w) for j, w in enumerate(W)]))
    for nm, v in Q.items():
        m = six(np.stack(v)).mean(1)
        L.append(f"{nm:22s} mean {m[:, 1].mean():5.2f}, rounds {m[:, 2].mean():.2f} | " + "  ".join(f"{x[1]:.1f} ({x[0]:.3f})" for x in m))
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    t0, what = time.time(), sys.argv[1]
    if what == "tune":
        K = int(sys.argv[2])
        N, pack, M = world(K)
        S, g, n = tasks(K, pack, M), np.random.default_rng([36, K]), 0
        t0 = time.time()
        with open(H / f"tune{K}.jsonl", "w") as f:
            while n < 2 or time.time() - t0 < float(sys.argv[3]):
                h = OLD if n == 0 else dict(c=float(g.uniform(.3, 1)), w=float(np.exp(g.uniform(np.log(.5), np.log(12 if K == 256 else 6)))), t=float(np.exp(g.uniform(np.log(.4), np.log(2)))))
                v = []
                for x in S:
                    for m in N:
                        ok = search(m, *x, 4, 48, h)[0]
                        v.append(np.where(ok.any(-1), 4 * (ok.argmax(-1) + 1), 48).mean())
                f.write(json.dumps(dict(score=float(np.mean(v)), setting=h)) + "\n")
                f.flush()
                n += 1
        R = [json.loads(x) for x in open(H / f"tune{K}.jsonl")]
        print(K, n, "rules; old rule", round(R[0]["score"], 3), "best", [(round(r["score"], 3), {k: round(v, 2) for k, v in r["setting"].items()}) for r in sorted(R, key=lambda r: r["score"])[:4]])
    if what == "dev":
        N, pack, g30 = world(256)
        for h, tag in ((OLD, None), (rule(256), "dev")):
            for s in (.5, 1.):
                for ci in range(5):
                    for tw in range(3):
                        if tag is None and (ci, tw) != (0, 0):
                            continue
                        x = g30.inputs(ci, tw, s)
                        for k, m in enumerate(N):
                            r = [search(m, *pack(x[0], *[v[j:j + 4] for v in x[1:]], s), 4, 72, h) for j in (0, 4)]
                            ok, p = [np.concatenate(v) for v in zip(*r)]
                            if tag is None:  # the old rule must give the stored traces
                                y = g30.load(f"v3_{k}", ci, tw, s, 4)
                                print("old rule against stored trace", s, k, (ok == y[0]).mean(), np.abs(p - y[1]).max())
                            else:
                                np.savez(H / f"trace_dev_v3_{k}_{ci}_{tw}_{s}.npz", ok=ok, p=p)
        print(round(time.time() - t0), "s")
    if what == "real":
        N, pack, D = world(64)
        for g in ("A", "B", "E", "F", "H", "C1", "C2"):
            o = {}
            for j in range(100):
                x = pack(D.measured(g, tuple(y for y in "ABE" if y != g), j)[0])
                r = [search(m, *x, 4, 48, rule(64)) for m in N]
                o[f"ok{j}"], o[f"p{j}"] = np.stack([v[0][0] for v in r]), np.stack([v[1][0] for v in r])
            np.savez(H / f"trace_real_{g}.npz", **o)
        print(round(time.time() - t0), "s")
    if what == "score":
        score()

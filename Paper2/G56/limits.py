"""PROTOCOL.md part 1. python3 limits.py rank | rounds. A, B, E only."""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / "G55")]
import g55c as M  # noqa: E402
import g51  # noqa: E402

N = 40
G = g51.G


def first(dB, o):
    good = np.take_along_axis(dB, o, 1) >= -1
    return good.argmax(1) + 1


def own(g):
    """Trees that saw other drives of the same site: for each of 4 groups of drives a model fitted on the remaining ones, contexts from there too."""
    t, S = G.site(g), []
    grp = np.random.default_rng(5).permutation(t["d"].max() + 1) % 4
    out = []
    for f in range(4):
        X, Y = [], []
        dr = np.flatnonzero(grp != f)
        for j in range(60):
            z = np.random.default_rng([56, f, j])
            o = z.permutation(dr)
            rows = [z.permutation(np.flatnonzero(t["d"] == k)) for k in o]
            p = [(n, k, i) for k, v in enumerate(rows[:6]) for n, i in enumerate(v)]
            c = np.array([v[2] for v in sorted(p)[:25]])
            q = np.concatenate([v[:4] for v in rows[6:]])
            x = task(g, c, q)
            F, u = M.local(x, np.arange(len(q)))
            # exact position as extra inputs: allows the model to learn the map of this site
            e = np.broadcast_to(np.stack([t["a"][q], t["r"][q]], -1)[:, None], (*F.shape[:2], 2))
            b = np.broadcast_to(np.arange(64)[None, :, None], (*F.shape[:2], 1))
            X.append(np.concatenate([F, e, b], -1).reshape(-1, F.shape[2] + 3)), Y.append((x["dB"] >= -1).ravel())
        out.append(M.tree(np.concatenate(X).astype(np.float32), np.concatenate(Y), 200))
    return grp, out


def task(g, c, q):
    t = G.site(g)
    s = tuple(x for x in "ABE" if x != g)
    R = 10 * np.log10(t["P"])
    return M.D.form(R - R[c].min(), t["r"], (G.aim(t, c, G.slope(s)) - 31.5) * M.D.STEP, c, q)


def site(g):
    t, src = G.site(g), tuple(x for x in "ABE" if x != g)
    k = json.load(open(P2 / "G51/picks.json"))[g]["kernel"]
    m, h = M.pickle.load(open(P2 / f"G55/m_V3_{g}.pkl", "rb")), json.load(open(P2 / f"G55/h_V3_{g}.json"))["setting"]
    grp, mine = own(g)
    A = {n: [] for n in ("tuned list", "trees", "own-site trees")}
    for j in range(N):
        c, ca, te, w = g51.g37.M.split6(g, 1301, j)
        q = np.r_[ca, te]
        x = task(g, c, q)
        F, u, p = M.prepare(m, x)
        e = np.concatenate([F, np.broadcast_to(np.stack([t["a"][q], t["r"][q]], -1)[:, None], (*F.shape[:2], 2)), np.broadcast_to(np.arange(64)[None, :, None], (*F.shape[:2], 1))], -1).astype(np.float32)
        r = np.zeros(p.shape, np.float32)
        for f in range(4):
            i = grp[t["d"][q]] == f
            if i.any():
                r[i] = M.prob(mine[f], e[i])
        for n, o in (("tuned list", g51.order(t, k, src, c, q)), ("trees", M.greedy(p, h["c"], h["w"])), ("own-site trees", M.greedy(r, h["c"], h["w"]))):
            A[n].append((first(x["dB"], o), w))
    L = []
    for n, v in A.items():
        cal = [np.sort(f[:19])[-2] for f, _ in v]
        miss = np.mean([((f[19:] > k) * w).sum() for (f, w), k in zip(v, cal)])
        Fx, Wx = np.concatenate([f[19:] for f, _ in v]), np.concatenate([w for _, w in v]) / len(v)
        ex = next(k for k in range(1, 65) if ((Fx > k) * Wx).sum() <= .1)
        cov = [round(float(((Fx <= k) * Wx).sum()), 3) for k in (1, 2, 4, 8)]
        L.append((g, n, round(float(np.mean(cal)), 2), round(100 * float(miss), 1), ex, cov))
    return L


def rounds():
    import torch
    sys.path[1:1] = [str(P2 / "G36")]
    import g36
    Nn, pack, _ = g36.world(64)
    rule = g36.rule(64)

    def go(net, b, dB, V, a):
        """first round of a beams, later ones of 4"""
        read, ok, sc, n = torch.zeros_like(dB, dtype=torch.bool), [], [], 0
        cnt = []
        with torch.no_grad():
            while True:
                z, s, y = net(dict(b, obs=read.float(), val=V * read))
                if n:
                    ok.append(dB.gather(2, y.argmax(-1, keepdim=True))[0, :, 0] >= -1), sc.append(s[0]), cnt.append(n)
                k = 4 if n else a
                if n + k > 48:
                    break
                read = g36.choose(torch.softmax(torch.where(read, -1e9, z), -1), read, k, rule)
                n += k
        return torch.stack(ok, -1).cpu().numpy(), torch.stack(sc, -1).cpu().numpy().astype(float), np.array(cnt)
    L = ["MEASURED, exploratory. Network, first round size: site: readings, rounds, miss %, cost at 14"]
    for a in (4, 6, 8, 10, 12):
        R = []
        for g in "ABE":
            v = []
            for j in range(N):
                t, w = M.D.measured(g, tuple(x for x in "ABE" if x != g), j)
                q = pack(t)
                for net in Nn[:2]:
                    ok, s, cnt = go(net, *q, a)
                    s = s - .05 * cnt
                    lam = np.sort(np.where(ok[:19], np.inf, s[:19]).min(1))[1]
                    e = s[19:] < lam
                    k = np.where(e.any(1), e.argmax(1), -1)
                    n, r = np.where(k < 0, 64, cnt[k]), np.where(k < 0, len(cnt) + 1, k + 1)
                    miss = np.where(k < 0, False, ~ok[19:][np.arange(len(k)), k])
                    v.append([(n * w).sum(), (r * w).sum(), 100 * (miss * w).sum(), ((n + 14 * r) * w).sum()])
            R.append(np.mean(v, 0))
        L.append(f"first {a:2d}: " + " | ".join(str(x.round(2)) for x in R) + f" | mean {np.mean(R, 0).round(2)}")
        print(L[-1], flush=True)
    (H / "rounds.txt").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "rank":
        with ProcessPoolExecutor(3) as ex:
            L = [x for v in ex.map(site, "ABE") for x in v]
        s = ["MEASURED, exploratory, one common length. site, ranking, length from 19 users, misses %, shortest length with 10% misses, share with a good beam in the first 1 2 4 8"] + [str(x) for x in L]
        for n in ("tuned list", "trees", "own-site trees"):
            y = [x for x in L if x[1] == n]
            s.append(f"mean {n}: 19 users {np.mean([x[2] for x in y]):.2f} ({np.mean([x[3] for x in y]):.1f}%), exact {np.mean([x[4] for x in y]):.2f}")
        (H / "rank.txt").write_text("\n".join(s) + "\n")
        print("\n".join(s))
    else:
        rounds()
    print(sys.argv[1], round(time.time() - t0), "s")

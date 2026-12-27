"""Tuning on SIMULATED training towers. python3 fit.py tune <64|256> <shard> <seconds> | trees <64|256>"""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent


def world(K):
    """prior(task) -> Z, ep, extra ; tuning tasks ; states tasks. A task: dict(V, good, s, args of the prior)."""
    if K == 64:
        sys.path[1:1] = [str(P2 / "G33")]
        import data64 as D
        import rival64 as R
        h, B, _ = R.frozen()
        M = B["M"]

        def prior(t):
            d = np.hypot(t["r"][:, None] - t["cr"][None], np.radians(t["a"][:, None] - t["ca"][None]) * np.minimum(t["r"][:, None], t["cr"][None]))
            w, pk = 1 / (1 + (d / h["lr"]) ** 2), t["cV"].max(1)
            ep = (w * pk).sum(1) / w.sum(1)
            return R.score(h, M, t), ep, (np.sqrt((w * (pk[None] - ep[:, None]) ** 2).sum(1) / w.sum(1)), np.log(d.min(1) + 1))
        pool = lambda: [D.raw(n) for n in D.names(False)]  # noqa: E731
        pack = lambda t: (*prior(t), t["V"], t["dB"] >= -1, 0.)  # noqa: E731

        def tune():
            Q = pool()
            return [pack(D.task(Q[j % len(Q)], [44, j], nt=40)) for j in np.random.default_rng(4).permutation(len(Q))[:48]]

        def states():
            for j, t in enumerate(pool()):
                for r in range(8):
                    yield pack(D.task(t, [46, j, r], nt=60))
        return prior, tune, states
    sys.path[1:1] = [str(P2 / d) for d in ("G30", "G28", "G29", "G31")]
    import data
    import rival
    from beambayes import kind, prepare, train_towers

    def prior(t, c, q):
        Z, ep, sp, near, _, _ = prepare(t, c, q)
        return Z, ep, (sp, np.log(near + 1))

    def pack(t, c, q, s, seed):
        V = np.maximum(t["dB"][q] + t["pk"][q][:, None] + np.random.default_rng(seed).normal(0, 1, (len(q), 256)) * s, 0).astype(np.float32)
        return *prior(t, c, q), V, t["dB"][q] >= -1, s

    def tune():
        T, o = train_towers(), []
        for x in [T[j] for j in np.random.default_rng(5).permutation(len(T))[:12]]:
            t = data.load(*x, kind(*x))
            c, ca, te = data.splits(t, 80, 1, 60)[0]
            o += [pack(t, c, np.r_[ca, te], s, 0) for s in (.5, 1.)]
        return o

    def states():
        for x in data.towers([c for c in data.SN + data.US if c not in data.DEV_CITIES]):
            g = np.random.default_rng([7, x[1], len(x[0])])
            for s in (0., .5, 1., float(g.uniform(0, 1.2))):
                u = data.load(*x)
                xy = u["xy"] + g.normal(0, float(g.choice([2, 3, 4])), u["xy"].shape)
                h2 = np.median((u["xy"][:, 1] / u["ul"]) ** 2 - u["r"] ** 2)
                u["r"] = np.hypot(*xy.T)
                u["ul"] = xy[:, 1] / np.sqrt(u["r"] ** 2 + max(h2, 0))
                c, ca, te = data.splits(u, int(g.integers(1 << 30)), 1, 80)[0]
                yield pack(u, c, np.r_[ca, te], s, int(g.integers(1 << 30)))
    return prior, tune, states


def best(K):
    R = [json.loads(x) for f in H.glob(f"tune{K}_*.jsonl") for x in open(f)]
    return min(R, key=lambda r: r["score"])


if __name__ == "__main__":
    import pub
    t0, K = time.time(), int(sys.argv[2])
    _, tune, states = world(K)
    if sys.argv[1] == "tune":
        k, S, n = int(sys.argv[3]), tune(), 0
        g = np.random.default_rng([35, K, k])
        t0 = time.time()
        with open(H / f"tune{K}_{k}.jsonl", "a") as f:
            while time.time() - t0 < float(sys.argv[4]):
                h = dict(pub.G0) if n == 0 and k == 0 else pub.draw(g)
                if k > 2:
                    R = sorted((json.loads(x) for q in H.glob(f"tune{K}_[0-2].jsonl") for x in open(q)), key=lambda r: r["score"])[:4]
                    h = {a: v * float(np.exp(g.normal(0, .3))) if a != "lo" else v for a, v in R[n % 4]["setting"].items()}
                n += 1
                o = [pub.gp(h, Z, ep, V, good, s, 32 if K == 64 else 48, extra=x)[0] for Z, ep, x, V, good, s in S]
                v = [np.where(a.any(1), a.argmax(1) + 1, 40).mean() if K == 64 else 1 - a[:, 7:].mean() for a in o]
                f.write(json.dumps(dict(score=float(np.mean(v)), setting=h)) + "\n")
                f.flush()
        print(K, k, n, "draws", best(K))
    else:
        from sklearn.ensemble import HistGradientBoostingClassifier as HG
        h, X, Y, T = best(K)["setting"], [], [], 48 if K == 64 else 72
        g = np.random.default_rng(1)
        for Z, ep, x, V, good, s in states():
            ok, F = pub.gp(h, Z, ep, V, good, s, T, extra=x)
            j = np.unique(np.r_[np.arange(10), g.integers(0, T, 14)])
            X.append(F[:, j].reshape(-1, F.shape[2])), Y.append(~ok[:, j].ravel())
        X, Y = np.concatenate(X), np.concatenate(Y)
        m = HG(max_iter=400, learning_rate=.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.).fit(X, Y)
        pickle.dump((h, m), open(H / f"gp{K}.pkl", "wb"))
        print(K, len(X), "states, misses", Y.mean().round(3), "log loss", -np.log(np.where(Y, *m.predict_proba(X).T[::-1])).mean().round(3), round(time.time() - t0), "s", h)

"""SIMULATED development diagnosis: how many reads until a good beam is found (ranking), apart from stopping. python3 diag.py <model,...>"""
import json
import sys
import numpy as np
import data, rivals
import classical as cl
import evaluate as ev

KN = json.load(open(cl.H / "tuned_kernel_25.json"))["setting"]
H_ = json.load(open(data.H / "tuned_seq_dev_25.json"))["setting"]
M = np.load(cl.H / "prior.npy")


def first(ok):
    return np.where(ok[:, -1], (~ok).sum(1) + 1, 256)


def kern(t, c, q):
    """Actual reads (search + climb) at which the kernel search first succeeds, over list lengths."""
    P = t["P"][q].astype(float)
    rk = cl.search.order(cl.score(KN, M, t, c, q))
    E = cl.search.climb(P)
    best, end, ok = cl.search.outcomes(P, rk, E)
    k = np.where(ok, 0, np.arange(1, 257)).max(1) + 1  # last failure + 1
    e = np.minimum(k, 256) - 1
    r = np.arange(len(q))
    lo, hi = np.maximum(0, np.minimum(best[r, e], end[r, e]) - 1), np.minimum(255, np.maximum(best[r, e], end[r, e]) + 1)
    ins = np.array([((rk[u, :k[u]] >= lo[u]) & (rk[u, :k[u]] <= hi[u])).sum() for u in r])
    return k + hi - lo + 1 - ins


if __name__ == "__main__":
    N = {m: ev.nets(m) for m in sys.argv[1].split(",")} if len(sys.argv) > 1 else {}
    L = rivals.lib("dev")
    R = {}
    for c, i in data.towers(data.DEV_CITIES):
        t = data.load(c, i, "gps3")
        SP = [(a, np.r_[b, d]) for a, b, d in data.splits(t, 280, 4, 100)]
        for m, n in N.items():
            ok = ev.play(n, t, SP)[0]
            for o in ok:
                R.setdefault(m, []).append((c, first(o), t["los"][SP[0][1]]))
        for a, q in SP[:2]:
            R.setdefault("Kernel", []).append((c, kern(t, a, q), None))
            R.setdefault("SeqBayes", []).append((c, first(rivals.run(H_, L, t, a, q)[0]), None))
    for m, v in R.items():
        f = lambda g: np.mean([np.mean([g(x) for cc, x, _ in v if cc == c]) for c in data.DEV_CITIES])  # noqa: E731
        print(f"{m:10s} reads until good: median {f(np.median):5.1f}  80% {f(lambda x: np.percentile(x, 80)):5.1f}  90% {f(lambda x: np.percentile(x, 90)):5.1f}  95% {f(lambda x: np.percentile(x, 95)):5.1f} | perfect stopping, best 90% of users {f(lambda x: np.sort(x)[:int(.9 * len(x))].mean()):5.1f} | found within 8/16/32: " + " ".join(f"{f(lambda x: (x <= k).mean()):.2f}" for k in (8, 16, 32)))

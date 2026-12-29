"""PROTOCOL.md 7: ../G55/g55c.py with both training defects repaired. python3 g55r.py fit <V1|V2> <fold> | settings <V1|V2> <fold> | dev <V1|V2>
fold: site left out (A, B, E) or 'all'. MEASURED sites play the same code as the SIMULATED towers."""
import json
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / d) for d in ("G51", "G37", "G33", "G13", "G12")]
import data64 as D  # noqa: E402

DEV = ("A", "B", "E")
K, NCAL, RHO = 64, 19, 14
BEAM = np.arange(K)
# scales of the local average: along and across the line to the tower (m)
SC = ((3, 12), (4.5, 6), (10, 3), (30, 10), (60, 1.5))


def local(t, q):
    """Per-beam inputs of users q (index into t's users) from the 25 context sweeps. users x 64 x features"""
    cr, r = t["cr"], t["r"][q]
    y = t["cV"].argmax(1)
    pc, pq = t["ca"] / D.STEP + 31.5, t["a"][q] / D.STEP + 31.5
    off = np.median(y - pc)
    pc, pq = pc + off, pq + off
    rel = t["cV"] - t["cV"].max(1, keepdims=True)
    Y = np.stack([10 ** (rel / 10), 10 ** (rel / 5), rel >= -1.], -1).astype(np.float32)  # sweep x beam x 3
    n = len(q)
    o = np.clip(BEAM[None, None] - np.round(pq[:, None] - pc[None]).astype(int)[..., None], 0, K - 1)
    Ys = Y[np.arange(len(cr))[None, :, None], o]  # user x sweep x beam x 3, moved with the direction
    da = np.radians(t["a"][q][:, None] - t["ca"][None]) * np.minimum(r[:, None], cr[None])
    dr = r[:, None] - cr[None]
    F = []
    for lr, lt in SC:
        w = (1 + (dr / lr) ** 2 + (da / lt) ** 2) ** -2.
        s = w.sum(1, keepdims=True)
        F.append(np.einsum("qc,cbk->qbk", w / s, Y))
        F.append(np.einsum("qc,qcbk->qbk", w / s, Ys))
        last = s
        if lr == 4.5:
            e, near = w / s, np.sqrt(((dr / lr) ** 2 + (da / lt) ** 2).min(1))
            pk = (e * t["cV"].max(1)[None]).sum(1)
            neff = 1 / (e ** 2).sum(1)
    F = np.concatenate(F, -1)
    m = F[..., 6 + 3:6 + 6].mean(-1)  # moved average at the second scale
    top = F[..., 6:9].mean(-1).argmax(1)
    g = np.stack(np.broadcast_arrays((BEAM[None] - pq[:, None]), BEAM[None] - top[:, None], BEAM[None] - m.argmax(1)[:, None], np.log(r)[:, None], near[:, None], np.log(last[:, 0])[:, None], neff[:, None], np.abs(BEAM - 31.5)[None]), -1)
    u = np.stack([np.log(r), near, np.log(last[:, 0]), neff, pk, np.std(y - pc) * np.ones(n)], -1)
    return np.concatenate([F, g], -1).astype(np.float32), u.astype(np.float32)


def greedy(p, c, w, read=None, n=K):
    """Order of beams: best first, chance of neighbours of a picked beam cut (G36)."""
    s = p.copy() + 1e-9
    if read is not None:
        s[read] = -1
    r, out = np.arange(len(p)), []
    done = np.zeros_like(p, bool) if read is None else read.copy()
    for _ in range(n):
        b = s.argmax(1)
        out.append(b)
        done[r, b] = True
        s = np.where(done, -1, s * (1 - c * np.exp(-.5 * ((BEAM[None] - b[:, None]) / w) ** 2)))
    return np.stack(out, 1)


def prefix(p, order, u):
    """Inputs of the model 'the first k hold no good beam': users x k x features (k = 1..64)"""
    r = np.arange(len(p))[:, None]
    q = p[r, order]
    A = [q, np.cumsum(q, 1), np.cumsum(np.log1p(-np.clip(q, 0, .99)), 1)]
    M = p.max(1, keepdims=True)
    left = p.sum(1, keepdims=True) - np.cumsum(q, 1)
    # largest chance left more than one beam away from every read beam
    far = np.zeros_like(q)
    s = p.copy()
    for k in range(q.shape[1]):
        for d in (-1, 0, 1):
            b = order[:, k] + d
            ok = (b >= 0) & (b < K)
            s[np.flatnonzero(ok), b[ok]] = 0
        far[:, k] = s.max(1)
    P = p / p.sum(1, keepdims=True)
    H_ = -(P * np.log(P + 1e-9)).sum(1, keepdims=True)
    o = [*A, left, far, M * np.ones_like(q), H_ * np.ones_like(q), np.broadcast_to(np.arange(1, q.shape[1] + 1), q.shape)]
    return np.concatenate([np.stack(o, -1), np.repeat(u[:, None], q.shape[1], 1)], -1).astype(np.float32)


def after(p, V, read, u, F):
    """Inputs of the miss model and of the second ranking, once `read` is known."""
    r = np.arange(len(p))
    v = np.where(read, V, -1.)
    b = v.argmax(1)
    best = v[r, b]
    a = np.pad(v, ((0, 0), (1, 1)), constant_values=-1)
    lo, hi = a[r, b], a[r, b + 2]
    v2 = v.copy()
    v2[r, b] = -1
    second = v2.max(1)
    # nearest read beam on each side: distance and drop
    x = np.where(read, BEAM[None], -99)
    below = np.where(x < b[:, None], x, -99).max(1)
    x = np.where(read, BEAM[None], 199)
    above = np.where(x > b[:, None], x, 199).min(1)
    gl, gh = np.minimum(b - below, 20), np.minimum(above - b, 20)
    dl = np.where(below >= 0, best - v[r, np.maximum(below, 0)], -1)
    dh = np.where(above < K, best - v[r, np.minimum(above, K - 1)], -1)
    un = np.where(read, 0, p)
    dist = np.abs(BEAM[None] - b[:, None])
    near = np.where((dist <= 3), un, 0)
    farp = np.where((dist > 3), un, 0)
    f = np.stack([best, best - u[:, 4], best - second, best - lo * (lo >= 0), best - hi * (hi >= 0), lo >= 0, hi >= 0, gl, gh, dl, dh, un.max(1), un.sum(1), near.max(1), near.sum(1), farp.max(1), farp.sum(1), p[r, b], p.max(1), read.sum(1), abs(b - p.argmax(1)), b, (v * read).sum(1) / read.sum(1)], -1)
    g = np.stack(np.broadcast_arrays(p, BEAM[None] - b[:, None], (best - u[:, 4])[:, None], best[:, None], gl[:, None], gh[:, None], dl[:, None], dh[:, None], p[r, b][:, None], (best - second)[:, None], read.sum(1)[:, None]), -1)
    # shape known from the neighbourhood average, relative to what it said at the best read beam
    m = F[..., 6:12]
    g = np.concatenate([g, m, m - m[r, b][:, None]], -1)
    return np.concatenate([f, u], -1).astype(np.float32), g.astype(np.float32), b


def tree(X, y, n=300, leaves=31, w=None, seed=0):
    from sklearn.ensemble import HistGradientBoostingClassifier as G
    return G(max_iter=n, learning_rate=.06, max_leaf_nodes=leaves, min_samples_leaf=60, l2_regularization=1., random_state=seed, early_stopping=False).fit(X, y, sample_weight=w)


prob = lambda m, X: m.predict_proba(X.reshape(-1, X.shape[-1]))[:, 1].reshape(X.shape[:-1]).astype(np.float32)  # noqa: E731


def simtasks(dev, n, nt=60):
    """n draws of the signal at each tower. dev: the 15 development towers."""
    for i, nm in enumerate(D.names(dev)):
        t = D.raw(nm)
        for j in range(n):
            yield D.task(t, [55 + dev, i, j], nt=nt)


def realtasks(sites, n, fold):
    import g37
    for g in sites:
        for j in range(n):
            t, w = D.measured(g, tuple(x for x in DEV if x not in (g, fold)), 1000 + j)  # splits of their own
            yield t


def collect(T):
    o = []
    for i, t in enumerate(T):
        q = np.arange(len(t["r"]))
        if len(q) > 90:
            q = np.sort(np.random.default_rng(i).permutation(q)[:90])
        F, u = local(t, q)
        o.append((F, u, t["dB"][q], t["V"][q]))
    return o


def fit(ver, fold):
    t0 = time.time()
    S = collect(simtasks(False, 5))
    W = [1.] * len(S)
    if ver == "V2":
        src = [g for g in DEV if g != fold]
        R = collect(realtasks(src, 40, fold))
        W += [2 * len(S) / len(R)] * len(R)
        S += R
    n = len(S)
    ns = n - (40 * len(src) if ver == "V2" else 0)
    half = np.r_[np.arange(ns) // 5 % 2, (np.arange(n - ns) // 40) % 2]  # later models see only chances from trees that never saw the task
    if ver == "V1":
        half = np.repeat(np.arange(n // 5) % 2, 5)
    y = [s[2] >= -1 for s in S]
    cat = lambda f, k: np.concatenate([f(i) for i in k])  # noqa: E731

    def rank(k):
        X = cat(lambda i: S[i][0].reshape(-1, S[i][0].shape[-1]), k)
        return tree(X, cat(lambda i: y[i].ravel(), k), 200, w=cat(lambda i: np.full(y[i].size, W[i]), k))
    m = {}
    a = [rank(np.flatnonzero(half == h)) for h in (0, 1)]
    P = [prob(a[1 - half[i]], S[i][0]) for i in range(n)]
    m["rank"] = rank(np.arange(n))
    print("rank", round(time.time() - t0), flush=True)
    g = np.random.default_rng(2)
    X, Y, Z, A, Ay, Aw, B, By, Bw = [], [], [], [], [], [], [], [], []
    for i, (F, u, dB, V) in enumerate(S):
        c, w = g.uniform(.5, 1), g.uniform(.8, 3)
        o = greedy(P[i], c, w)
        r = np.arange(len(o))[:, None]
        X.append(prefix(P[i], o, u).reshape(-1, 8 + u.shape[1]))
        Y.append(~np.maximum.accumulate(y[i][r, o], 1).ravel())
        Z.append(np.full(len(Y[-1]), W[i]))
        for _ in range(2):
            k = g.integers(2, 25, len(o))
            read = np.zeros_like(P[i], bool)
            read[r, o] = np.arange(64)[None] < k[:, None]
            f, h, b = after(P[i], V, read, u, F)
            A.append(f), Ay.append(~y[i][np.arange(len(o)), b]), Aw.append(np.full(len(o), W[i]))
            keep = ~read & Ay[-1][:, None]  # the second batch matters where the first one missed
            B.append(h[keep]), By.append(y[i][keep]), Bw.append(np.full(keep.sum(), W[i]))
    m["prefix"] = tree(np.concatenate(X), np.concatenate(Y), 150, 15, np.concatenate(Z))
    m["miss"] = tree(np.concatenate(A), np.concatenate(Ay), 150, 15, np.concatenate(Aw))
    m["again"] = tree(np.concatenate(B), np.concatenate(By), 150, 31, np.concatenate(Bw))
    pickle.dump(m, open(H / f"m_V3r_{fold}.pkl", "wb"))
    print(ver, fold, n, "tasks", round(time.time() - t0), "s", flush=True)


def logodds(p):
    p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def prepare(m, t):
    F, u = local(t, np.arange(len(t["r"])))
    return F, u, prob(m["rank"], F)


def play(m, t, h, pre=None):
    """All users of one task. Returns per stage: loss (dB below best), score, readings used so far."""
    F, u, p = pre or prepare(m, t)
    n, r = len(p), np.arange(len(p))
    o = greedy(p, h["c"], h["w"])
    q = np.minimum.accumulate(prob(m["prefix"], prefix(p, o, u)), 1)
    k = np.where((q < h["q"]).any(1), (q < h["q"]).argmax(1) + 1, 24)
    k = np.clip(k, h["lo"], h["hi"])
    read = np.zeros((n, K), bool)
    read[r[:, None], o] = np.arange(64)[None] < k[:, None]
    L, S, N = [], [], []
    for stage in range(2):
        f, g, b = after(p, t["V"], read, u, F)
        L.append(-t["dB"][r, b]), S.append(logodds(prob(m["miss"], f))), N.append(read.sum(1))
        if stage == 0:
            p2 = prob(m["again"], g)
            o2 = greedy(p2, h["c2"], h["w"], read, h["k2"])
            read = read.copy()
            read[r[:, None], o2] = True
    return np.stack(L), np.stack(S), np.stack(N), q, o


def policy(L, S, N):
    """Second smallest C_i of 19. loss, readings, rounds of the test users."""
    C = np.sort(np.where(L[:, :NCAL] > 1, S[:, :NCAL], np.inf).min(0))[1]
    go = S[:, NCAL:] < C
    a, b = go[0], ~go[0] & go[1]
    c = ~a & ~b
    x = lambda v, z: np.where(a, v[0, NCAL:], np.where(b, v[1, NCAL:], z))  # noqa: E731
    return x(L, 0), x(N, K).astype(float), np.where(a, 1., np.where(b, 2., 3.))


def oneround(t, q, o):
    """Same models, no return: request-dependent length (chance of an empty prefix below the threshold), and one common length."""
    r = np.arange(len(q))[:, None]
    good = np.maximum.accumulate(t["dB"][r, o] >= -1, 1)
    bad = np.where(good, np.inf, q).min(1)  # lowest score at which a list without a good beam would be used
    lam = np.sort(bad[:NCAL])[1]
    ok = q[NCAL:] < lam
    k = np.where(ok.any(1), ok.argmax(1) + 1, K)
    need = np.where(good.any(1), good.argmax(1) + 1, K)
    kc = np.full(len(k), np.sort(need[:NCAL])[-2])
    out = []
    for v in (k, kc):
        best = np.maximum.accumulate(t["dB"][r, o], 1)[NCAL:]
        out.append((-best[np.arange(len(v)), v - 1], v.astype(float), np.ones(len(v))))
    return out


_W = {}


def _init(ver, fold):
    _W["m"] = pickle.load(open(H / f"m_V3r_{fold}.pkl", "rb"))


def _prep(a):
    i, j = a
    t = D.task(D.raw(D.names(True)[i]), [777, i, j], nt=80)
    return t, prepare(_W["m"], t)


def _try(a):
    h, T = a
    v = []
    for t, pre in T:
        F, u, p = pre
        o = greedy(p, h["c"], h["w"])
        d, n, k = oneround(t, np.minimum.accumulate(prob(_W["m"]["prefix"], prefix(p, o, u)), 1), o)[0]
        v.append(((n + RHO * k).mean(), (d > 1).mean(), n.mean(), k.mean()))
    return np.mean(v, 0)


def _part(a):
    hs, ix = a
    T = [_prep(x) for x in ix]
    return np.array([_try((h, T)) for h in hs])


def settings(ver, fold):
    """SIMULATED development towers only."""
    t0, g = time.time(), np.random.default_rng(55)
    hs = [dict(c=float(g.uniform(.5, 1)), w=float(g.uniform(.8, 2.5)), q=float(np.exp(g.uniform(np.log(.03), np.log(.4)))), lo=int(g.integers(2, 5)), hi=int(g.integers(10, 25)), c2=float(g.uniform(.3, 1)), k2=int(g.integers(3, 11))) for _ in range(24)]
    ix = [(i, j) for i in range(15) for j in range(4)]
    with ProcessPoolExecutor(4, initializer=_init, initargs=(ver, fold)) as ex:
        R = np.sum(list(ex.map(_part, [(hs, ix[k::12]) for k in range(12)])), 0) / 12  # equal parts up to 1 task
    b = int(R[:, 0].argmin())
    json.dump(dict(setting=hs[b], sim=R[b].tolist(), top=[(round(R[i, 0], 2), hs[i]) for i in R[:, 0].argsort()[:5]]), open(H / f"h_V3r_{fold}.json", "w"), indent=1)
    print(ver, fold, "SIMULATED dev: cost14, misses, readings, rounds", R[b].round(3), hs[b], round(time.time() - t0), "s", flush=True)


CASES = [(x, s, a) for x in (.05, .2, .5) for s in (1, 100) for a in (1, 2)]


def stats(d, n, k, w):
    """readings, rounds, miss %, loss, cost 0/14/28, 36 modeled rates: columns of G51"""
    cost = n + np.array([0, 14, 28])[:, None] * k
    rate = [np.maximum(1 - x * cost / 64, 0) @ (w * np.log2(1 + s * 10 ** (-a * d / 10))) for x, s, a in CASES]
    return np.r_[n @ w, k @ w, 100 * ((d > 1) @ w), d @ w, cost @ w, np.ravel(rate)]


def _site(a):
    ver, g, src, js, fold = a
    if "m" not in _W:
        _init(ver, fold)
    h = json.load(open(H / f"h_V3r_{fold}.json"))["setting"]
    o = []
    for j in js:
        t, w = D.measured(g, src, j)
        L, S, N, q, od = play(_W["m"], t, h)
        o.append([stats(*v, w) for v in (policy(L, S, N), *oneround(t, q, od))])
    return np.array(o)


ARMS = ("two rounds if needed", "one round, own length", "one round, common length")


def dev(ver):
    import g37
    R = {}
    for g in DEV:
        with ProcessPoolExecutor(4, initializer=_init, initargs=(ver, g if ver == "V2" else "all")) as ex:
            R[g] = np.concatenate(list(ex.map(_site, [(ver, g, g37.src(g), range(k, 100, 4), g if ver == "V2" else "all") for k in range(4)])))
    np.savez(H / f"dev_V3r.npz", **R)
    lines = [f"MEASURED development sites, exploratory. {ver}. readings, rounds, miss %, loss, cost at 0, 14, 28"]
    Z = {g: np.load(P2 / f"G51/{g}.npz") for g in DEV}
    base = np.mean([Z[g]["tuned"].mean(0) for g in DEV], 0)
    for i, nm in enumerate(ARMS):
        for g in DEV:
            lines.append(f"{g} {nm:26s} {R[g][:, i].mean(0)[:7].round(2)}")
        m = np.mean([R[g][:, i].mean(0) for g in DEV], 0)
        lines.append(f"mean {nm:23s} {m[:7].round(2)} | rate change % against the G51 list at 14: {(100 * (m[7:] / base[7:] - 1)).reshape(12, 3)[:, 1].round(2)}")
    lines.append(f"mean G51 list {base[:7].round(2)}; network {np.mean([Z[g]['net4'].mean(0) for g in DEV], 0)[:7].round(2)}")
    (H / f"dev_V3r.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    t0 = time.time()
    {"fit": fit, "settings": settings, "dev": dev}[sys.argv[1]](*sys.argv[2:])
    print(sys.argv[1:], round(time.time() - t0), "s")

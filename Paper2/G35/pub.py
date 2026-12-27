"""PROTOCOL.md. The two published rivals. gp(): GP-UCB with prior mean and learned stop. phases(): 2PHT&S. numpy only."""
import numpy as np
from scipy.special import log_ndtr, logit

G0 = dict(a=8., l=3., c=4., gam=1., kap=1., jit=.7, lo=0.)


def draw(g):
    lu = lambda a, b: float(np.exp(g.uniform(np.log(a), np.log(b))))  # noqa: E731
    return dict(a=lu(1.5, 25), l=lu(.8, 15), c=lu(.5, 12), gam=lu(.2, 5), kap=lu(.1, 4), jit=lu(.1, 3), lo=float(g.choice([0, -5, -15])))


def gp(h, Z, ep, V, good, s, T, batch=1, extra=None):
    """Z: prior score (user x beam), ep: expected peak in dB over the floor, V: readings. Served beam: highest posterior mean among those read.
    Returns success after each round and features of the learned stop."""
    n, K = V.shape
    r = np.arange(n)
    mu = np.maximum(ep[:, None] + h["gam"] * 10 * np.log10(Z / Z.max(1, keepdims=True)), h["lo"]).astype(np.float32)
    x = np.abs(np.arange(K)[:, None] - np.arange(K)[None]) * np.sqrt(3) / h["l"]
    C = (h["a"] ** 2 * (1 + x) * np.exp(-x) + h["c"] ** 2).astype(np.float32)
    var = np.full((n, K), C[0, 0], np.float32)
    L = np.zeros((n, T, K), np.float32)
    read = np.zeros((n, K), bool)
    nv = s ** 2 + h["jit"] ** 2
    top, since, ok, F = np.full(n, -99.), np.zeros(n), [], []
    for i in range(T):
        if i % batch == 0:
            m0 = mu.copy()  # inside a batch only the variance is updated (GP-BUCB)
        b = np.where(read, -np.inf, m0 + h["kap"] * np.sqrt(var)).argmax(1)
        v = V[r, b]
        sd = np.sqrt(var[r, b] + nv)
        l = (C[b] - np.einsum("nt,ntk->nk", L[r, :i, b], L[:, :i])) / sd[:, None] if i else C[b] / sd[:, None]
        L[:, i] = l
        mu += l * ((v - mu[r, b]) / sd)[:, None]
        var = np.maximum(var - l ** 2, 1e-4)
        read[r, b] = True
        since = np.where(v > top, 0, since + 1)
        top = np.maximum(top, v)
        if (i + 1) % batch:
            continue
        sb = np.where(read, mu, -np.inf).argmax(1)
        z = (mu[r, sb][:, None] + 1 - mu) / np.sqrt(var + var[r, sb][:, None] + np.where(read, 0, h["jit"] ** 2))
        lp = log_ndtr(z)
        lp[r, sb] = 0
        q = -np.expm1(np.where(read, 0, lp).sum(1))
        qa = -np.expm1(lp.sum(1))
        ok.append(good[r, sb])
        c = lambda p: logit(np.clip(p, 1e-6, 1 - 1e-6))  # noqa: E731
        F.append(np.stack([c(q), c(qa), np.full(n, np.log1p(i)), top, since, np.full(n, s), top - ep, mu[r, sb] - top, *(extra if extra is not None else ())], 1))
    return np.stack(ok, 1), np.stack(F, 1).astype(np.float32)


def phases(V, D, pk, good, s, T, batch=1, risk=.05, seed=0, J=7):
    """2PHT&S. V: first reading of each beam; repeats are drawn from D + pk. Returns success, miss chance (1 while in phase I), and whether the published rule has stopped."""
    g = np.random.default_rng(seed)
    n, K = V.shape
    r, sg = np.arange(n), max(s, .02)
    lo = np.arange(0, K, J)
    mid = np.minimum(lo + J // 2, K - 1)
    G = len(mid)
    arm = np.zeros((n, K), bool)
    arm[:, mid] = True
    N, S = np.zeros((n, K)), np.zeros((n, K))
    two, t0 = np.zeros(n, bool), np.zeros(n)
    ok, P, done = [], [], []

    def state():
        m = np.where(arm & (N > 0), S / np.maximum(N, 1), -np.inf)
        A = m.argmax(1)
        NA = N[r, A][:, None]
        with np.errstate(divide="ignore", invalid="ignore"):
            z = (m[r, A][:, None] - m + 1) ** 2 / (2 * sg ** 2 * (1 / np.maximum(NA, 1) + 1 / np.maximum(N, 1)))
        z = np.where(arm & (N > 0), z, np.where(arm, 0., np.inf))
        z[r, A] = np.inf
        return m, A, z
    for i in range(1, T // batch + 1):
        m, A, z = state()
        t = np.maximum(N.sum(1) - t0, 1)
        I = arm.sum(1)
        used = np.zeros((n, K), bool)
        for _ in range(batch):
            c = np.where(arm & ~used, N, np.inf)
            low = c.argmin(1)
            ch = np.where(used, np.inf, z).argmin(1)
            pick = np.where(used[r, A] | (N[r, ch] <= N[r, A]), ch, A)
            b = np.where((c[r, low] == 0) | (c[r, low] <= np.sqrt(t) - I / 2), low, pick)
            v = np.where(N[r, b] == 0, V[r, b], np.maximum(D[r, b] + pk + s * g.standard_normal(n), 0))
            N[r, b] += 1
            S[r, b] += v
            used[r, b] = True
        m, A, z = state()
        t = np.maximum(N.sum(1) - t0, 1)
        Zt = z.min(1)
        stop = Zt >= np.log(t / risk)
        ok.append(good[r, A])
        P.append(np.where(two, np.clip(14 * np.exp(-np.minimum(Zt, 40)), 0, .999), .99999))
        done.append(two & stop)
        for u in np.flatnonzero(~two & stop):  # on to phase II
            k = int(np.where(mid == A[u])[0][0])
            a = [m[u, mid[k + d]] if 0 <= k + d < G else -np.inf for d in (-1, 1)]
            k2 = k + (1 if a[1] >= a[0] else -1)
            arm[u] = False
            for w in (k, k2):
                arm[u, lo[w]:lo[w] + J] = True
            two[u], t0[u] = True, N[u].sum() - N[u, arm[u]].sum()
    return np.stack(ok, 1), np.stack(P, 1), np.stack(done, 1)

"""gp(): incremental posterior equals the direct formula. phases(): sane on easy made-up users."""
import numpy as np
import pub

g = np.random.default_rng(0)
K, n, T = 64, 5, 12
Z, ep, V = g.random((n, K)) + .01, g.uniform(5, 20, n), g.uniform(0, 20, (n, K))
h = dict(pub.G0, lo=-50.)
seen = []
ok, F = pub.gp(h, Z, ep, V, V > 15, .5, T)
x = np.abs(np.arange(K)[:, None] - np.arange(K)) * 3 ** .5 / h["l"]
C = h["a"] ** 2 * (1 + x) * np.exp(-x) + h["c"] ** 2
for u in range(n):
    m0 = np.maximum(ep[u] + 10 * np.log10(Z[u] / Z[u].max()), -50)
    R = []
    for i in range(T):
        if R:
            A = np.linalg.solve(C[np.ix_(R, R)] + (.25 + h["jit"] ** 2) * np.eye(len(R)), C[R])
            m, v = m0 + A.T @ (V[u, R] - m0[R]), C[0, 0] - (C[R] * A).sum(0)
        else:
            m, v = m0, np.full(K, C[0, 0])
        a = m + h["kap"] * np.sqrt(np.maximum(v, 1e-4))
        a[R] = -np.inf
        R.append(int(a.argmax()))
    A = np.linalg.solve(C[np.ix_(R, R)] + (.25 + h["jit"] ** 2) * np.eye(T), C[R])
    m = m0 + A.T @ (V[u, R] - m0[R])
    s = R[int(m[R].argmax())]
    assert ok[u, -1] == (V[u, s] > 15) and abs(F[u, -1, 7] - (m[s] - V[u, R].max())) < 1e-2, u
D = -np.abs(np.arange(256)[None] - g.integers(5, 250, 200)[:, None]).clip(0, 20).astype(float)
for s in (0., 1.):
    pk = np.full(200, 25.)
    V = D + 25 + s * g.standard_normal(D.shape)
    ok, P, done = pub.phases(V, D, pk, D >= -1, s, 144)
    k = np.where(done.any(1), done.argmax(1), 143)
    print("2PHT&S, noise", s, "stopped", done.any(1).mean(), "readings", (k + 1).mean(), "misses", (~ok[np.arange(200), k]).mean())
print("ok")

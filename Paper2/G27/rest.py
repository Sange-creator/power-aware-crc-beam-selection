"""MEASURED. PROTOCOL.md (b) and (c), and the intervals of (a). python3 rest.py link | learned | intervals"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G22"))
import lag as K  # noqa: E402

G, Q, B, A, SITE, OF = K.G, K.Q, 64, K.A, K.SITE, K.OF
split6 = Q.R.split6
xy = lambda t, i: np.stack([t["r"][i] * np.cos(np.radians(t["a"][i])), t["r"][i] * np.sin(np.radians(t["a"][i]))], 1)  # noqa: E731
SNR, SHARE = (1., 100.), (.05, .2, .5)
_P = {}


def served(g):
    """Served power over the best one for the 925 searches."""
    if g not in _P:
        import e8
        P = G.site(g)["P"]
        _P[g] = np.array([p / P.max(1) for _, p, _ in e8.searches(P)])
    return _P[g]


def cal(bad):
    return Q.quant(np.where(bad, np.arange(1, B + 1), 0).max(1) + 1)


def rounds(p, order, k):
    seen, n = set(order[:k]), 1
    b = max(order[:k], key=lambda j: p[j])
    while True:
        near = [j for j in (b - 1, b + 1) if 0 <= j < B]
        n += any(j not in seen for j in near)
        seen.update(near)
        c = max(near, key=lambda j: p[j])
        if p[c] <= p[b]:
            return n, p[b], len(seen)
        b = c


def link(a):
    """Weighted samples of (gain, readings, rounds) for Lookup, chosen fixed and full scan."""
    g, s = a
    t = G.site(g)
    c, ca, te, w = split6(g, 1301, s)
    rk = G.ranking(G.other("Lookup", Q.C.dev(g), t, c, np.r_[ca, te]), 4)
    u = cal(K.X.walk(t["P"][ca], t["E"][ca], rk[:19], t["P"][ca])[0])
    L = np.array([rounds(t["P"][i], list(r), min(u, B)) for i, r in zip(te, rk[19:])])
    p, (m, r, _) = Q.path(g, c), Q.fixed(g)
    n = Q.quant(np.where(np.array([m[k, ca] if k >= 0 else np.ones(19, bool) for k in p]), np.arange(1, B)[:, None], 0).max(0) + 1)
    top = t["P"][te].max(1)
    F = np.stack([np.ones(len(te)), np.full(len(te), B)], 1) if n >= B else np.stack([served(g)[p[n - 1], te], r[p[n - 1], te]], 1)
    out = []
    for gain, read in ((L[:, 1] / top, L[:, 2]), (F[:, 0], F[:, 1]), (np.ones(len(te)), np.full(len(te), B))):
        loss = -10 * np.log10(gain)
        o = [(w * loss).sum(), (w * read).sum(), (w * (gain < 10 ** -.1)).sum()]
        o += [(w * (1 - x * read / B) * np.log2(1 + q * gain)).sum() for q in SNR for x in SHARE]
        out.append(o)
    i = np.argsort(-10 * np.log10(L[:, 1] / top))
    j = np.argsort(-10 * np.log10(F[:, 0]))
    q95 = [-10 * np.log10((L[:, 1] / top)[i][np.searchsorted(np.cumsum(w[i]), .95)]), -10 * np.log10(F[:, 0][j][np.searchsorted(np.cumsum(w[j]), .95)])]
    return np.r_[np.ravel(out), q95, (w * L[:, 0]).sum()]


def network(X, y, Xq):
    """Batch of networks, one per split. X: S x 25 x 2, y: S x 25, Xq: list of query positions."""
    import torch
    torch.manual_seed(27)
    S, lay = len(X), [2, 256, 256, 256, B]
    lo, hi = X.min(1, keepdims=True), X.max(1, keepdims=True)
    f = lambda v, i=slice(None): torch.tensor((v - lo[i]) / (hi - lo)[i], dtype=torch.float32)  # noqa: E731
    W = [torch.empty(S, a, b).uniform_(-a ** -.5, a ** -.5).requires_grad_() for a, b in zip(lay, lay[1:])]
    b = [torch.empty(S, 1, n).uniform_(-a ** -.5, a ** -.5).requires_grad_() for a, n in zip(lay, lay[1:])]  # as torch.nn.Linear
    op = torch.optim.Adam(W + b, 1e-2)
    sc = torch.optim.lr_scheduler.MultiStepLR(op, [200, 400], .2)
    x, y = f(X), torch.tensor(y)

    def run(h, i=slice(None)):
        for k in range(4):
            h = torch.bmm(h, W[k][i]) + b[k][i]
            if k < 3:
                h = h.relu()
        return h
    for _ in range(600):
        op.zero_grad()
        loss = torch.nn.functional.cross_entropy(run(x).flatten(0, 1), y.flatten(), reduction="none").reshape(S, -1).mean(1).sum()
        loss.backward()
        op.step(), sc.step()
    with torch.no_grad():
        return [run(f(v[None], slice(i, i + 1)), slice(i, i + 1))[0].numpy() for i, v in enumerate(Xq)], float(loss) / S


def learned():
    N, L, T = ["KNN, list", "KNN, grid and climb", "Network, list", "Network, grid and climb"], ["MEASURED, 100 splits, lag removed. Rivals after Morais et al., same 25 + 19 sweeps"], []
    old = np.load(H.parent / "G22/results.npz")
    Z = {}
    for g in OF:
        t, S = G.site(g), [split6(g, 1301, s) for s in range(100)]
        net, loss = network(np.stack([xy(t, c) for c, *_ in S]), np.stack([t["y"][c] for c, *_ in S]), [xy(t, np.r_[ca, te]) for _, ca, te, _ in S])
        out = np.zeros((100, 4, 2))
        for s, (c, ca, te, w) in enumerate(S):
            q = np.r_[ca, te]
            d = np.hypot(*np.moveaxis(xy(t, q)[:, None] - xy(t, c)[None], 2, 0))
            near = np.argsort(d, 1)[:, :5]
            vote = np.stack([np.bincount(t["y"][c][n], minlength=B) for n in near]) + 1e-3 * (10 ** (t["dB"][c] / 10))[near].mean(1)  # ties and beams without a vote: mean power of the five
            for k, f in enumerate((vote, net[s])):
                for j, st in enumerate((1, 4)):
                    x, y = G.safe(t["P"][q], t["E"][q], G.ranking(f, st), bool(j))
                    out[s, 2 * k + j] = (x * w).sum(), (y * w).sum()
        Z[g] = out
        print(g, "training loss %.3f" % loss, out.mean(0).round(3).tolist(), flush=True)
    for s, v in SITE.items():
        m = np.mean([Z[t].mean(0) for t in v], 0)
        T.append(m)
        L.append(f"   {s}: " + ", ".join(f"{n} {m[i, 1]:.1f} ({100 * m[i, 0]:.1f}%)" for i, n in enumerate(N)))
    m, look = np.mean(T, 0), np.mean([np.mean([old[f"split_{t}"].mean(0) for t in v], 0) for v in SITE.values()], 0)
    L.append("mean: " + ", ".join(f"{n} {m[i, 1]:.2f} ({100 * m[i, 0]:.1f}%)" for i, n in enumerate(N)) + f"; Lookup {look[6, 1]:.2f}, chosen fixed {look[3, 1]:.2f} (same 100 splits)")
    np.savez_compressed(H / "learned.npz", **Z)
    (H / "learned.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def links():
    Z, L = {}, ["MEASURED powers, rate from a model. 100 splits, lag removed"]
    old = np.load(H.parent / "G22/results.npz")
    with ProcessPoolExecutor(4) as ex:
        for g in OF:
            Z[g] = np.array(list(ex.map(link, [(g, s) for s in range(100)], chunksize=5)))
            assert np.allclose(Z[g][:, [1, 10]], old[f"split_{g}"][:, [6, 3], 1]) and np.allclose(Z[g][:, [2, 11]], old[f"split_{g}"][:, [6, 3], 0]), g
    M = np.array([np.mean([Z[t].mean(0) for t in v], 0) for v in SITE.values()])
    for s, m in list(zip(SITE, M)) + [("mean", M.mean(0))]:
        L.append(f"   {s}: mean loss {m[0]:.2f} dB (chosen fixed {m[9]:.2f}), 95% point {m[27]:.2f} ({m[28]:.2f}), rounds {m[29]:.2f}; rate against full scan / chosen fixed: "
                 + "; ".join(f"SNR {10 * np.log10(q):.0f} dB, share {x:.0%}: {m[3 + 3 * i + j] / m[21 + 3 * i + j] - 1:+.1%} / {m[3 + 3 * i + j] / m[12 + 3 * i + j] - 1:+.1%}" for i, q in enumerate(SNR) for j, x in enumerate(SHARE)))
    np.savez_compressed(H / "link.npz", **Z)
    (H / "link.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def intervals():
    from scipy.stats import t as student
    J, F = np.load(H / "jack.npz"), np.load(H.parent / "G25/more.npz")
    L, n, V, E = ["MEASURED. Saving of Lookup against the chosen fixed search, 95% interval from a grouped jackknife over drives"], 0, [], []
    for s, v in SITE.items():
        num, den = (np.mean([F[f"split_{t}"][:, k, 1].mean() for t in v]) for k in (6, 3))
        var = 0
        for t in v:
            a = np.array([J[f"{t}~{k}"].mean(0)[[2, 0], 1] for k in range(10)])  # Lookup, chosen fixed
            f = np.array([F[f"split_{t}"][:, k, 1].mean() for k in (6, 3)])
            th = np.log((num * len(v) - f[0] + a[:, 0]) / (den * len(v) - f[1] + a[:, 1]))
            var += .9 * ((th - th.mean()) ** 2).sum()
        e, q = np.log(num / den), student.ppf(.975, 9 * len(v))
        lo, hi = 1 - np.exp(e + q * var ** .5), 1 - np.exp(e - q * var ** .5)
        n += lo > 0
        V.append(e), E.append(var)
        L.append(f"   {s}: {1 - np.exp(e):.1%} [{lo:.1%}, {hi:.1%}]")
    e, se = np.mean(V), np.sum(E) ** .5 / 6
    L.append(f"interval above zero at {n} of 6; geometric mean saving over the six sites {1 - np.exp(e):.1%} [{1 - np.exp(e + 1.96 * se):.1%}, {1 - np.exp(e - 1.96 * se):.1%}]; sites as the random unit (t, 5 df): [{1 - np.exp(e + 2.571 * np.std(V, ddof=1) / 6 ** .5):.1%}, {1 - np.exp(e - 2.571 * np.std(V, ddof=1) / 6 ** .5):.1%}]")
    (H / "intervals.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"link": links, "learned": learned, "intervals": intervals}[sys.argv[1]]()

"""E16: 90% beam lists, named-beam and power-aware, against the model-free floor. MEASURED. Rules: PROTOCOL.md.
  python3 BM/E16/e16.py --dev | --frozen"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E11"))
import retest as rt  # noqa: E402
import stage2 as s2  # noqa: E402

A, REP, TINY = .1, 20, 1e-9
GRID = [(k, w) for k in (15, 30, 60, 120) for w in (.5, 1.5, 5)]  # neighbours, distance scale (m)
KNN = ("N-topK", "N-LAC", "N-APS", "P-topK", "P-named", "P-marg", "P-skip1", "P-skip2", "P-skip3", "P-cover")
MLP = ("N-topK/net", "N-LAC/net", "N-APS/net", "P-marg/net")


def near(xt, q, k, w):
    d, j = cKDTree(xt).query(q, min(k, len(xt)))
    v = np.exp(-d / w) + 1e-6
    return j, v / v.sum(1, keepdims=True)


def cover(good, j, v):
    """Greedy cover. Returns order (n x 64) and the covered share BEFORE each pick."""
    G, n = good[j].astype(np.float32), len(j)  # n x k x 64
    marg = np.einsum("nk,nkb->nb", v, G)
    left, order, before = v.copy(), np.zeros((n, 64), int), np.zeros((n, 64))
    used, r = np.zeros((n, 64), bool), np.arange(n)
    for t in range(64):
        before[:, t] = 1 - left.sum(1)
        gain = np.einsum("nk,nkb->nb", left, G) + 1e-4 * marg
        gain[used] = -1
        b = gain.argmax(1)
        order[:, t], used[r, b] = b, True
        left = left * (1 - G[r, :, b])
    return order, before


def skip(p, z):
    """Simple rival: take beams by P(best), but leave those within z of a listed beam until no others remain."""
    n, r = len(p), np.arange(len(p))
    order, near_, used = np.zeros((n, 64), int), np.zeros((n, 64), bool), np.zeros((n, 64), bool)
    for t in range(64):
        b = (p - 2 * near_ - 9 * used).argmax(1)
        order[:, t], used[r, b] = b, True
        near_ |= np.abs(np.arange(64) - b[:, None]) <= z
    s = np.take_along_axis(p, order, 1)
    return order, np.cumsum(s, 1) - s


def ordered(p):
    o = np.argsort(-p, 1, kind="stable")
    s = np.take_along_axis(p, o, 1)
    return o, s


def lists(kind, o, key, hit, ca, te):
    """A beam at rank t is listed if key[t] <= threshold; key is non-decreasing in t. Conformal threshold = quantile of
    the key at the first rank that meets the goal. Rank 0 is always listed for goal P."""
    first = np.take_along_axis(hit, o, 1).argmax(1)
    if kind == "P":
        key = key.copy()
        key[:, 0] = -np.inf
    sc = key[np.arange(len(o)), first]
    n = len(ca)
    q = np.sort(sc[ca])[min(int(np.ceil((1 - A) * (n + 1))), n) - 1]
    return (key[te] <= q + TINY).sum(1), sc[te] <= q + TINY


def net(xy, y, good, tr, q, seed):
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    m, s = xy[tr].mean(0), xy[tr].std(0)
    f = lambda x: torch.tensor(np.concatenate([(x - m) / s] + [g((x - m) / s * 2 ** e) for e in range(4) for g in (np.sin, np.cos)], 1), dtype=torch.float32)  # noqa: E731
    X, Y, G = f(xy[tr]), torch.tensor(y[tr]), torch.tensor(good[tr], dtype=torch.float32)
    M = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 128), torch.nn.ReLU(), torch.nn.Dropout(.1), torch.nn.Linear(128, 128), torch.nn.ReLU(), torch.nn.Linear(128, 128))
    op = torch.optim.AdamW(M.parameters(), 3e-3, weight_decay=1e-2)
    for _ in range(400):
        b = torch.randint(len(X), (256,))
        h = M(X[b])
        loss = torch.nn.functional.cross_entropy(h[:, :64], Y[b]) + torch.nn.functional.binary_cross_entropy_with_logits(h[:, 64:], G[b]) * 4
        op.zero_grad()
        loss.backward()
        op.step()
    M.eval()
    with torch.no_grad():
        h = M(f(xy[q]))
    return h[:, :64].softmax(1).numpy().astype(float), h[:, 64:].sigmoid().numpy().astype(float)


def seven(p, q, hitN, hitP, ca, te, sfx=""):
    """Methods that need only P(best) = p and P(within 1 dB) = q."""
    o, s = ordered(p)
    rank, cum = np.tile(np.arange(64.), (len(o), 1)), np.cumsum(s, 1) - s
    oq, sq = ordered(q)
    r = {"N-topK": ("N", o, rank, hitN), "N-LAC": ("N", o, -s, hitN), "N-APS": ("N", o, cum, hitN),
         "P-topK": ("P", o, rank, hitP), "P-named": ("P", o, cum, hitP), "P-marg": ("P", oq, -sq, hitP)}
    return {k + sfx: lists(*a, ca, te) for k, a in r.items()}


def run(a):
    s, cfg = a
    xy, P, seq = s2.load(s)
    y, good = P.argmax(1), P >= P.max(1, keepdims=True) * 10 ** -.1
    hitN = np.arange(64) == y[:, None]
    ids, res = np.unique(seq), {}
    c = np.searchsorted(ids, seq)
    for rep in range(REP):
        u = np.random.default_rng(rep).permutation(len(ids)) / len(ids)
        tr, ev = np.flatnonzero(u[c] < .5), np.flatnonzero(u[c] >= .5)
        ca, te = np.flatnonzero(u[c[ev]] < .75), np.flatnonzero(u[c[ev]] >= .75)
        out = {}
        for g in GRID if cfg is None else sorted({tuple(x) for x in cfg.values()}):
            j, v = near(xy[tr], xy[ev], *g)
            p = np.zeros((len(ev), 64))
            np.add.at(p, (np.repeat(np.arange(len(ev)), j.shape[1]), y[tr][j].ravel()), v.ravel())
            q = np.einsum("nk,nkb->nb", v, good[tr][j])
            m = seven(p + 1e-3 * q, q, hitN[ev], good[ev], ca, te)
            o, b = cover(good[tr], j, v)
            m["P-cover"] = lists("P", o, b, good[ev], ca, te)
            for z in (1, 2, 3):
                m[f"P-skip{z}"] = lists("P", *skip(p + 1e-3 * q, z), good[ev], ca, te)
            for k, z in m.items():
                if cfg is None or tuple(cfg[k]) == g:
                    out[k, g] = z
        m = seven(*net(xy, y, good, tr, ev, rep), hitN[ev], good[ev], ca, te, "/net")
        out.update({(k, None): m[k] for k in MLP})
        for k, (n, h) in out.items():
            res.setdefault(k, []).append((c[ev][te], n, h))
    D = {}
    for k, v in res.items():
        d, n, h = (np.concatenate([x[i] for x in v]) for i in range(3))
        D[k] = np.stack([np.bincount(d, w, len(ids)) for w in (np.ones(len(d)), n, h)], 1)  # per drive: count, size, hits
    nb = rt.neighbours(xy, seq, .25)
    R = s2.two_sided(*s2.pair_table(lambda i, k: y[k] == y[i], nb, seq))
    return s, D, [rt.size_floor(R[i], 2, A) for i in (0, 2, 1)]


def self_check():
    rng = np.random.default_rng(0)
    good = np.zeros((6, 64), bool)
    good[:4, 10:13], good[4:, 40] = True, True
    o, b = cover(good, np.arange(6)[None], np.full((1, 6), 1 / 6))
    assert o[0, 0] in (10, 11, 12) and o[0, 1] == 40 and abs(b[0, 1] - 4 / 6) < 1e-6 and abs(b[0, 2] - 1) < 1e-6
    p = rng.dirichlet(np.full(64, .1), 4000)  # exchangeable data: every rule must cover about 90%
    y = np.array([rng.choice(64, p=x) for x in p])
    h = np.arange(64) == y[:, None]
    for k, (n, z) in seven(p, p, h, h, np.arange(2000), np.arange(2000, 4000)).items():
        assert .87 < z.mean() < .94 or k.startswith("P"), (k, z.mean())


def main(mode):
    self_check()
    cfg = None if mode == "dev" else json.loads((HERE / "frozen.json").read_text())
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(run, [(s, cfg) for s in (s2.DEV if mode == "dev" else s2.FROZEN)]))
    size = lambda D, k: D[k][:, 1].sum() / D[k][:, 0].sum()  # noqa: E731
    if mode == "dev":
        cfg = {k: min(GRID, key=lambda g: np.mean([size(D, (k, g)) / min(size(D, (k, h)) for h in GRID) for _, D, _ in out])) for k in KNN}
        (HERE / "frozen.json").write_text(json.dumps(cfg) + "\n")
    keys = [(k, tuple(cfg[k])) for k in KNN] + [(k, None) for k in MLP]
    L, F = [f"E16 {mode}. MEASURED. Mean list size (coverage), 90% target. Config {cfg}"], []
    for s, D, fl in out:
        L.append(f"scenario {s}: floor for named-beam lists {fl[0]:.2f} [{fl[1]:.2f},{fl[2]:.2f}]")
        L.append("   " + "  ".join(f"{k} {size(D, (k, g)):.2f} ({D[k, g][:, 2].sum() / D[k, g][:, 0].sum():.3f})" for k, g in keys))
        our = D["P-cover", tuple(cfg["P-cover"])]
        rest = min((x for x in keys if x[0][0] == "P" and x[0] != "P-cover"), key=lambda x: size(D, x))
        w = np.random.default_rng(0).multinomial(len(our), np.full(len(our), 1 / len(our)), 2000)
        rat = lambda X: (w @ X[:, 1]) / (w @ X[:, 0])  # noqa: E731
        d = np.percentile(1 - rat(our) / rat(D[rest]), [2.5, 97.5])
        sv, sz, cv = 1 - size(D, ("P-cover", tuple(cfg["P-cover"]))) / size(D, rest), our[:, 1].sum() / our[:, 0].sum(), our[:, 2].sum() / our[:, 0].sum()
        L.append(f"   P-cover against {rest[0]}: {sv:+.1%} shorter [{d[0]:+.1%},{d[1]:+.1%}]; below the floor: {sz < fl[0]}")
        F.append((all(size(D, x) >= fl[1] or D[x][:, 2].sum() / D[x][:, 0].sum() < .9 for x in keys if x[0][0] == "N"), sz < fl[0], sv >= .05, d[0] > 0, cv >= .87))
    F = np.array(F).sum(0)
    L.append(f"F1 floor respected {F[0]}/{len(out)}; F2 below floor {F[1]}; F3 at least 5% shorter {F[2]}, interval above zero {F[3]}; F4 coverage {F[4]}")
    (HERE / f"{mode}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1][2:])

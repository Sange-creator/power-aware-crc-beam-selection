"""E16 attacks B1-B4 (CHECKS.md). MEASURED, exploratory. Run: python3 BM/E16/attacks.py"""
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from e16 import A, HERE, REP, TINY, cover, near, ordered, rt, s2, skip

C = {k: tuple(v) for k, v in json.loads((HERE / "frozen.json").read_text()).items()}


def one(s, start=None):
    xy, P, seq = s2.load(s)
    if start is not None:  # 16 beams: kept ones first, the rest made negligible
        P = np.c_[P[:, start::4], np.full((len(P), 48), P.min() * 1e-9)]
    db = 10 * np.log10(P / P.max(1, keepdims=True))
    y, good = P.argmax(1), db >= -1
    ids = np.unique(seq)
    c = np.searchsorted(ids, seq)
    T, d = s2.pair_table(lambda i, k: y[k] == y[i], rt.neighbours(xy, seq, .25), seq)
    anchor = np.isfinite(T).any(1)
    acc, late, cut = {k: np.zeros((len(ids), 4)) for k in ("N-APS", "P-named", "P-skip1")}, [], []
    for rep in range(REP):
        u = np.random.default_rng(rep).permutation(len(ids)) / len(ids)
        tr, ev = np.flatnonzero(u[c] < .5), np.flatnonzero(u[c] >= .5)
        ca, te = u[c[ev]] < .75, (u[c[ev]] >= .75) & anchor[ev]
        keys = {}
        for k in acc:
            j, v = near(xy[tr], xy[ev], *C[k])
            p = np.zeros((len(ev), 64))
            np.add.at(p, (np.repeat(np.arange(len(ev)), j.shape[1]), y[tr][j].ravel()), v.ravel())
            p += 1e-3 * np.einsum("nk,nkb->nb", v, good[tr][j])
            if k == "P-skip1":
                o, key = skip(p, 1)
            else:
                o, z = ordered(p)
                key = np.cumsum(z, 1) - z
            hit = good[ev] if k[0] == "P" else np.arange(64) == y[ev][:, None]
            if k[0] == "P":
                key[:, 0] = -np.inf
            f = np.take_along_axis(hit, o, 1).argmax(1)
            sc = key[np.arange(len(ev)), f]
            m = ca.sum()
            q = np.sort(sc[ca])[min(int(np.ceil((1 - A) * (m + 1))), m) - 1]
            on = key <= q + TINY
            loss = -np.where(on, np.take_along_axis(db[ev], o, 1), -np.inf).max(1)
            loss = np.where(np.isfinite(loss), loss, -db[ev][np.arange(len(ev)), o[:, 0]])
            X = np.stack([np.ones(len(ev)), on.sum(1), sc <= q + TINY, loss], 1)
            for i in range(4):
                acc[k][:, i] += np.bincount(c[ev][te], X[te, i], len(ids))
            keys[k] = key, sc, on[te].sum(1).mean() if te.any() else 0
        if te.any():
            key, sc, _ = keys["N-APS"]
            t = np.sort(key[te].ravel())
            t = t[min(int(round(keys["P-named"][2] * te.sum())), len(t)) - 1]
            cut.append(((sc[te] <= t).mean(), te.sum()))
        j, v = near(xy[tr], xy[ev], *C["P-cover"])
        o, b = cover(good[tr], j, v)
        f = np.take_along_axis(good[ev], o, 1).argmax(1)
        late.append((b[np.arange(len(ev)), f] > 1 - 1e-4).mean())
    w = np.vstack([np.ones(len(ids)), np.random.default_rng(0).multinomial(len(ids), np.full(len(ids), 1 / len(ids)), 2000)]).astype(float)
    ok, Z = np.isfinite(T), np.nan_to_num(T)
    n = ok.astype(float) @ w.T
    a = w.T[d] * (n > 0)
    R = (a * np.divide(Z @ w.T, n, out=np.zeros_like(n), where=n > 0)).sum(0) / a.sum(0)
    L, F = [f"scenario {s}"], {}
    for k, X in acc.items():
        m = (w @ X)[:, 1:] / (w @ X)[:, :1]
        r = m[:, 0] / (m[:, 1] ** 2 / R)
        lo, hi = np.percentile(r[1:], [2.5, 97.5])
        F[k] = hi < 1, m[0, 0]
        L.append(f"  {k:8s} size {m[0, 0]:5.2f}  coverage {m[0, 1]:.3f}  loss {m[0, 2]:.2f} dB  size / floor for named-beam lists {r[0]:.2f} [{lo:.2f},{hi:.2f}]{'  BELOW' if hi < 1 else ''}")
    cut = np.array(cut)
    L.append(f"  B3 named-beam list cut to P-named's length contains the named beam {np.average(cut[:, 0], weights=cut[:, 1]):.3f}; B4 first good beam after all neighbours covered {np.mean(late):.3f}")
    return L, F


if __name__ == "__main__":
    sc = s2.DEV + s2.FROZEN
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(one, sc))
    L = ["E16 attacks. MEASURED, exploratory."] + [x for l, _ in out for x in l]
    for k in ("P-named", "P-skip1"):
        r = [f["N-APS"][1] / f[k][1] for _, f in out]
        L.append(f"{k}: below the fair floor in {sum(f[k][0] for _, f in out)}/11; N-APS is {min(r):.1f} to {max(r):.1f} times longer (median {np.median(r):.1f})")
    (HERE / "checks.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

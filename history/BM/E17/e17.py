"""E17: robustness of the floor comparison (PROTOCOL.md). MEASURED, post hoc. Run: python3 BM/E17/e17.py"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E16"))
from e16 import REP, TINY, near, ordered, rt, s2, skip  # noqa: E402

C = {k: tuple(v) for k, v in json.loads((HERE.parent / "E16/frozen.json").read_text()).items()}
M = ("N-APS", "P-named", "P-skip1")
SET = [("base", .25, .1, 1), ("r=0.1", .1, .1, 1), ("r=0.5", .5, .1, 1), ("miss=0.05", .25, .05, 1), ("miss=0.2", .25, .2, 1),
       ("tol=0.5", .25, .1, .5), ("tol=2", .25, .1, 2)]


def one(s):
    xy, P, seq = s2.load(s)
    db = 10 * np.log10(P / P.max(1, keepdims=True))
    y, ids = P.argmax(1), np.unique(seq)
    c = np.searchsorted(ids, seq)
    T = {r: s2.pair_table(lambda i, k: y[k] == y[i], rt.neighbours(xy, seq, r), seq)[0] for r in (.1, .25, .5)}
    acc = {(n, k): np.zeros((len(ids), 4)) for n, *_ in SET for k in M}
    for rep in range(REP):
        u = np.random.default_rng(rep).permutation(len(ids)) / len(ids)
        tr, ev = np.flatnonzero(u[c] < .5), np.flatnonzero(u[c] >= .5)
        ca, t = u[c[ev]] < .75, u[c[ev]] >= .75
        nb = {k: near(xy[tr], xy[ev], *C[k]) for k in M}
        for x in (1, .5, 2):
            good = db >= -x
            for k in M:
                j, v = nb[k]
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
                sc = key[np.arange(len(ev)), np.take_along_axis(hit, o, 1).argmax(1)]
                od, m = np.take_along_axis(db[ev], o, 1), ca.sum()
                for n, r, a, tol in SET:
                    if tol != x:
                        continue
                    q = np.sort(sc[ca])[min(int(np.ceil((1 - a) * (m + 1))), m) - 1]
                    on = key <= q + TINY
                    on[:, 0] = True if k[0] == "P" else on[:, 0]
                    loss = -np.where(on, od, -np.inf).max(1)
                    loss = np.where(np.isfinite(loss), loss, -od[:, 0])
                    te = t & np.isfinite(T[r]).any(1)[ev]
                    X = np.stack([np.ones(len(ev)), on.sum(1), sc <= q + TINY, loss], 1)[te]
                    for i in range(4):
                        acc[n, k][:, i] += np.bincount(c[ev][te], X[:, i], len(ids))
    w = np.vstack([np.ones(len(ids)), np.random.default_rng(0).multinomial(len(ids), np.full(len(ids), 1 / len(ids)), 2000)]).astype(float)
    R = {}
    for r, A in T.items():
        ok, Z = np.isfinite(A), np.nan_to_num(A)
        n = ok.astype(float) @ w.T
        a = w.T[c] * (n > 0)
        R[r] = (a * np.divide(Z @ w.T, n, out=np.zeros_like(n), where=n > 0)).sum(0) / a.sum(0)
    out = []
    for n, r, a, tol in SET:
        for k in M:
            m = (w @ acc[n, k])[:, 1:] / np.maximum((w @ acc[n, k])[:, :1], 1e-12)
            q = m[:, 0] * R[r] / np.maximum(m[:, 1], 1e-12) ** 2
            f = m[0, 1] ** 2 / R[r]
            out.append(dict(scenario=s, setting=n, method=k, size=m[0, 0], size_lo=np.percentile(m[1:, 0], 2.5), size_hi=np.percentile(m[1:, 0], 97.5),
                            coverage=m[0, 1], loss_db=m[0, 2], floor=f[0], floor_lo=np.percentile(f[1:], 2.5), floor_hi=np.percentile(f[1:], 97.5),
                            ratio=q[0], ratio_lo=np.percentile(q[1:], 2.5), ratio_hi=np.percentile(q[1:], 97.5)))
    return out


if __name__ == "__main__":
    import pandas as pd
    with ProcessPoolExecutor(4) as ex:
        D = pd.DataFrame([x for v in ex.map(one, s2.DEV + s2.FROZEN) for x in v])
    D.round(4).to_csv(HERE / "results.csv", index=False)
    L = ["E17 MEASURED, post hoc. Scenarios with size / floor upper end below 1; median over scenarios of size, coverage, loss; N-APS / P-named length"]
    for n, *_ in SET:
        d = D[D.setting == n].pivot(index="scenario", columns="method")
        r = d["size"]["N-APS"] / d["size"]["P-named"]
        L.append(f"{n:10s} " + "  ".join(f"{k}: {(d['ratio_hi'][k] < 1).sum()}/11 below, size {d['size'][k].median():.2f}, cov {d['coverage'][k].median():.3f}, loss {d['loss_db'][k].median():.2f}" for k in M) + f"  | longer {r.min():.1f}-{r.max():.1f}, median {r.median():.1f}")
        L.append("           not below for P-named: " + ", ".join(f"{s} ({d['ratio']['P-named'][s]:.2f} [{d['ratio_lo']['P-named'][s]:.2f},{d['ratio_hi']['P-named'][s]:.2f}])" for s in d.index if d["ratio_hi"]["P-named"][s] >= 1))
    (HERE / "e17.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

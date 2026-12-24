"""MEASURED. PROTOCOL.md. python3 lag.py audit | run"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G17"))
import rolling as W  # noqa: E402
from e17 import s2  # noqa: E402

X, Q, G, A, SITE, OF = W.X, W.X.Q, W.G, W.A, W.SITE, W.OF
FIX = {int(k): v for k, v in json.load(open(H / "lags.json")).items()} if (H / "lags.json").exists() else {}
_load = s2.load


def pairs(q, L):
    k, s = [], []
    for v in np.unique(q):
        ix = np.flatnonzero(q == v)
        j = np.arange(max(0, -L), min(len(ix), len(ix) - L))
        k.append(ix[j]), s.append(ix[j + L])
    return np.concatenate(k), np.concatenate(s)


def load(i):
    xy, P, q = _load(i)
    if FIX.get(i):
        k, s = pairs(q, FIX[i])
        return xy[s], P[k], q[k]
    return xy, P, q


s2.load = load


def audit():
    from scipy.stats import spearmanr
    L, fix = ["MEASURED. Lag between beams and positions, as in P0"], {}
    for i in (1, 2, 3, 4, 7, 5, 8, 9, 32, 33, 34):
        xy, P, q = _load(i)
        a = np.arctan2(xy[:, 1], xy[:, 0])
        a = np.angle(np.exp(1j * (a - np.angle(np.mean(np.exp(1j * a))))))
        y = P.argmax(1)
        step = np.median([v for d in np.unique(q) for v in np.linalg.norm(np.diff(xy[q == d], axis=0), axis=1)])
        r = {}
        for l in range(-20, 21):
            k, s = pairs(q, l)
            if len(k) >= 200:
                r[l] = abs(spearmanr(y[k], a[s])[0])
        b = max(r, key=r.get)
        use = r[b] - r[0] > .01 and abs(b) * step >= 3
        if use:
            fix[i] = b
        L.append(f"   scenario {i:2d}: best lag {b:+3d} samples = {b * step:+5.1f} m, correlation {r[0]:.3f} -> {r[b]:.3f}{'  CORRECTED' if use else ''}")
    (H / "audit.txt").write_text("\n".join(L) + "\n")
    (H / "lags.json").write_text(json.dumps(fix) + "\n")
    print("\n".join(L))


def job(a):
    kind, g, s = a
    if kind == "split":
        return Q.job((g, s))
    if kind == "order":
        return X.job((g, s, ("T", 25, 19, 0)))
    return W.job((g, s, int(kind[-1])))


def run():
    assert FIX, "audit first"
    Z = {}
    with ProcessPoolExecutor(4) as ex:
        for kind in ("split", "order", "roll1", "roll0"):
            for g in OF:
                n = 30 if kind[:4] == "roll" and g == "H" else 100
                Z[f"{kind}_{g}"] = np.array(list(ex.map(job, [(kind, g, s) for s in range(n)], chunksize=5)))
    np.savez_compressed(H / "results.npz", **Z)
    L = [f"MEASURED, six used sites, exploratory, lags removed: {FIX}"]
    for kind, names, look, riv in (("split", Q.N, 6, list(Q.RIVALS)), ("order", X.N, 0, [2, 3]), ("roll1", W.N, 0, [2, 3]), ("roll0", W.N, 0, [2, 3])):
        safe = short = 0
        for s, v in SITE.items():
            D = [Z[f"{kind}_{t}"].mean(0) for t in v]
            if kind[:4] == "roll":  # SE over drives
                mi, rd = np.mean([x[..., 0].mean(0) for x in D], 0), np.mean([x[..., 1].mean(0) for x in D], 0)
                se = np.sqrt(np.sum([x[..., 0].var(0, ddof=1) / len(x) for x in D], 0)) / len(v)
            else:
                z = np.mean([Z[f"{kind}_{t}"] for t in v], 0)
                mi, rd, se = z[..., 0].mean(0), z[..., 1].mean(0), z[..., 0].std(0) / 10
            ok = mi <= A + 2 * se
            j = min([i for i in riv if ok[i]], key=lambda i: rd[i])
            sv = 1 - rd[look] / rd[j]
            safe, short = safe + ok[look], short + (ok[look] and sv >= .1)
            L.append(f"   {s}: " + ", ".join(f"{n} {rd[i]:.1f} ({mi[i]:.3f}{'' if ok[i] else ' OVER'})" for i, n in enumerate(names)) + f" | Lookup against {names[j]} {sv:+.1%}")
        L.append(f"{kind}: Lookup within the limit at {safe} of 6, and at least 10% shorter at {short} of 6")
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"audit": audit, "run": run}[sys.argv[1]]()

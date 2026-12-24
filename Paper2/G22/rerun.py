"""MEASURED. PROTOCOL.md part b. python3 rerun.py borrowed | sweeps | noise | parts | targets"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parent / "G18")]
import lag as K  # noqa: E402  (removes the lag for everything imported below)
import parts as P  # noqa: E402

X, Q, G, A, SITE, OF = K.X, K.Q, K.G, K.A, K.SITE, K.OF
C = Q.C
_T = {}


def tol(alpha, db):
    if (alpha, db) not in _T:
        f = H.parent / "G16/robust.py"
        n = {"__name__": "robust_tol", "__file__": str(f)}
        exec(compile(f.read_text().replace("10 ** -.1", repr(10 ** (-db / 10))), str(f), "exec"), n)
        n["A"] = alpha
        _T[alpha, db] = n
    return _T[alpha, db]


def job(a):
    k, a = a[0], a[1:]
    if k == "source":
        return C.source(a)
    if k == "target":
        return C.target(a)
    if k == "arm":
        return X.job(a)
    if k == "parts":
        return P.job(a)
    return tol(*a[:2])["job"]((a[2], a[3], ("S", 25, 19, 0)))


def table(Z, names, look, riv, alpha=A):
    L, safe, short, T = [], 0, 0, []
    for s, v in SITE.items():
        if v[0] not in Z:
            continue
        z = np.mean([Z[t] for t in v], 0)
        mi, rd, se = z[..., 0].mean(0), z[..., 1].mean(0), z[..., 0].std(0) / 10
        ok = mi <= alpha + 2 * se
        j = min([i for i in riv if ok[i]] or [riv[-1]], key=lambda i: rd[i])
        sv = 1 - rd[look] / rd[j]
        safe, short = safe + ok[look], short + (ok[look] and sv >= .1)
        T.append(rd)
        L.append(f"   {s}: " + ", ".join(f"{n} {rd[i]:.1f} ({mi[i]:.3f}{'' if ok[i] else ' OVER'})" for i, n in enumerate(names)) + f" | Lookup against {names[j]} {sv:+.1%}")
    return L + [f"   Lookup safe at {safe}, safe and at least 10% shorter at {short} of {len(T)}; mean readings " + ", ".join(f"{n} {x:.2f}" for n, x in zip(names, np.mean(T, 0)))]


def main(part):
    L = [f"MEASURED, six used sites, exploratory, lag removed. Rerun: {part}"]
    with ProcessPoolExecutor(4) as ex:
        go = lambda J: np.array(list(ex.map(job, J, chunksize=5)))  # noqa: E731
        if part == "borrowed":
            Z = {}
            for g in OF:
                S = [np.mean([go([("source", t, g, i) for i in range(C.NSRC)]).mean(0) for t in v], 0) for s, v in SITE.items() if s != OF[g]]
                S = np.array(S)
                Lt = [(C.length(S[:, j].mean(0)), max(C.length(x) for x in S[:, j])) for j in range(len(C.M))]
                Z[g] = go([("target", g, i, Lt) for i in range(100)])
            np.savez_compressed(H / "borrowed.npz", **Z)
            for j, m in enumerate(C.M):
                F = np.zeros(4, int)
                for s, v in SITE.items():
                    z = np.mean([Z[t][:, j] for t in v], 0)
                    mi, f = z[..., 0].mean(0), z[..., 0].mean(0) > A + 2 * z[..., 0].std(0) / 10
                    F += f
                    L.append(f"   {m} {s}: " + " | ".join(f"{x}: {mi[k]:.3f}{' FAILS' if f[k] else ''}, {z[:, k, 1].mean():.1f}" for k, x in enumerate(C.V)))
                L.append(f"{m} fails at: " + ", ".join(f"{x} {k}" for x, k in zip(C.V, F)))
        elif part in ("sweeps", "noise"):
            for a in X.ARMS:
                if a[0] == ("S" if part == "sweeps" else "N"):
                    Z = {g: go([("arm", g, s, a) for s in range(100)]) for g in OF if a[2] < 39 or OF[g] in X.BIG}
                    L += [f"{a[1]} + {a[2]} sweeps, noise {a[3]} dB"] + table(Z, X.N, 0, [2, 3])
        elif part == "parts":
            Z = {g: go([("parts", "random", g, s) for s in range(100)]) for g in OF}
            np.savez_compressed(H / "parts.npz", **{f"random_{g}": z for g, z in Z.items()})
            M = np.mean([np.mean([Z[t].mean(0) for t in v], 0) for v in SITE.values()], 0)
            L += [f"   {M[i, 1]:5.2f} ({M[i, 0]:.3f}) {P.NAME[i]}" for i in np.argsort(M[:, 1])]
        else:
            for a, d in ((.05, 1), (.1, .5), (.1, 3)):
                Z = {g: go([("tol", a, d, g, s) for s in range(100)]) for g in OF}
                L += [f"target {a:.0%}, tolerance {d} dB"] + table(Z, X.N, 0, [2, 3], a)
    (H / f"rerun_{part}.txt").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])

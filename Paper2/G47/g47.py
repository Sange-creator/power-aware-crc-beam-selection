"""PROTOCOL.md. python3 g47.py check | play | score"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
SET = ((.5, 4), (1., 4))


def run(x, s, h, N, pack, search):
    t, cx, q, db, V = x
    o = []
    for m in N:
        r = [search(m, *pack(t, cx[j:j + 4], q[j:j + 4], db[j:j + 4], V[j:j + 4], s), 4, 72, h) for j in (0, 4)]
        o.append([np.concatenate(v) for v in zip(*r)])
    return o


def tower(a):
    """The scoring of G39, reading the network traces from this folder if a[4]."""
    sys.path[1:1] = [str(P2 / "G39")]
    import g39
    if not hasattr(np, "_load"):
        np._load = np.load
    new = a[4]
    np.load = lambda f, *k, **w: np._load(H / Path(f).name if new and str(f).startswith(str(P2 / "G31/trace_v3_")) else f, *k, **w)
    return g39.tower(a[:4])


def table(new, J):
    with ProcessPoolExecutor(4) as ex:
        return np.stack(list(ex.map(tower, [("nepal", j, s, b, new) for s, b in SET for j in J]))).reshape(2, len(J), 5, 6, 3)


if __name__ == "__main__":
    w, t0 = sys.argv[1], time.time()
    if w in ("check", "play"):
        sys.path[1:1] = [str(P2 / "G36")]
        import g36
        N, pack, _ = g36.world(256)
        sys.path[1:1] = [str(P2 / "G31")]
        import test as g31
        for s, b in SET:
            for j in (range(1) if w == "check" else range(18)):
                f = [H / f"trace_v3_{k}_{j}_{s}_4_25.npz" for k in range(3)]
                if w == "play" and all(x.exists() for x in f):
                    continue
                R = run(g31.inputs(j, s), s, g36.OLD if w == "check" else g36.rule(256), N, pack, g36.search)
                for k, (ok, p) in enumerate(R):
                    if w == "check":
                        z = np.load(P2 / f"G31/trace_v3_{k}_{j}_{s}_4_25.npz")
                        print("old rule against G31", s, k, (ok == z["ok"]).mean(), np.abs(p - z["p"]).max(), flush=True)
                    else:
                        np.savez(f[k], ok=ok, p=p)
        print(w, round(time.time() - t0), "s")
    if w == "checkscore":
        z = np.load(P2 / "G39/table_nepal.npz")
        print("largest difference from the table of G39:", max(np.abs(x - z[f"{s}_4"][[0, 9]]).max() for x, (s, _) in zip(table(False, [0, 9]), SET)))
    if w == "score":
        sys.path[1:1] = [str(P2 / "G39")]
        import g39
        A, I, g = table(True, list(range(18))), g39.I["nepal"], np.random.default_rng(0)
        Z = np.load(P2 / "G39/table_nepal.npz")
        cm = lambda x: np.mean([x[i].mean(0) for i in I], 0)  # noqa: E731
        L = ["G47. SIMULATED, exploratory, four Nepal cities, 256 beams, 4 per round, calibrated fallback. Readings (misses), means of cities. Rivals with their best price here, network 0.1"]
        for X, (s, _) in zip(A, SET):
            O = Z[f"{s}_4"]
            assert np.abs(O[:, :2] - X[:, :2]).max() < 1e-9  # rivals unchanged
            c = [int(cm(X)[q, :, 0].argmin()) for q in (0, 1)]
            Y = {"GP-UCB": X[:, 0, c[0]], "GP-EI": X[:, 1, c[1]], "network, independent": O[:, 2:, 3].mean(1), "network, joint": X[:, 2:, 3].mean(1)}
            L.append(f"\nnoise {s} dB")
            for n, y in Y.items():
                v = cm(y)
                L.append(f"{n:21s} {v[0]:5.2f} ({v[1]:.4f}) fallback {v[2]:.3f}, worst tower {y[:, 1].max():.3f}, by city " + " ".join(f"{y[i, 0].mean():.1f}" for i in I))
            L.append("runs: " + ", ".join(f"{v[0]:.2f} ({v[1]:.3f})" for v in cm(X[:, 2:, 3])))
            a = Y["network, joint"]
            for n in ("GP-EI", "GP-UCB", "network, independent"):
                d, v = Y[n], []
                for _ in range(4000):
                    u = [g.choice(I[k], len(I[k])) for k in g.integers(0, 4, 4)]
                    v.append(1 - sum(a[i, 0].mean() for i in u) / sum(d[i, 0].mean() for i in u))
                L.append(f"   joint against {n}: {1 - cm(a)[0] / cm(d)[0]:+.1%} [{np.quantile(v, .025):.1%}, {np.quantile(v, .975):.1%}], fewer at {(a[:, 0] < d[:, 0]).sum()} of 18 towers")
        np.savez(H / "table.npz", A=A)
        (H / "summary.txt").write_text("\n".join(L) + "\n")
        print("\n".join(L))

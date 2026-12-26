"""SIMULATED, exploratory. PROTOCOL.md. Own code, independent of safe_stop.py and Week20. python3 g29.py [check | sens]"""
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import NormalDist

import numpy as np

H = Path(__file__).resolve().parent
SRC = H.parent / "G28/matched"
CITIES = ("g9_nairobi", "g9_prague", "g9_dhaka", "sanfrancisco", "columbus")
K, N = 256, 19
ND = NormalDist()


def tail(x):
    return .5 * math.erfc(x / math.sqrt(2))


def repeats(others, s, d):
    """Smallest number of repeats so that `others` beams, each over 1 dB worse, win with chance at most d in total."""
    if others < 1:
        return 0
    m = max(1, math.floor(2 * (s * ND.inv_cdf(min(d / others, .5))) ** 2))
    while others * tail(math.sqrt(m / 2) / s) > d:
        m += 1
    return m


def shortlist(D, s, d1, d2, g):
    """Fallback for true powers D (user x beam, dB): miss, readings, beams kept."""
    c = math.sqrt(2) * s * -ND.inv_cdf(d1 / (K - 1))
    v = D + s * g.standard_normal(D.shape)
    keep = v >= v.max(1, keepdims=True) - c
    n = keep.sum(1)
    M = np.array([0] + [repeats(i - 1, s, d2) for i in range(1, K + 1)])[n]
    w = np.where(keep, D + s / np.sqrt(np.maximum(M, 1))[:, None] * g.standard_normal(D.shape), -np.inf)
    return D.max(1) - D[np.arange(len(D)), w.argmax(1)] > 1, K + n * M, n


def full(D, s, m, z):
    return D.max(1) - D[np.arange(len(D)), (D + s / math.sqrt(m) * z).argmax(1)] > 1, np.full(len(D), K * m)


def early(ok, sc, rank):
    """Step of the first score under the threshold (0 = none) for the users after the 19 calibration users."""
    bad = np.sort(np.where(ok[:N], np.inf, sc[:N]).min(1))[rank - 1]
    go = sc[N:] < bad
    return np.where(go.any(1), go.argmax(1) + 1, 0)


def tower(a):
    """split x method x rule x (readings, miss, fallback share, rounds)."""
    ci, tw, s, batch = a
    z = np.load((SRC if batch == 1 else SRC / "batch4") / f"{CITIES[ci]}_{tw}_{s:.1f}.npz")
    db, out = z["db"].astype(float), np.zeros((8, 2, 4, 4))
    P = [(z[f"{m}_ok"], np.clip(z[f"{m}_p"], 1e-6, 1 - 1e-6), b) for m, b in (("net", .1), ("count", .05))]
    m1 = repeats(K - 1, s, .05)
    for j in range(8):
        D = db[j, N:]
        zz = np.random.default_rng([20261226, ci, tw, j]).standard_normal(D.shape)  # terminal noise of Week20
        F1, F2 = full(D, s, m1, zz), full(D, s, 2 * m1, zz)
        SL = shortlist(D, s, .0025, .0025, np.random.default_rng([29, ci, tw, j]))[:2]
        no = shortlist(D, s, .05, .05, np.random.default_rng([30, ci, tw, j]))[:2]
        for q, (ok, p, b) in enumerate(P):
            T = ok.shape[2]
            sc = np.log(p[j] / (1 - p[j])) - b * batch * np.arange(1, T + 1)

            def serve(rank, F, extra):
                k = early(ok[j], sc, rank)
                hit = ok[j, N:][np.arange(len(k)), np.maximum(k, 1) - 1]
                return np.array([np.where(k > 0, k * batch, T * batch + F[1]).mean(), np.where(k > 0, ~hit, F[0]).mean(), (k == 0).mean(), np.where(k > 0, k, T + extra).mean()])
            w = (K - 1) * tail(math.sqrt(2 * m1 / 2) / s) / .05
            out[j, q] = serve(1, F1, 1), w * serve(1, F2, 1) + (1 - w) * serve(2, F2, 1), .1 * serve(1, SL, 2) + .9 * serve(2, SL, 2), (no[1].mean(), no[0].mean(), 1, 2)
    return out


def check():
    """Brute force: misses of the shortlist fallback against its bound."""
    g, L = np.random.default_rng(1), ["Fallback alone: misses against the bound, brute force"]
    real = np.concatenate([np.load(SRC / f"{c}_0_0.5.npz")["db"][0].astype(float) for c in CITIES])
    hard = lambda n: np.r_[0, np.full(n, -1.001), np.full(K - 1 - n, -40.)][None]  # noqa: E731
    for s in (.5, 1.):
        for d in (.0025, .05):
            for nm, D in (("traces", real), ("1 beam at -1.001 dB", hard(1)), ("20 beams", hard(20)), ("255 beams", hard(255))):
                r = [shortlist(np.repeat(D, max(1, 4000 // len(D)), 0), s, d, d, g) for _ in range(5)]
                n = sum(len(x[0]) for x in r)
                L.append(f"noise {s} bound {2 * d:.3f} {nm:22s} misses {np.mean([x[0].mean() for x in r]):.4f} (n={n}) readings {np.mean([x[1].mean() for x in r]):.0f}, 95% {np.quantile(np.concatenate([x[1] for x in r]), .95):.0f}, kept {np.mean([x[2].mean() for x in r]):.1f}; full repeats would cost {K * repeats(K - 1, s, 2 * d)}")
    (H / "check.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def budget(a):
    """Random rank + shortlist for other error budgets d (post hoc sensitivity): method x d x (readings, miss)."""
    ci, tw, s, batch = a
    z = np.load((SRC if batch == 1 else SRC / "batch4") / f"{CITIES[ci]}_{tw}_{s:.1f}.npz")
    o = np.zeros((8, 2, len(DS), 2))
    for j in range(8):
        D = z["db"][j, N:].astype(float)
        for i, d in enumerate(DS):
            mi, rd, _ = shortlist(D, s, d / 2, d / 2, np.random.default_rng([31, ci, tw, j]))
            for q, (m, b) in enumerate((("net", .1), ("count", .05))):
                ok, p = z[f"{m}_ok"][j], np.clip(z[f"{m}_p"][j], 1e-6, 1 - 1e-6)
                T = ok.shape[1]
                sc = np.log(p / (1 - p)) - b * batch * np.arange(1, T + 1)
                for rank, w in ((1, d / .05), (2, 1 - d / .05)):
                    k = early(ok, sc, rank)
                    hit = ok[N:][np.arange(len(k)), np.maximum(k, 1) - 1]
                    o[j, q, i] += w * np.array([np.where(k > 0, k * batch, T * batch + rd).mean(), np.where(k > 0, ~hit, mi).mean()])
    return o.mean(0)


DS = (.0002, .001, .005, .02, .05)


def sens():
    L = ["Post hoc sensitivity: error budget d of the fallback. Readings (misses) network | BeamCount"]
    with ProcessPoolExecutor(4) as ex:
        for s, b in ((.5, 1), (1., 1), (.5, 4)):
            X = np.mean(list(ex.map(budget, [(c, t, s, b) for c in range(5) for t in range(3)])), 0)
            L.append(f"noise {s}, {b} per round: " + "; ".join(f"d {d}: {u[0]:.1f} ({u[1]:.3f}) | {v[0]:.1f} ({v[1]:.3f}) saving {1 - u[0] / v[0]:.0%}" for d, u, v in zip(DS, *X)))
    (H / "sensitivity.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    t0, g = time.time(), np.random.default_rng(0)
    names = ("Week20 primary", "Week20 random rank", "random rank + shortlist", "no search, shortlist only")
    L = ["G29. SIMULATED, exploratory, 5 development cities, 15 towers, 8 splits. Readings / misses / fallback share / rounds: network v1 | BeamCount"]
    with ProcessPoolExecutor(4) as ex:
        for s, b in ((.5, 1), (1., 1), (.5, 4)):
            A = np.stack(list(ex.map(tower, [(c, t, s, b) for c in range(5) for t in range(3)]))).reshape(5, 3, 8, 2, 4, 4)
            np.savez_compressed(H / f"result_{s}_{b}.npz", A=A)
            X = A.mean(2)  # city x tower x method x rule x measure
            L.append(f"\nnoise {s} dB, {b} per round")
            for r, nm in enumerate(names):
                m = X.mean((0, 1))[:, r]
                f = lambda v: f"{v[0]:7.1f} / {v[1]:.3f} / {v[2]:.3f} / {v[3]:.1f}"  # noqa: E731
                if r == 3:
                    L.append(f"{nm:26s} {f(m[0])}")
                    continue
                B = []
                for _ in range(4000):
                    i = g.integers(0, 5, 5)
                    y = X[i[:, None], g.integers(0, 3, (5, 3))][:, :, :, r, 0].mean((0, 1))
                    B.append(1 - y[0] / y[1])
                c = X.mean(1)[:, :, r, 0]
                L.append(f"{nm:26s} {f(m[0])} | {f(m[1])} | network saves {1 - m[0, 0] / m[1, 0]:.1%} [{np.quantile(B, .025):.1%}, {np.quantile(B, .975):.1%}], cities {(c[:, 0] < c[:, 1]).sum()}/5, towers {(X[..., 0, r, 0] < X[..., 1, r, 0]).sum()}/15, towers over 10% misses {(X[..., 0, r, 1] > .1).sum()} | {(X[..., 1, r, 1] > .1).sum()}")
                if r == 2:
                    L.append("    by city " + " ".join(f"{n.replace('g9_', '')} {u:.1f}|{v:.1f}" for n, (u, v) in zip(CITIES, c)))
    L.append(f"{time.time() - t0:.0f} s")
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    check() if "check" in sys.argv else sens() if "sens" in sys.argv else main()

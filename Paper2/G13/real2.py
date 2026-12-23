"""MEASURED. PROTOCOL.md. python3 real2.py tune | dev | test"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G12"))
import real as G  # noqa: E402

DEV, NEW = ("A", "B", "E"), {"F": (5,), "H": (8, 9), "C1": (32, 33), "C2": (34,)}
G.SITES = {k: v for k, v in G.SITES.items() if k in DEV} | NEW
CACHE = G.R / "data/g13_cache"  # gitignored
_split = G.split


def split6(g, seed, s):
    """25 local sweeps from 6 drives, 19 calibration drives, the rest test."""
    t, z = G.site(g), np.random.default_rng([seed, s])
    rows = [z.permutation(np.flatnonzero(t["d"] == k)) for k in range(t["d"].max() + 1)]
    o = z.permutation(len(rows))
    p = [(j, n, k) for k in o[:6] for n, j in enumerate(rows[k])]
    c = np.array([v[0] for v in sorted(p, key=lambda v: v[1])[:25]])  # one sample of each drive in turn
    te = [rows[k][:10] for k in o[6 + G.NCAL:]]
    return z.permutation(c), np.array([rows[k][0] for k in o[6:6 + G.NCAL]]), np.concatenate(te), np.concatenate([np.full(len(v), 1 / len(v) / len(te)) for v in te])


def job(a):
    G.split = split6 if a[0] == 6 else _split
    return G.job(a[1:])


def run(ex, design, g, src, seed, n, L):
    return np.array(list(ex.map(job, [(design, g, src, seed, s, L, 25) for s in range(n)])))


def pick(V, hs):
    m = np.mean([v.mean(0)[:, 1] for v in V], 0)
    k = int(m[:len(hs)].argmin())
    return dict(kernel=hs[k], readings=float(m[k])) | {n: G.OTHERS[min((i for i, x in enumerate(G.OTHERS) if x[0] == n), key=lambda i: m[len(hs) + i])] for n in ("Free", "Point", "Lookup")}


def tune():
    z, t0, o = np.random.default_rng(13), time.time(), {}
    hs = [G.draw(z) for _ in range(G.NSET)]
    with ProcessPoolExecutor(4) as ex:
        for d in (6, 25):
            o[f"final {d}"] = pick([run(ex, d, v, tuple(x for x in DEV if x != v), 1300, G.NTUNE, hs + G.OTHERS) for v in DEV], hs)
            print(d, json.dumps(o[f"final {d}"]), round(time.time() - t0), "s", flush=True)
        for g in DEV:
            o[g] = pick([run(ex, 6, v, tuple(x for x in DEV if x not in (g, v)), 1300, G.NTUNE, hs + G.OTHERS) for v in DEV if v != g], hs)
            print(g, json.dumps(o[g]), round(time.time() - t0), "s", flush=True)
    (H / "tuned.json").write_text(json.dumps(o, indent=1) + "\n")


NAMES = ["kernel", "Free", "Point", "Lookup", "simple", "hindsight"]


def simple(g):
    n, m, r = G.simple(g)
    d = G.site(g)["d"]
    w = 1 / np.bincount(d)[d] / (d.max() + 1)
    return n, m, r, (m * w).sum(1), (r * w).sum(1)


def tower(ex, design, g, src, h, S):
    """splits x six methods x (miss, readings)"""
    Z = run(ex, design, g, src, 1301, G.NS, [h["kernel"]] + [tuple(h[n]) for n in NAMES[1:4]])
    K = range(len(S[g][0]))
    pr = min((k for k in K if all(S[v][3][k] <= G.A for v in src)), key=lambda k: np.mean([S[v][4][k] for v in src]))
    hi = min((k for k in K if S[g][3][k] <= G.A), key=lambda k: S[g][4][k])
    T = [(split6 if design == 6 else _split)(g, 1301, s)[2:] for s in range(G.NS)]
    for k in (pr, hi):
        Z = np.concatenate([Z, np.array([[[(S[g][1][k][te] * w).sum(), (S[g][2][k][te] * w).sum()]] for te, w in T])], 1)
    return Z, f"{S[g][0][pr]} / {S[g][0][hi]}", len(np.unique(G.site(g)["d"][T[0][0]]))


def judge(name, Zs, note):
    """One site, one or more towers."""
    Z = np.stack(Zs)
    mi, se = Z[..., 0].mean(1), Z[..., 0].std(1) / np.sqrt(G.NS)
    ok, rd = (mi <= G.A + 2 * se).all(0), Z[..., 1].mean((0, 1))
    j = min((i for i in range(1, 5) if ok[i]), key=lambda i: rd[i])
    q = Z[..., 1].mean(0)
    win = rd[0] <= .9 * rd[j] and ok[0]
    return bool(win), f"{name}: " + " ".join(f"{n} {rd[i]:.1f} (miss {'/'.join(f'{v:.3f}' for v in mi[:, i])}{'' if ok[i] else ' OVER'})" for i, n in enumerate(NAMES)) + f" | rival {NAMES[j]}: kernel {1 - rd[0] / rd[j]:+.1%}, splits 2.5-97.5% {np.percentile(1 - q[:, 0] / q[:, j], [2.5, 97.5]).round(2)}, against simple {1 - rd[0] / rd[4]:+.1%}, against hindsight {1 - rd[0] / rd[5]:+.1%}: {'WIN' if win else 'no win'} [{note}]"


def main(new):
    T = json.load(open(H / "tuned.json"))
    L, D = [f"MEASURED, {'frozen repeat on used sites' if new else 'development sites'}, target 10%, 25 local + 19 calibration sweeps"], {}
    S = {g: simple(g) for g in (DEV + tuple(NEW) if new else DEV)}
    with ProcessPoolExecutor(4) as ex:
        plan = [("F", ["F"], 6), ("H", ["H"], 6), ("C", ["C1", "C2"], 6), ("H, 25 drives (secondary)", ["H"], 25)] if new else [(g, [g], 6) for g in DEV]
        w = 0
        for name, tw, d in plan:
            Q = [tower(ex, d, g, DEV if new else tuple(x for x in DEV if x != g), T[f"final {d}"] if new else T[g], S) for g in tw]
            D |= {f"{g}_{d}": q[0] for g, q in zip(tw, Q)}
            win, line = judge(name, [q[0] for q in Q], "; ".join(f"{g}: {q[2]} test drives, {q[1]}" for g, q in zip(tw, Q)))
            w += win and d == 6
            L.append(line)
            if len(tw) > 1:
                L += ["   " + judge(g, [q[0]], "tower")[1] for g, q in zip(tw, Q)]
    L.append(f"wins {w} of 3")
    np.savez_compressed(H / f"{'results' if new else 'dev'}.npz", **D)
    (H / f"{'summary' if new else 'dev'}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def _wrap():
    """Same loader as G12, with a lock. College Ave is thousands of small files, so it is kept once read."""
    import e17
    s2 = e17.s2
    old = s2.load
    if getattr(old, "g13", False):
        return

    def load(i):
        if i in (1, 2, 3, 4, 7):
            return old(i)
        assert (H / "FROZEN").exists(), "not before the freeze"
        f = CACHE / f"{i}.npz"
        if not f.exists():
            CACHE.mkdir(exist_ok=True)
            np.savez(f, *old(i))
        z = np.load(f)
        return tuple(z[k] for k in ("arr_0", "arr_1", "arr_2"))
    load.g13 = True
    s2.load = load


_wrap()
if __name__ == "__main__":
    if sys.argv[1] == "tune":
        assert not (H / "FROZEN").exists()
        tune()
    if sys.argv[1] == "dev":
        main(False)
    if sys.argv[1] == "test":
        main(True)

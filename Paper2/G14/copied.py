"""MEASURED. PROTOCOL.md. python3 copied.py check | run"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G13"))
import real2 as R  # noqa: E402

G, B, A, NCAL = R.G, R.G.B, R.G.A, R.G.NCAL
SITE = {"A": ["A"], "B": ["B"], "E": ["E"], "F": ["F"], "H": ["H"], "C": ["C1", "C2"]}
OF = {t: s for s, v in SITE.items() for t in v}
M = ["Lookup", "Point", "Kernel", "Free"]
V = ["local", "copied", "copied, 44 in map", "copied, cautious"]
SET = json.load(open(H.parent / "G13/tuned.json"))
NSRC = 20


def dev(*drop):
    return tuple(x for x in R.DEV if x not in drop)


def curves(name, src, t, c, q):
    """For every row: miss and readings after each length 1..64, and the smallest safe length (65: none)."""
    h = SET["final 6"]
    st, up = (h["kernel"]["stride"], h["kernel"]["up"]) if name == "Kernel" else h[name][1:]
    f = G.kernel(h["kernel"], src, t, c, q) if name == "Kernel" else G.other(name, src, t, c, q)
    P, E, k = t["P"][q], t["E"][q], G.ranking(f, st)
    r, n = np.arange(len(q))[:, None], np.arange(1, B + 1)
    v = P[r, k]
    b = k[r, np.maximum.accumulate(np.where(v == np.maximum.accumulate(v, 1), np.arange(B), 0), 1)]
    e = E[r, b] if up else b
    bad = P[r, e] < P.max(1, keepdims=True) * 10 ** -.1
    cost = np.broadcast_to(n, b.shape).copy()
    if up:
        pos = np.empty_like(k)
        pos[r, k] = np.arange(B)
        lo, hi = np.maximum(np.minimum(b, e) - 1, 0), np.minimum(np.maximum(b, e) + 1, B - 1)
        for i in range(B):  # beams read while climbing that were not in the list
            cost += (lo <= i) & (i <= hi) & (pos[:, i][:, None] >= n)
    return bad, cost, np.where(bad, n, 0).max(1) + 1


def at(bad, cost, q):
    return (np.zeros(len(bad), bool), np.full(len(bad), B)) if q > B else (bad[:, q - 1], cost[:, q - 1])


def source(a):
    """Weighted distribution of the safe length at one source tower, for one target."""
    s, g, i = a
    t = G.site(s)
    c, ca, te, w = R.split6(s, 1400, i)
    d = t["d"]
    q = np.concatenate([ca, te])  # calibration drives join the scored ones, every drive with equal weight
    n = NCAL + len(np.unique(d[te]))
    ww = np.r_[np.full(NCAL, 1 / n), w * (n - NCAL) / n]
    return [np.bincount(curves(m, dev(s, g), t, c, q)[2], ww, B + 2) for m in M]


def length(D):
    """D: distribution of the safe length, summing to one."""
    return int(np.argmax(np.cumsum(D) >= 1 - A - 1e-9))


def target(a):
    g, i, L = a
    t = G.site(g)
    c, ca, te, w = R.split6(g, 1301, i)
    o = np.zeros((len(M), len(V), 2))
    for j, m in enumerate(M):
        src = dev(g)
        bad, cost, sc = curves(m, src, t, c, np.r_[ca, te])
        q = int(np.sort(sc[:NCAL])[int(np.ceil((1 - A) * (NCAL + 1) - 1e-9)) - 1])
        b2, c2, _ = curves(m, src, t, np.r_[c, ca], te)
        for k, (x, y, z) in enumerate(((bad[NCAL:], cost[NCAL:], q), (bad[NCAL:], cost[NCAL:], L[j][0]), (b2, c2, L[j][0]), (bad[NCAL:], cost[NCAL:], L[j][1]))):
            u, v = at(x, y, z)
            o[j, k] = (u * w).sum(), (v * w).sum()
    return o


def check():
    z = np.random.default_rng(0)
    for g in R.DEV:
        t = G.site(g)
        c, ca, te, w = R.split6(g, 1, 0)
        q = np.r_[ca, te]
        T = dict(t, P=z.permuted(t["P"], axis=1))  # shuffled powers: no result is seen
        T["E"], T["dB"] = G.climb(T["P"]), 10 * np.log10(T["P"] / T["P"].max(1, keepdims=True))
        for m in M:
            bad, cost, sc = curves(m, dev(g), T, c, q)
            h = SET["final 6"]
            f = G.kernel(h["kernel"], dev(g), T, c, q) if m == "Kernel" else G.other(m, dev(g), T, c, q)
            st, up = (h["kernel"]["stride"], h["kernel"]["up"]) if m == "Kernel" else h[m][1:]
            x, y = G.safe(T["P"][q], T["E"][q], G.ranking(f, st), up)
            u, v = at(bad[NCAL:], cost[NCAL:], int(np.sort(sc[:NCAL])[17]))
            assert np.array_equal(x, u) and np.array_equal(y, v)
            assert not bad[:, -1].any() and all(not at(bad, cost, s)[0][i] for i, s in enumerate(sc[:50]))
    assert all(json.dumps(SET[k]["kernel"]) == json.dumps(SET["final 6"]["kernel"]) and all(SET[k][n] == SET["final 6"][n] for n in ("Free", "Point", "Lookup")) for k in R.DEV)
    D = np.zeros((2, B + 2))
    D[0, 3], D[1, 5], D[1, 9] = 1, .8, .2
    assert length(D.mean(0)) == 5 and length(D[1]) == 9 and length(D[0]) == 3
    print("search equals G13, settings equal at all sites, pooled length equals hand count")


def run():
    out, Lt = [f"MEASURED, six used sites, exploratory. Target 10%. Splits: {G.NS} per target tower, {NSRC} per source tower"], {}
    Z = {}
    with ProcessPoolExecutor(4) as ex:
        jobs = [(s, g, i) for g in OF for s in OF if OF[s] != OF[g] for i in range(NSRC)]
        D = {}
        for a, r in zip(jobs, ex.map(source, jobs, chunksize=4)):
            D.setdefault((a[1], a[0]), []).append(r)
        for g in OF:
            S = np.array([np.mean([np.mean(D[g, t], 0) for t in v], 0) for s, v in SITE.items() if s != OF[g]])  # source site x method x length
            Lt[g] = [(length(S[:, j].mean(0)), max(length(x) for x in S[:, j])) for j in range(len(M))]
            out.append(f"{g}: copied / cautious length " + ", ".join(f"{m} {Lt[g][j][0]} / {Lt[g][j][1]} (sources {' '.join(str(length(x)) for x in S[:, j])})" for j, m in enumerate(M)))
        for g in OF:
            Z[g] = np.array(list(ex.map(target, [(g, i, Lt[g]) for i in range(G.NS)])))
    np.savez_compressed(H / "results.npz", **Z)
    old = {**np.load(R.H / "dev.npz"), **np.load(R.H / "results.npz")}
    for g in OF:
        for j, i in enumerate((3, 2, 0, 1)):
            assert np.allclose(Z[g][:, j, 0], old[f"{g}_6"][:, i]), (g, M[j])
    out.append("local numbers equal G13 at every split")
    for j, m in enumerate(M):
        F, rd = np.zeros(len(V), int), np.zeros((len(SITE), len(V)))
        for n, (s, v) in enumerate(SITE.items()):
            z = np.mean([Z[t][:, j] for t in v], 0)
            mi, se = z[..., 0].mean(0), z[..., 0].std(0) / np.sqrt(G.NS)
            f = mi > A + 2 * se
            F, rd[n] = F + f, z[..., 1].mean(0)
            big = np.mean([(Z[t][:, j, :, 0] > .2).mean(0) for t in v], 0)
            out.append(f"{m:6s} {s}: " + " | ".join(f"{x}: miss {mi[k]:.3f}{' FAILS' if f[k] else ''}, {rd[n, k]:.1f} readings, over 20% in {big[k]:.0%}" for k, x in enumerate(V)) + ("" if len(v) == 1 else " | towers, copied: " + " / ".join(f"{Z[t][:, j, 1, 0].mean():.3f}" for t in v)))
        out.append(f"{m:6s} fails at: " + ", ".join(f"{x} {F[k]} of 6" for k, x in enumerate(V)) + "; mean readings " + " / ".join(f"{x:.2f}" for x in rd.mean(0)))
    S = {g: R.simple(g) for g in OF}
    P = {s: (np.mean([S[t][3] for t in v], 0), np.mean([S[t][4] for t in v], 0)) for s, v in SITE.items()}
    for s in SITE:
        o = [x for x in SITE if x != s]
        K = [k for k in range(len(P[s][0])) if all(P[x][0][k] <= A for x in o)]
        k = min(K, key=lambda k: np.mean([P[x][1][k] for x in o]))
        out.append(f"fixed search copied to {s}: {S[SITE[s][0]][0][k]}, miss {P[s][0][k]:.3f}, {P[s][1][k]:.1f} readings (whole site)")
    (H / "summary.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    {"check": check, "run": run}[sys.argv[1]]()

"""MEASURED. PROTOCOL.md. python3 fresh.py rehearse | lock | open"""
import hashlib
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G22"))
import lag as K  # noqa: E402

G, Q, A, B = K.G, K.Q, K.A, 64
N = ["Lookup, leave-one-out", "Chosen fixed search", "Fixed order", "Lookup, split", "Kernel, leave-one-out"]
DATA = H.parents[1] / "history/Week1/data/Gathered_data_DEV"
FILES = [H / "PROTOCOL.md", H / "fresh.py"]
_T = {}


def digest():
    return "\n".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}" for f in FILES) + "\n"


def powers():
    """The only place where the powers of scenario 6 are read."""
    assert (H / "LOCK").read_text() == digest(), "protocol or code changed after the lock"
    g = lambda k: np.load(next(DATA.glob(f"scenario6_{k}_1-*.npy")))  # noqa: E731
    P, q, o = g("unit1_pwr_60ghz").astype(float), g("seq_index").ravel(), g("unit1_loc")[0][:2]
    xy = (g("unit2_loc")[:, :2] - o) * [111_320, 111_320 * np.cos(np.deg2rad(o[0]))]
    ok = np.isfinite(xy).all(1) & np.isfinite(P).all(1) & (P > 0).all(1)
    return xy[ok], P[ok], q[ok]


def pack(xy, P, q):
    a = np.arctan2(xy[:, 1], xy[:, 0])
    m = np.arctan2(np.sin(a).mean(), np.cos(a).mean())
    return dict(P=P, dB=10 * np.log10(P / P.max(1, keepdims=True)), a=np.degrees((a - m + np.pi) % (2 * np.pi) - np.pi), r=np.hypot(*xy.T),
                d=np.unique(q, return_inverse=True)[1], y=P.argmax(1), E=G.climb(P), slope=0.)


def data(key):
    """key: ('new', lag) or (tower, number of a random group of 12 drives)."""
    if key not in _T:
        if key[0] == "new":
            xy, P, q = powers()
            if key[1]:
                k, s = K.pairs(q, key[1])
                xy, P, q = xy[s], P[k], q[k]
            t, sites = pack(xy, P, q), list(K.SITE)
            fx = simple(P)
        else:
            f = G.site(key[0])
            u = np.random.default_rng([26, key[1]]).permutation(f["d"].max() + 1)[:12]
            i = np.flatnonzero(np.isin(f["d"], u))
            t = {k: v[i] if isinstance(v, np.ndarray) else v for k, v in f.items()}
            t["d"] = np.unique(t["d"], return_inverse=True)[1]
            fx, sites = tuple(v[:, i] for v in Q.fixed(key[0])[:2]), [s for s in K.SITE if s != K.OF[key[0]]]
        o = np.mean([np.mean([Q.fixed(v)[2] for v in K.SITE[s]], 0) for s in sites], 0)
        _T[key] = t, fx, o
    return _T[key]


def simple(P):
    """Miss and readings of the 925 searches for given powers, through the paper's own function."""
    old, k = G.site, "_new"
    G.site = lambda g: pack(np.ones((len(P), 2)), P, np.arange(len(P))) if g == k else old(g)
    try:
        return tuple(Q.R.simple(k)[1:3])
    finally:
        G.site = old


def length(bad):
    """Largest safe length: with 9 or 11 sweeps the 90% rank is the last one."""
    n = len(bad)
    assert int(np.ceil((1 - A) * (n + 1) - 1e-9)) == n
    return min(int((np.where(bad, np.arange(1, B + 1), 0).max(1) + 1).max()), B)


def one(key, k, s):
    t, (fm, fr), o = data(key)
    z, d = np.random.default_rng([2600, k, s]), t["d"]
    rows = [z.permutation(np.flatnonzero(d == i)) for i in range(d.max() + 1)]
    te, rest = rows[k][:10], [int(i) for i in z.permutation(len(rows)) if i != k]
    sw = np.concatenate([rows[i][:4] for i in rest])
    cal = np.array([rows[i][0] for i in rest])
    out, c = np.zeros((5, 2)), len(cal)
    src, h = K.X.C.dev(key[0]), K.X.C.SET["final 6"]["kernel"]

    def order(name, m, q):
        return G.ranking(G.kernel(h, src, t, m, q), h["stride"]) if name == "Kernel" else G.ranking(G.other(name, src, t, m, q), 1 if name == "Free" else 4)

    def put(j, bad_c, rk):
        bad, _, cost = K.X.walk(t["P"][te], t["E"][te], rk, t["P"][te])
        u = length(bad_c)
        out[j] = bad[:, u - 1].mean(), cost[:, u - 1].mean()

    walk = lambda q, rk: K.X.walk(t["P"][q], t["E"][q], rk, t["P"][q])[0]  # noqa: E731
    for j, name in ((0, "Lookup"), (4, "Kernel")):
        bad = np.concatenate([walk(cal[i:i + 1], order(name, sw[d[sw] != d[cal[i]]], cal[i:i + 1])) for i in range(c)])
        put(j, bad, order(name, sw, te))
    put(2, walk(cal, order("Free", sw, cal)), order("Free", sw, te))
    two = np.concatenate([rows[i][:12] for i in rest[:2]])
    put(3, walk(cal[2:], order("Lookup", two, cal[2:])), order("Lookup", two, te))
    est, rd = (fm[:, sw].mean(1) + o) / 2, fr[:, sw].mean(1)
    p = [int(np.where(rd <= n, est, np.inf).argmin()) if (rd <= n).any() else -1 for n in range(1, B)]
    bad = np.array([fm[i, cal] if i >= 0 else np.ones(c, bool) for i in p] + [np.zeros(c, bool)]).T
    u = length(bad)
    out[1] = (0, B) if u >= B else (fm[p[u - 1], te].mean(), fr[p[u - 1], te].mean())
    return out


def job(a):
    key, k, n = a
    return np.mean([one(key, k, s) for s in range(n)], 0)


def judge(Z):
    """Z: drive x arm x (miss, readings)."""
    m, se = Z[:, 0, 0].mean(), Z[:, 0, 0].std(ddof=1) / np.sqrt(len(Z))
    i = np.random.default_rng(26).integers(0, len(Z), (10000, len(Z)))
    v = 1 - Z[i, 0, 1].mean(1) / Z[i, 1, 1].mean(1)
    sv = 1 - Z[:, 0, 1].mean() / Z[:, 1, 1].mean()
    lo, hi = np.percentile(v, [2.5, 97.5])
    return m <= A + 2 * se, sv >= .1 and lo > 0, m, se, sv, lo, hi


def rehearse(groups=40, draws=10):
    L = ["MEASURED, used sites. Rehearsal: random groups of 12 drives"]
    with ProcessPoolExecutor(4) as ex:
        for g in K.OF:
            Z = np.array(list(ex.map(job, [((g, n), k, draws) for n in range(groups) for k in range(12)], chunksize=12))).reshape(groups, 12, 5, 2)
            J = [judge(z) for z in Z]
            M = Z.mean((0, 1))
            L.append(f"   {g}: " + ", ".join(f"{n} {M[i, 1]:.1f} ({100 * M[i, 0]:.1f}%)" for i, n in enumerate(N)) + f" | safe in {np.mean([j[0] for j in J]):.0%}, shorter in {np.mean([j[1] for j in J]):.0%}, both in {np.mean([j[0] and j[1] for j in J]):.0%} of groups; saving {np.median([j[4] for j in J]):.0%}, 80% range {np.percentile([j[4] for j in J], 10):.0%} to {np.percentile([j[4] for j in J], 90):.0%}")
            print(L[-1], flush=True)
    (H / "rehearsal.txt").write_text("\n".join(L) + "\n")


def lag_rule(xy, P, q):
    from scipy.stats import spearmanr
    a = np.arctan2(xy[:, 1], xy[:, 0])
    a = np.angle(np.exp(1j * (a - np.angle(np.mean(np.exp(1j * a))))))
    step = np.median([v for d in np.unique(q) for v in np.linalg.norm(np.diff(xy[q == d], axis=0), axis=1)])
    r = {l: abs(spearmanr(P.argmax(1)[k], a[s])[0]) for l in range(-20, 21) for k, s in [K.pairs(q, l)] if len(k) >= 200}
    b = max(r, key=r.get)
    return b, b * step, r[0], r[b], r[b] - r[0] > .01 and abs(b) * step >= 3


def report(ex, key):
    n = data(key)[0]["d"].max() + 1
    Z = np.array(list(ex.map(job, [(key, k, 100) for k in range(n)])))
    safe, short, m, se, sv, lo, hi = judge(Z)
    M = Z.mean(0)
    L = [f"   {x}: {M[i, 1]:.2f} readings, misses {100 * M[i, 0]:.1f}% (SE {100 * Z[:, i, 0].std(ddof=1) / np.sqrt(n):.1f})" for i, x in enumerate(N)]
    L += [f"   mark 1, safe: {'MET' if safe else 'NOT MET'} ({100 * m:.1f}%, limit {100 * (A + 2 * se):.1f}%)",
          f"   mark 2, shorter: {'MET' if short else 'NOT MET'} (saving {sv:+.1%} [{lo:+.1%}, {hi:+.1%}])",
          "   per drive, Lookup / fixed readings: " + " ".join(f"{a:.1f}/{b:.1f}" for a, b in Z[:, :2, 1]), "   per drive, Lookup misses: " + " ".join(f"{100 * v:.0f}%" for v in Z[:, 0, 0])]
    return Z, L


def open_():
    assert not (H / "summary.txt").exists(), "already run"
    xy, P, q = powers()
    b, mt, r0, r1, use = lag_rule(xy, P, q)
    L = [f"MEASURED. Scenario 6, one run. {len(P)} rows, {len(np.unique(q))} drives, distance {np.hypot(*xy.T).min():.0f} to {np.hypot(*xy.T).max():.0f} m",
         f"lag audit: best {b:+d} samples = {mt:+.1f} m, correlation {r0:.3f} -> {r1:.3f}, correction by rule: {'yes' if use else 'no'}", "PRIMARY, positions as recorded"]
    S = {}
    with ProcessPoolExecutor(4) as ex:
        S["raw"], x = report(ex, ("new", 0))
        L += x
        if use:
            S["corrected"], x = report(ex, ("new", b))
            L += ["SECONDARY, lag removed"] + x
    np.savez_compressed(H / "results.npz", **S)
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "rehearse":
        # the fixed-search table rebuilt from powers must equal the stored one
        a, b = simple(G.site("E")["P"]), Q.fixed("E")[:2]
        assert all(np.allclose(x, y) for x, y in zip(a, b))
        rehearse()
    elif m == "lock":
        (H / "LOCK").write_text(digest())
    else:
        open_()

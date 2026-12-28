"""PROTOCOL.md. python3 g41.py play net | play gp | score"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / d) for d in ("G39", "G36", "STRESS_G30", "G30", "G28", "G29", "G31")]
import stress as st  # noqa: E402

CUTS, KS, MS, MAIN = (0, .02, .05, .1, .2, .4), (8, 16, 32), (1, 4, 16, 64), (16, 16)
T, B, N, NOISE = 72, 4, 19, (1., .5)
TOWERS = [(c, t) for c in range(5) for t in range(3)]
LAB = [None] + [(k, m) for k in KS for m in MS]  # None: true labels
M = ("net0", "net1", "net2", "gp")


def data(x, s, kind):
    """Inputs of one tower; context as single noisy scans if kind is 'noisy' (as STRESS_G30 part B)."""
    t, cx, q, db, V = st.g30.inputs(*x, s)
    for j in range(8):
        u = st.noisy_context(t, cx[j], s, np.random.default_rng([52, *x, j])) if kind == "noisy" else t
        yield u, cx[j], q[j], db[j], V[j]


def net_search(net, b, V, h):
    """../G36/g36.py search(), but returns the served beam."""
    import g36
    import torch
    read, sb, sc = torch.zeros_like(V, dtype=torch.bool), [], []
    with torch.no_grad():
        for i in range(0, T + 1, B):
            z, s, y = net(dict(b, obs=read.float(), val=V * read))
            if i:
                sb.append(y.argmax(-1)), sc.append(torch.sigmoid(s))
            read = g36.choose(torch.softmax(torch.where(read, -1e9, z), -1), read, B, h)
    return torch.stack(sb, -1).cpu().numpy()[0], torch.stack(sc, -1).cpu().numpy()[0]


def gp_job(a):
    import g39
    x, s, kind = a
    R = [g39.search(256, (t, cx, q), V, np.tile(np.arange(256), (len(q), 1)), s, T, B) for t, cx, q, _, V in data(x, s, kind)]  # "good" is only looked up at the served beam
    np.savez(H / f"trace_gp_{x[0]}_{x[1]}_{s}_{kind}.npz", b=np.stack([r[0] for r in R]).astype(np.int16), p=np.stack([r[1] for r in R]))


def play(what):
    t0, J = time.time(), [(x, s, kind) for kind in ("noisy", "known") for s in NOISE for x in TOWERS]
    if what == "gp":
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(gp_job, J))
    else:
        import g36
        G, pack, _ = g36.world(256)
        h = g36.rule(256)
        for x, s, kind in J:
            if kind == "known" and x[1]:  # one tower per city is enough to compare with the stored traces
                continue
            R = [[], [], []]
            for t, cx, q, db, V in data(x, s, kind):
                b, _, v = pack(t, cx[None], q[None], db[None], V[None], s)
                for k, m in enumerate(G):
                    R[k].append(net_search(m, b, v, h))
            for k, r in enumerate(R):
                np.savez(H / f"trace_net{k}_{x[0]}_{x[1]}_{s}_{kind}.npz", b=np.stack([a[0] for a in r]).astype(np.int16), p=np.stack([a[1] for a in r]))
            if x == (0, 0):
                print(kind, s, round(time.time() - t0), "s", flush=True)
    print(what, round(time.time() - t0), "s")


def labels(D, scan, S, k, m, s, g):
    """D: true powers, scan: the scan of the fallback, S: user x served beams. Measured 'good' for S, number of beams read."""
    keep = np.zeros(D.shape, bool)
    np.put_along_axis(keep, np.argsort(-scan, 1)[:, :k], True, 1)
    np.put_along_axis(keep, S, True, 1)
    v = np.where(keep, D + s / np.sqrt(m) * g.standard_normal(D.shape), -np.inf)
    return v.max(1, keepdims=True) - np.take_along_axis(v, S, 1) <= 1, keep.sum(1)


def tower(a):
    """method x label x cut x (readings, true misses, fallback, slip, label beams), and the fallback alone: label x (readings, misses)"""
    import data as dat
    x, s, kind = a
    y = np.load(P2 / f"G28/matched/{st.CITIES[x[0]]}_{x[1]}_0.5.npz")
    db, pk = y["db"], dat.load(st.CITIES[x[0]], x[1], "gps3")["pk"][y["q"]].astype(float)
    Z = [np.load(H / f"trace_{m}_{x[0]}_{x[1]}_{s}_{kind}.npz") for m in M]
    Z = [(z["b"].astype(int), np.clip(z["p"].astype(float), 1e-6, 1 - 1e-6)) for z in Z]
    o, alone, g = np.zeros((len(M), len(LAB), len(CUTS), 5)), np.zeros((len(LAB), 2)), np.random.default_rng([61, *x])
    for j in range(8):
        D, r1 = db[j].astype(float), np.random.default_rng([62, *x, j])
        n = len(D)
        u = np.arange(n)
        # st.terminal() step by step, with the same random numbers
        scan = st.read(D, pk[j], s, r1)
        i8 = np.argsort(-scan, 1)[:, :st.T1[0]]
        bf = i8[u, st.read(np.take_along_axis(D, i8, 1), pk[j], s, r1, st.T1[1]).argmax(1)]
        F0, F1 = st.g29.shortlist(D, s, st.D_ERR / 2, st.D_ERR / 2, r1)[:2]
        P = [g.permutation(n) for _ in range(st.R)]
        good = D >= D.max(1, keepdims=True) - 1
        e = ~good[u, bf]
        for q, (b, p) in enumerate(Z):
            S, ok = np.c_[b[j], bf], good[u[:, None], b[j]]
            for li, lab in enumerate(LAB):
                L, cnt = (np.c_[ok, ~e], np.zeros(n)) if lab is None else labels(D, scan, S, *lab, s, np.random.default_rng([63, *x, j, q, li]))
                el = ~L[:, -1]
                for c, cut in enumerate(CUTS):
                    sc = np.log(p[j] / (1 - p[j])) - cut * B * np.arange(1, b.shape[2] + 1)
                    C, low = np.where(L[:, :-1], np.inf, sc).min(1), np.minimum.accumulate(sc, 1)
                    for i in P:
                        ca, te = i[:N], i[N:]
                        for al, w in ((0, st.D_ERR / .05), (1, 1 - st.D_ERR / .05)):
                            E = el[ca].sum()
                            if E > al:
                                r, f, k, sl = F1[te].astype(float), F0[te], np.zeros(len(te), int), 0.
                            else:
                                hit = low[te] < np.sort(C[ca][~el[ca]])[al - E]
                                k = np.where(hit.any(1), hit.argmax(1) + 1, 0)
                                r = np.where(k > 0, k * B, st.K + st.T1[0] * st.T1[1] + T)
                                a_ = np.where(k > 0, k - 1, b.shape[2])  # column of S that is served
                                f = np.where(k > 0, ~ok[te, np.maximum(k, 1) - 1], e[te])
                                sl = (f & L[te, a_]).mean()
                            o[q, li, c] += w / st.R / 8 * np.array([r.mean(), f.mean(), (k == 0).mean(), sl, cnt.mean()])
                            if q == 0 and c == 0:
                                t0 = E > al
                                alone[li] += w / st.R / 8 * np.array([F1[te].mean() if t0 else st.K + st.T1[0] * st.T1[1], F0[te].mean() if t0 else e[te].mean()])
    return o, alone


def score():
    Ls, out, g = ["SIMULATED, exploratory. 5 development cities, 15 towers, 256 beams, 4 per round. Readings (true misses), fallback share, slip"], {}, np.random.default_rng(0)
    # the new code against the stored traces
    for s in NOISE:
        d = []
        for x in TOWERS:
            db = np.load(P2 / f"G28/matched/{st.CITIES[x[0]]}_{x[1]}_0.5.npz")["db"]
            for m in M:
                f = H / f"trace_{m}_{x[0]}_{x[1]}_{s}_known.npz"
                if not f.exists():
                    continue
                z = np.load(f)
                if m == "gp":
                    y = np.load(P2 / f"G39/trace_dev_{x[0]}_{x[1]}_{s}_4.npz")
                    ok, p = np.stack([y[f"ok{j}"] for j in range(8)]), np.stack([y[f"p{j}"] for j in range(8)])
                else:
                    y = np.load(P2 / f"G36/trace_dev_v3_{m[3]}_{x[0]}_{x[1]}_{s}.npz")
                    ok, p = y["ok"], y["p"]
                d.append([((np.take_along_axis(db, z["b"].astype(int), 2) >= -1) != ok).mean(), np.abs(p - z["p"]).max()])
        Ls.append(f"check, {s} dB: {len(d)} stored traces, success marks that differ {np.max([v[0] for v in d]):.5f}, miss chance differs by at most {np.max([v[1] for v in d]):.1e}")
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(tower, [(x, s, "noisy") for s in NOISE for x in TOWERS]))
    A = np.stack([r[0] for r in R]).reshape(2, 5, 3, len(M), len(LAB), len(CUTS), 5)
    F = np.stack([r[1] for r in R]).reshape(2, 15, len(LAB), 2).mean(1)
    for si, s in enumerate(NOISE):
        Ls.append(f"\nnoise {s} dB, noisy context")
        for li, lab in enumerate(LAB):
            a = A[si, :, :, :, li]
            m = a.mean((0, 1))
            c = m[3, :, 0].argmin()
            nt, gp = a[:, :, :3, 3].mean(2), a[:, :, 3, c]
            v = []
            for _ in range(4000):
                y = g.integers(0, 5, 5)[:, None], g.integers(0, 3, (5, 3))
                v.append(1 - nt[..., 0][y].mean() / gp[..., 0][y].mean())
            t = nt.mean((0, 1))
            k = 0 if lab is None else lab[1]
            site = 25 * 256 + N * (T + 320 + k * t[4])
            Ls.append(f"{'true labels' if lab is None else f'k={lab[0]:2d} m={lab[1]:2d}':11s}{' <- main' if lab == MAIN else ''} net {t[0]:5.1f} ({100 * t[1]:.1f}%) runs {m[:3, 3, 0].round(1)} fallback {100 * t[2]:.1f}% slip {100 * t[3]:.2f}% worst tower {100 * nt[..., 1].max():.1f}% | GP-EI cut {CUTS[c]} {m[3, c, 0]:5.1f} ({100 * m[3, c, 1]:.1f}%) fallback {100 * m[3, c, 2]:.1f}% | net saves {1 - t[0] / m[3, c, 0]:+.1%} [{np.quantile(v, .025):.1%}, {np.quantile(v, .975):.1%}]"
                      f" | label beams {t[4]:.1f}, site cost {site:.0f}, fallback alone {F[si, li, 0]:.0f} ({100 * F[si, li, 1]:.1f}%), paid back after {site / (F[si, li, 0] - t[0]):.0f} users")
        a, b = [A[si][:, :, :3, i, 3, 0].mean() for i in (0, LAB.index(MAIN))]
        mi = A[si][:, :, :3, LAB.index(MAIN), 3, 1].mean()
        Ls.append(f"mark 1 (misses at most 10%): {mi <= .1}; mark 2 (at most 10% more readings than with true labels): {b / a - 1:+.1%} {b <= 1.1 * a}")
    np.savez(H / "table.npz", A=A, F=F)
    (H / "summary.txt").write_text("\n".join(Ls) + "\n")
    print("\n".join(Ls))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])

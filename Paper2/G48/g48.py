"""MEASURED. PROTOCOL.md. python3 g48.py cpu | count | net <4|1> [splits] [sites] | check | score | time <cpu|gpu> | ordertest | order | orderscore | table | extra
(a) the same frozen searches of ../G37, ../G39, ../G46 and ../G22, played again; the loss of the served beam is kept. (b) computing time. (c) BeamCount in recorded order, windows of ../G44."""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

if sys.argv[1:2] == ["time"]:
    os.environ.update({k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")})
import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
SITES = ("A", "B", "E", "F", "H", "C1", "C2")
B, NS, T = 64, 100, 48
KEYS = ("net4", "ei4", "net1", "count1", "ei1", "list", "oneround", "fixed")
NAMES = dict(net4="Network, 4 per round", ei4="GP-EI, 4 per round", net1="Network, 1 per round", count1="BeamCount, 1 per round", ei1="GP-EI, 1 per round", list="Best list, with climb", oneround="List read in one round", fixed="Fixed search", full="Full scan")
SNR, SHARE, RHO, READ = (1., 100.), (.05, .2, .5), (0, 14), (1, 2)
six = lambda v: np.concatenate([v[:5], v[5:].mean(0, keepdims=True)])  # noqa: E731


def path(*d):
    sys.path[1:1] = [str(P2 / x) for x in d]


def ei_cut():
    return json.load(open(P2 / "G39/cut64.json"))


def line(p, cut, b):
    p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p)) - cut * b * np.arange(1, p.shape[-1] + 1)


def served(D, dB, p, cut, b):
    """dB: recorded dB of the beam it would serve, user x round. Loss, readings, rounds of the test users; stop rule of data64.stop()."""
    ok, s = dB >= -1, line(p, cut, b)
    lam = np.sort(np.where(ok[:19], np.inf, s[:19]).min(1))[1]
    go = s[19:] < lam
    k = np.where(go.any(1), go.argmax(1), -1)
    o = np.stack([np.where(k < 0, 0., -dB[19:][np.arange(len(k)), k]), np.where(k < 0, B, (k + 1) * b), np.where(k < 0, B // b, k + 1)])
    m, r, d = D.stop(ok, p, cut, b)
    assert np.array_equal(m, o[0] > 1) and np.array_equal(r, o[1]) and np.array_equal(d, o[2])
    return o


def beamcount():
    """rival64.run() that returns the recorded dB of the served beam (or whatever t["dB"] is) in place of success."""
    path("G33")
    import rival64 as R
    s = (P2 / "G33/rival64.py").read_text()
    old = 'torch.tensor(t["dB"] >= -1, device=DEV)'
    assert s.count(old) == 1
    n = {"__name__": "g48_count"}
    exec(compile(s.replace(old, 't["dB"] if hasattr(t["dB"], "stamp") else f32(t["dB"])'), "g48_count", "exec"), n)
    h, C, m = R.frozen()
    C = {**C}

    def f(t, b):
        dB, F = n["run"](h, C, t, b)
        return dB, R.chance(m, F).astype(np.float32)
    f.run, f.m, f.R = (lambda t, b: n["run"](h, C, t, b)), m, R
    return f


# ---------------------------------------------------------------- (a) replay
def cpujob(a):
    what, g = a
    o = []
    if what == "fixed":  # own process: ../G22 and ../G37 both repair scenario 3 and must not be loaded together
        path("G27")
        import rest as R
        import re
        Q, G = R.Q, R.G
        t, (m, r, _), names = G.site(g), Q.fixed(g), G.simple(g)[0]
        assert "g37" not in sys.modules

        def count(s):  # as ../G27/rounds.py
            if s.endswith("halving"):
                h, n = -(-int(re.match(r"s(\d+)o", s)[1]) // 2), 2
                while h > 1:
                    h, n = -(-h // 2), n + 1
                return n
            return 1 if s.endswith("win0") else 2
        for s in range(NS):
            c, ca, te, w = R.split6(g, 1301, s)
            p = Q.path(g, c)
            n = Q.quant(np.where(np.array([m[k, ca] if k >= 0 else np.ones(19, bool) for k in p]), np.arange(1, B)[:, None], 0).max(0) + 1)
            k, e = (p[n - 1] if n < B else None), np.ones(len(te))
            o.append(np.stack([0 * e, B * e, e]) if n >= B else np.stack([-10 * np.log10(R.served(g)[k, te]), r[k, te], count(names[k]) * e]))
        return save(what, g, o)
    path("G37")
    import g37
    if what in ("ei4", "ei1"):
        path("G39")
        import g39
        b = int(what[-1])
        for j in range(NS):
            t = g37.D.measured(g, g37.src(g), j)[0]
            o.append(served(g37.D, *g39.search(64, (t,), t["V"], t["dB"], 0., T, b), ei_cut(), b))
        return save(what, g, o)
    path("G46")  # list and list without climb, settings "old" as in the paper
    import rounds as L6
    G = g37.M.G
    h = json.load(open(P2 / "G13/tuned.json"))[g if g in g37.M.DEV else "final 6"]["kernel"]
    t, one = G.site(g), []
    for s in range(NS):
        m, ca, te, w = g37.M.split6(g, 1301, s)
        q = np.r_[ca, te]
        P, E = t["P"][q], t["E"][q]
        R = G.ranking(G.kernel(h, g37.src(g) if g in g37.M.DEV else g37.M.DEV, t, m, q), h["stride"])
        i, dB = np.arange(len(q)), 10 * np.log10(P / P.max(1, keepdims=True))
        v = np.take_along_axis(P, R, 1)
        b = np.take_along_axis(R, np.maximum.accumulate(np.where(v == np.maximum.accumulate(v, 1), np.arange(B), 0), 1), 1)
        for up, out in ((True, o), (False, one)):
            e = np.take_along_axis(E, b, 1) if up else b
            bad = np.take_along_axis(P, e, 1) < P.max(1, keepdims=True) * 10 ** -.1
            n = int(np.sort(np.where(bad[:19], np.arange(1, B + 1), 0).max(1) + 1)[17])
            x, y = G.safe(P, E, R, up)
            u = np.ones(len(te))
            out.append(np.stack([-dB[i, e[:, n - 1]][19:], y, L6.rounds(P[19:], R[19:], n) if up else u]) if n <= B else np.stack([0 * u, y, u]))
            assert np.array_equal(x, out[-1][0] > 1 + 1e-9), (g, s, up)
    save("list", g, o)
    return save("oneround", g, one)


def save(k, g, o):
    """per split: search run x (loss in recorded dB, readings, rounds) x test user"""
    np.savez_compressed(H / f"play_{k}_{g}.npz", **{str(j): np.float32(v if v.ndim == 3 else v[None]) for j, v in enumerate(o)})
    print(k, g, flush=True)


def net(b, ns=NS, sites=SITES):
    import torch
    path("G36", "G37")
    import g37
    import g36
    N, pack, _ = g36.world(64)
    h, t0 = g36.rule(64) if b == 4 else g36.OLD, time.time()
    US = ("r", "ang")
    size = lambda n: next(v for v in (8, 16, 32, 64, 128, 256, 512, 1024, 2048, 3000, 4096) if v >= n)  # noqa: E731  few shapes: each new one is compiled for the GPU

    def group(ts, i):
        """Tasks side by side; user rows i[j] of task j, padded with row 0 of that choice."""
        n = max(map(len, i)) if len(i[0]) == 19 else size(max(map(len, i)))
        X = [pack(t | {k: t[k][np.r_[v, np.repeat(v[:1], n - len(v))]] for k in ("r", "a", "V", "dB")}) for t, v in zip(ts, i)]
        return {k: torch.cat([x[0][k] for x in X]) for k in X[0][0]}, *(torch.cat([x[q] for x in X]) for q in (1, 2))
    for g in sites:
        res, j = [], 0
        while j < ns:
            t = g37.D.measured(g, g37.src(g), j)[0]
            S = min(ns - j, max(1, 3000 // len(t["r"])), 25)
            ts = [t] + [g37.D.measured(g, g37.src(g), j + k)[0] for k in range(1, S)]
            nt = [len(t["r"]) - 19 for t in ts]
            c, e = group(ts, [np.arange(19)] * S), group(ts, [np.arange(19, 19 + n) for n in nt])
            out = [np.zeros((3, 3, n)) for n in nt]
            for q, m in enumerate(N):
                ok, p = g36.search(m, *c, b, T, h)
                lam = np.sort(np.where(ok, np.inf, line(p, .05, b)).min(2), 1)[:, 1]
                I = [np.arange(n) for n in nt]
                for v in out:
                    v[q] = np.array([0, B, B // b])[:, None]  # not stopped: all beams are read
                x, dB, V = dict(e[0]), e[1], e[2]
                read = torch.zeros_like(dB, dtype=torch.bool)
                with torch.no_grad():
                    for i in range(T // b + 1):
                        z, s, y = m(dict(x, obs=read.float(), val=V * read))
                        if i:
                            s = torch.sigmoid(s).cpu().numpy().astype(float)
                            d = dB.gather(2, y.argmax(-1, keepdim=True))[..., 0].cpu().numpy()
                            s = np.clip(s, 1e-6, 1 - 1e-6)
                            go = np.log(s / (1 - s)) - .05 * b * i < lam[:, None]
                            keep = []
                            for k, a in enumerate(I):
                                f = go[k, :len(a)]
                                out[k][q][:, a[f]] = np.stack([-d[k, :len(a)][f], np.full(f.sum(), i * b), np.full(f.sum(), i)])
                                keep.append(np.flatnonzero(~f)), I.__setitem__(k, a[~f])
                            w = max(map(len, keep))
                            if not w or i == T // b:
                                break
                            w = size(w)
                            u = torch.as_tensor(np.stack([np.r_[a, np.zeros(w - len(a), int)] for a in keep]), device=dB.device)
                            U = u[..., None].expand(-1, -1, B)
                            x.update({k: x[k].gather(1, u) for k in US})
                            dB, V, read, z = dB.gather(1, U), V.gather(1, U), read.gather(1, U), z.gather(1, U)
                        read = g36.choose(torch.softmax(torch.where(read, -1e9, z), -1), read, b, h)
            res += out
            torch.mps.empty_cache()
            j += S
        save(f"net{b}", g, res)
        print(b, g, round(time.time() - t0), "s", flush=True)


def weights():
    path("G37")
    import g37
    return {g: [g37.D.measured(g, g37.src(g), j)[1] for j in range(NS)] for g in SITES}


def check(keys=KEYS, sites=SITES):
    """Weighted misses and readings of the replay against the stored values, per site and training run; and user by user against the stored traces of the network."""
    W, L, bad = weights(), [], False
    path("G37")
    import g37
    T37, T39, T46, T22, R33 = np.load(P2 / "G37/table.npz"), np.load(P2 / "G39/table64.npz"), np.load(P2 / "G46/rounds.npz")["R"], np.load(P2 / "G22/results.npz"), {}
    for k in keys:
        for i, g in enumerate(sites):
            z = np.load(H / f"play_{k}_{g}.npz")
            n = len(z.files)
            m = np.array([[[((v[0] > 1 + 1e-9) * w).sum(), (v[1] * w).sum(), (v[2] * w).sum()] for v in z[str(j)].astype(float)] for j, w in zip(range(n), W[g])]).mean(0)  # run x 3
            R33[k, g] = m
        if k.startswith("net") or k == "count1":
            same, tot, s = 0, 0, []
            for g in sites:
                z, y = np.load(H / f"play_{k}_{g}.npz"), np.load(P2 / f"G37/trace_{k}_{g}.npz")
                v = np.zeros((len(z.files), len(z["0"]), 3))
                for j in range(len(z.files)):
                    for r in range(len(z["0"])):
                        a = np.array(g37.D.stop(y[f"ok{j}"][r], y[f"p{j}"][r], .02 if k == "count1" else .05, int(k[-1])), float)
                        same += (a[1] == z[str(j)][r][1]).sum()
                        tot += len(a[0])
                        v[j, r] = (a * W[g][j]).sum(1)
                s.append(v.mean(0))
            d = abs(np.array([R33[k, g] - s[i] for i, g in enumerate(sites)]).mean(1)) if k != "count1" else abs(np.array([R33[k, g] - s[i] for i, g in enumerate(sites)])[:, 0])
            lim, extra = (.003, .05) if k != "count1" else (1e-6, 1e-6), f"; same number of readings for {same / tot:.4%} of {tot} user plays"
            if len(sites) == 7 and n == NS:
                t = six(np.array([R33[k, g].mean(0) for g in SITES])) - T37[k][:, :, 0].mean(1)
                extra += f"; against the table of G37 {abs(t).max():.1e}"
        else:
            A = six(np.array([R33[k, g].mean(0) for g in SITES]))
            S = T39[k][:, 0].mean(1) if k[:2] == "ei" else T46[1, :, int(k == "oneround")] if k != "fixed" else six(np.array([np.r_[T22[f"split_{g}"][:, 3].mean(0), A[0, 2]] for g in SITES]))
            d, lim, extra = abs(A - S)[:, :3 if k != "fixed" else 2], (1e-6, 1e-6), " (G22)" if k == "fixed" else ""
        f = d[:, 0].max() <= lim[0] and d[:, 1].max() <= lim[1]
        bad |= not f
        L.append(f"  {k:9s} {n} splits: largest difference by site, misses {d[:, 0].max():.1e}, readings {d[:, 1].max():.1e}{extra}: {'ok' if f else 'FAILED'}")
    print("\n".join(L))
    return L, bad


def rates(v):
    """v: 3 x users. dB reading x SNR x share x rho x user"""
    return np.array([[[[np.maximum(1 - x * (v[1] + r * v[2]) / B, 0) * np.log2(1 + q * 10 ** (-a * v[0] / 10)) for r in RHO] for x in SHARE] for q in SNR] for a in READ])


def score():
    L0, bad = check()
    assert not bad, "check failed, nothing is scored"
    W, X, Y = weights(), {}, {}
    full = np.array([[[[max(1 - x * (B + r) / B, 0) * np.log2(1 + q) for r in RHO] for x in SHARE] for q in SNR] for a in READ])
    for k in KEYS:
        M, Q = [], []
        for g in SITES:
            z = np.load(H / f"play_{k}_{g}.npz")
            a, c, big = [], [], []
            for j in range(len(z.files)):
                w = W[g][j]
                for v in z[str(j)].astype(float):
                    s = np.argsort(v[0])
                    miss = v[0] > 1 + 1e-9
                    a.append([(w * v[0]).sum(), v[0][s][min(np.searchsorted(np.cumsum(w[s]), .95), len(s) - 1)], (w * v[0] * miss).sum(), (w * miss).sum(), (w * (v[0] > 3)).sum(), (w * v[1]).sum(), (w * v[2]).sum()])
                    c.append((rates(v) * w).sum(-1))
            M.append(np.mean(a, 0)), Q.append(np.mean(c, 0))
        X[k], Y[k] = six(np.array(M)), six(np.array(Q))
    X["full"], Y["full"] = np.tile([0, 0, 0, 0, 0, B, 1.], (6, 1)), np.repeat(full[None], 6, 0)
    L = ["MEASURED powers, rates from a MODEL. Exploratory. Sites A B E F H C, 25 + 19 sweeps, 100 random splits, scenario 3 repaired. PROTOCOL.md (a)", "Check of the replay against stored values:"] + L0
    L += ["", "Loss of the served beam in recorded dB (twice as much in power if the recorded values are amplitudes). Mean of six sites; by site in brackets"]
    for k in KEYS:
        m = X[k]
        L.append(f"  {NAMES[k]:23s} mean loss {m[:, 0].mean():.3f} {m[:, 0].round(2)} | 95% point {m[:, 1].mean():.2f} {m[:, 1].round(2)} | misses {100 * m[:, 3].mean():.1f}%, their mean loss {m[:, 2].sum() / m[:, 3].sum():.2f} {(m[:, 2] / m[:, 3]).round(1)} | worse than 3 dB {100 * m[:, 4].mean():.2f}% {(100 * m[:, 4]).round(1)} | readings {m[:, 5].mean():.2f} rounds {m[:, 6].mean():.2f}")
    for ref in ("full", "fixed", "list", "ei4"):
        L.append(f"\nRate against: {NAMES[ref]} (ratio of six-site means; in brackets worst and best site). Columns: share x of the interval that 64 readings take, 5, 20, 50%")
        for a, rd in enumerate(READ):
            for q, s in enumerate(SNR):
                for r, rho in enumerate(RHO):
                    L.append(f" recorded dB = {rd} dB power, SNR {10 * np.log10(s):.0f} dB, a round costs {rho} readings")
                    for k in (*KEYS, "full"):
                        if k != ref:
                            u, v = Y[k][:, a, q, :, r], Y[ref][:, a, q, :, r]
                            e = u / v - 1
                            L.append(f"   {NAMES[k]:23s} " + "  ".join(f"{100 * (u[:, x].mean() / v[:, x].mean() - 1):+6.1f}% [{100 * e[:, x].min():+.1f}, {100 * e[:, x].max():+.1f}] better at {(e[:, x] > 0).sum()}" for x in range(3)))
    np.savez(H / "table.npz", **{f"loss_{k}": v for k, v in X.items()}, **{f"rate_{k}": v for k, v in Y.items()})
    (H / "summary_rate.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def table():
    """tab_rate.tex of the paper, the ranges quoted in its text, and summary.txt"""
    z = np.load(H / "table.npz")
    X, Y = ({k: z[f"{a}_{k}"] for k in (*KEYS, "full")} for a in ("loss", "rate"))
    ch = lambda k, ref, a, q, x, r: 100 * (Y[k][:, a, q, x, r].mean() / Y[ref][:, a, q, x, r].mean() - 1)  # noqa: E731
    f = lambda v: f"${v:+.1f}$" if abs(v) >= .05 else "$0.0$"  # noqa: E731
    T = [r"\begin{tabular}{@{}lrrrrrrrrr@{}}", r"\toprule", r"& \multicolumn{3}{c}{Loss} & \multicolumn{3}{c}{Rate (\%), rounds} & \multicolumn{3}{c@{}}{Rate (\%), a round} \\",
         r"& Mean & Miss & $>3$ & \multicolumn{3}{c}{are free} & \multicolumn{3}{c@{}}{costs 14 readings} \\ \cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(l){8-10}",
         r"Search & (dB) & (dB) & (\%) & 5\% & 20\% & 50\% & 5\% & 20\% & 50\% \\", r"\midrule"]
    S = dict(net4="Network, 4", ei4="GP-EI, 4", net1="Network, 1", count1="BeamCount, 1", ei1="GP-EI, 1", list="Best list", oneround="One-round list", fixed="Fixed search", full="Full scan")
    for k in (*KEYS, "full"):
        m = X[k]
        a = [f"{m[:, 0].mean():.2f}", f"{m[:, 2].sum() / m[:, 3].sum():.1f}", f"{100 * m[:, 4].mean():.1f}"] if k != "full" else ["0", "--", "0"]
        T.append(f"{S[k]} & " + " & ".join(a + ([f(ch(k, "fixed", 1, 0, x, r)) for r in (0, 1) for x in range(3)] if k != "fixed" else ["--"] * 6)) + r" \\")
    T += [r"\bottomrule", r"\end{tabular}"]
    (P2.parent / "paper/unseen/tab_rate.tex").write_text("\n".join(T) + "\n")
    L = ["Smallest and largest change of the mean rate over both readings of the recorded dB and both SNR, by share x = 5, 20, 50%"]
    for ref in ("full", "fixed", "list", "ei4"):
        for r, rho in enumerate(RHO):
            for k in KEYS:
                if k != ref:
                    L.append(f"  {NAMES[k]:23s} against {NAMES[ref]:21s} round costs {rho:2d}: " + "  ".join(f"[{min(v):+.1f}, {max(v):+.1f}]" for v in ([ch(k, ref, a, q, x, r) for a in (0, 1) for q in (0, 1)] for x in range(3))))
    (H / "summary_range.txt").write_text("\n".join(L) + "\n")
    parts = [("(a) loss and rate", "summary_rate.txt"), ("(a) ranges over the four cases", "summary_range.txt"), ("(b) computing time per feedback round and user, Apple M1", "time_cpu.txt"), ("", "time_gpu.txt"), ("(c) recorded order", "summary_order.txt")]
    (H / "summary.txt").write_text("\n".join(f"{a}\n{(H / b).read_text()}" for a, b in parts))
    print("\n".join(T + L))


def extra():
    """Numbers the reviewers asked for, from stored files only: rate against the one-round list and the best other search, intervals with sites redrawn, share of users by rounds, recorded order without site F."""
    z, ix = np.load(H / "table.npz"), np.random.default_rng(0).integers(0, 6, (4000, 6))
    Y, W, L = {k: z[f"rate_{k}"] for k in (*KEYS, "full")}, weights(), ["Added 2026-12-29 after the results. Rates from a MODEL, shares and misses MEASURED. x = 5, 20, 50%; four cases: recorded dB = 1 or 2 dB power, SNR 0 or 20 dB"]
    ch = lambda k, ref, a, q, x, r: 100 * (Y[k][:, a, q, x, r].mean() / Y[ref][:, a, q, x, r].mean() - 1)  # noqa: E731
    four = [(a, q) for a in (0, 1) for q in (0, 1)]
    for r, rho in enumerate(RHO):
        for ref in ("oneround", "fixed"):
            for x, s in enumerate(SHARE):
                v = []
                for a, q in four:
                    u, w = (Y[k][:, a, q, x, r][ix].mean(1) for k in ("net4", ref))
                    v.append("{:+.2f} [{:.2f}, {:.2f}] more at {} sites".format(ch("net4", ref, a, q, x, r), *np.percentile(100 * (u / w - 1), [2.5, 97.5]), (Y["net4"][:, a, q, x, r] > Y[ref][:, a, q, x, r]).sum()))
                L.append(f"  network 4 against {NAMES[ref]}, round costs {rho}, x {s}: " + "; ".join(v))
        for x, s in enumerate(SHARE):
            b = [max((k for k in Y if k != "net4"), key=lambda k: Y[k][:, a, q, x, r].mean()) for a, q in four]
            L.append(f"  network 4 against the best other search, round costs {rho}, x {s}: " + "; ".join(f"{ch('net4', k, a, q, x, r):+.2f} ({k})" for k, (a, q) in zip(b, four)))
    for k in ("net4", "ei4"):
        R = []
        for g in SITES:
            t = np.load(H / f"play_{k}_{g}.npz")
            R.append(np.mean([[(w * f).sum() for f in (v[2] == 1, v[2] == 2, v[2] > 2)] for j, w in enumerate(W[g]) for v in t[str(j)]], 0))
        L.append(f"  {NAMES[k]}: share of users served after 1, 2, more rounds {six(np.array(R)).mean(0).round(3)}; after 1 by site {six(np.array(R))[:, 0].round(2)}")
    n, e, g_ = np.load(P2 / "G44/net.npz"), np.load(P2 / "G44/gp.npz"), np.random.default_rng(0)
    for i, a in ((0, "never"), (2, "every drive")):
        M, E = ([100 * t[g][:, :, :, i, 0].mean((0, 1)) for g in SITES] for t in (n, e))
        D, o = [x - y for x, y in zip(M, E)], [0, 1, 2, 4, 5]
        bs = np.array([six(np.array([d[g_.integers(0, len(d), len(d))].mean() for d in D])) for _ in range(4000)])
        f = lambda v: six(np.array([x.mean() for x in v]))  # noqa: E731
        for s, c in (("six sites", range(6)), ("without site F", o)):
            L.append(f"  recorded order, {a}, {s}: network {f(M)[c].mean():.2f}, GP-EI {f(E)[c].mean():.2f}, difference {f(D)[c].mean():.2f} [{', '.join(f'{v:.2f}' for v in np.percentile(bs[:, c].mean(1), [2.5, 97.5]))}], drives redrawn; later drives {[len(d) for d in D]}")
    (H / "summary_extra.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


# ---------------------------------------------------------------- (b) time
class Stamp:
    """Stands in for the truth inside the frozen loops, which ask for it once per round: the gaps are full rounds."""
    stamp = True

    def __init__(self, x):
        self.x, self.t = x, []

    def __getitem__(self, i):
        self.t.append(time.perf_counter())
        return self.x[i]


def clock(dev):
    import torch
    if dev == "cpu":
        torch.backends.mps.is_available = lambda: False
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    path("G36", "G37", "G39")
    import g37
    import g36
    N, pack, _ = g36.world(64)
    h, D = g36.rule(64), g37.D
    U = [(D.measured(g, g37.src(g), j)[0], 19 + j) for g in SITES for j in range(6)]  # 42 users
    U = [t | {k: t[k][i:i + 1] for k in ("r", "a", "V", "dB")} for t, i in U]
    O, load = {}, os.getloadavg()

    def network(m, t, o, first):
        b, _, V = pack(t)
        read = torch.zeros_like(V, dtype=torch.bool)
        with torch.no_grad():
            z = m(dict(b, obs=read.float(), val=V * read))[0]
            read = g36.choose(torch.softmax(torch.where(read, -1e9, z), -1), read, 4, h)
            for i in range(1, 13):
                read.cpu()
                t0 = time.perf_counter()  # the readings are in: judge, choose the beam to serve and the next four
                z, s, y = m(dict(b, obs=read.float(), val=V * read))
                read = g36.choose(torch.softmax(torch.where(read, -1e9, z), -1), read, 4, h)
                p = min(max(float(torch.sigmoid(s)), 1e-6), 1 - 1e-6)
                int(y.argmax()), np.log(p / (1 - p)) - .2 * i, read.cpu()
                o.append(time.perf_counter() - t0)
    for q in range(2):  # first pass warms up
        o = []
        for t in U:
            network(N[0], t, o, q)
    O[f"Network, 4 per round, {'CPU' if dev == 'cpu' else 'GPU'}"] = o
    if dev == "cpu":
        import g39
        import pickle
        f = beamcount()
        prior = g39.fit.world(64)[0]
        he, me = pickle.load(open(P2 / "G39/ei64.pkl", "rb"))
        for b in (4, 1):
            for nm in ("GP-EI", "BeamCount"):
                for q in range(2):
                    o, st = [], []
                    for t in U:
                        t0 = time.perf_counter()
                        if nm == "GP-EI":
                            s = Stamp(t["dB"])
                            Z, ep, e = prior(t)
                            _, F = g39.ei.gp(he, Z, ep, t["V"], s, 0., T, b, e)
                            m, F = me, F[0]
                        else:
                            s = Stamp(torch.tensor(t["dB"]))
                            _, F = f.run(t | dict(dB=s), b)
                            m, F = f.m, F[0]
                        st.append(s.t[0] - t0)
                        for i, d in enumerate(np.diff(s.t)):
                            t0 = time.perf_counter()
                            p = min(max(float(m.predict_proba(F[i:i + 1])[0, 1]), 1e-6), 1 - 1e-6)
                            np.log(p / (1 - p))
                            o.append(d + time.perf_counter() - t0)
                O[f"{nm}, {b} per round, CPU"] = o
                O[f"{nm}, {b} per round, CPU, preparation and first round, once per user, without the stop score"] = st
    L = [f"  {k}: median {1e3 * np.median(v):.2f} ms, 95% point {1e3 * np.quantile(v, .95):.2f} ms, {len(v)} values" for k, v in O.items()]
    L.append(f"  ({dev}: load average before the run {load[0]:.1f}, after {os.getloadavg()[0]:.1f}, torch threads {torch.get_num_threads()})")
    np.savez(H / f"time_{dev}.npz", **{k: np.array(v) for k, v in O.items()})
    (H / f"time_{dev}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


# ---------------------------------------------------------------- (c) recorded order
_F = {}


def orderjob(a):
    g, s, dev = a
    import torch
    if dev == "cpu":
        torch.backends.mps.is_available = lambda: False  # small batches: the processor is faster
    torch.set_num_threads(1)
    path("G44")
    import g44
    if dev == "gp":  # test of this harness with the search of ../G44
        return g44.gpjob((g, s))
    if not _F:
        _F["f"] = beamcount()
    o = []
    for c, ca, te in g44.sets(g, s):
        v = served(g44.D, *_F["f"](g44.task(g, c, ca, te), 1), .02, 1)
        assert v.shape[1] == len(te)
        o.append([(v[0] > 1).mean(), v[1].mean(), v[2].mean(), v[0].mean()])
    return np.array(o)


def order():
    """(c): draw x 1 x drive x arm x (miss, readings, rounds, loss), as gp.npz of ../G44"""
    draws = lambda g: 4 if g == "H" else 10  # noqa: E731
    J = [(g, s, "cpu") for g in SITES for s in range(draws(g))]
    with ProcessPoolExecutor(3) as ex:
        R = list(ex.map(orderjob, J))
    np.savez(H / "order.npz", **{g: np.stack([r for x, r in zip(J, R) if x[0] == g]).reshape(draws(g), 1, -1, 4, 4) for g in SITES})


def ordertest():
    y = np.load(P2 / "G44/gp.npz")["A"][0, 0]
    d = abs(orderjob(("A", 0, "gp")).reshape(y.shape) - y).max()
    print("windows and GP-EI of ../G44, site A, first draw: largest difference from the stored values", d)


def orderscore():
    ARMS = ("never", "calibration only", "every drive", "every 4th drive")
    c, n, e = (np.load(x) for x in (H / "order.npz", P2 / "G44/net.npz", P2 / "G44/gp.npz"))
    L, X = ["MEASURED, exploratory, recorded order, sites A B E F H C. Design of ../G44; BeamCount with one beam per round added. Limit 12% misses at five of six sites, with one new sweep per drive"], {}
    for nm, z in (("BeamCount, 1 per round", c), ("network, 4 per round (G44)", n), ("GP-EI, 4 per round (G44)", e)):
        for i, a in enumerate(ARMS):
            v = X[nm, a] = six(np.array([z[g][:, :, :, i].mean((0, 1, 2)) for g in SITES]))
            L.append(f"  {nm:27s} {a:17s} misses {(100 * v[:, 0]).round(1)} mean {100 * v[:, 0].mean():.1f} within 12% at {(v[:, 0] <= .12).sum()} of 6, within 10% at {(v[:, 0] <= .1).sum()} | readings {v[:, 1].round(1)} mean {v[:, 1].mean():.2f} | rounds {v[:, 2].mean():.2f}" + (f" | mean loss {v[:, 3].mean():.2f} dB" if v.shape[1] > 3 else ""))
    v = X["BeamCount, 1 per round", "every drive"]
    L.append("  SE over later drives, BeamCount, every drive: " + str((100 * np.array([c[g][:, :, :, 2, 0].mean((0, 1)).std(ddof=1) / c[g].shape[2] ** .5 for g in SITES])).round(1)) + " (C1 and C2 apart); later drives " + str([c[g].shape[2] for g in SITES]))
    k = (v[:, 0] <= .12).sum()
    L.append(f"LIMIT: {k} of 6 -> {'MET' if k >= 5 else 'FAILED'}")
    f = np.load(P2 / "G22/results.npz")
    r = six(np.array([f[f"roll1_{g}"][:, :, 2, 1].mean() for g in SITES]))
    L.append(f"  one new sweep (64 readings) repaid against the renewed fixed search after {(64 / (r - v[:, 1])).round(0)} requests by site, mean {64 / (r - v[:, 1]).mean():.0f}")
    (H / "summary_order.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    t0, w = time.time(), sys.argv[1]
    if w == "cpu":
        with ProcessPoolExecutor(1, max_tasks_per_child=1) as ex:  # apart, see cpujob()
            list(ex.map(cpujob, [("list", g) for g in SITES] + [("fixed", g) for g in SITES]))
        with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex:
            list(ex.map(cpujob, [(f"ei{b}", g) for b in (4, 1) for g in SITES]))
    elif w == "count":
        path("G37")
        import g37
        f = beamcount()
        for g in sys.argv[2].split(",") if len(sys.argv) > 2 else SITES:
            save("count1", g, [served(g37.D, *f(g37.D.measured(g, g37.src(g), j)[0], 1), .02, 1) for j in range(NS)])
            print(round(time.time() - t0), "s", flush=True)
    elif w == "net":
        net(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else NS, sys.argv[4].split(",") if len(sys.argv) > 4 else SITES)
    elif w == "check":
        check(*(v.split(",") for v in sys.argv[2:]))
    elif w == "time":
        clock(sys.argv[2])
    else:
        globals()[w]()
    print(" ".join(sys.argv[1:]), round(time.time() - t0), "s", file=sys.stderr)

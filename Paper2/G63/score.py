"""summary.txt and table.npz from the stored outputs. python3 score.py"""
import json
from pathlib import Path

import numpy as np

import g63 as M

H, P2, Q, X = M.H, M.P2, M.Q, M.X
L, o = ["MEASURED, post hoc, Site 6 with mirrored directions (old) and right ones (new). misses % / readings / rounds"], {}
S, cpu = Q.g44.SITES, np.load(H / "cpu.npz")
RULE = ("local", "copied 10%", "copied 5%", "copied 2%", "copied 1%", "local, smallest")
six = X.six


def recorded(m, g, z, pre, lam, runs):
    """rules x arm x (miss, readings, rounds)"""
    ok, s, n = z[f"{pre}ok_{g}"], Q.score_(z[f"{pre}p_{g}"], Q.CUT[m]), z[f"{pre}n_{g}"]
    w = np.arange(10)[None] < n[:, None]
    w = w / w.sum(1, keepdims=True)
    c = np.sort(X.low(ok[:, :, :19], s[:, :, :19]), -1)
    r = []
    for th in (c[..., 1], *(np.tile(np.array(lam[a])[None], (len(n), 1)) for a in Q.LEV), c[..., 0]):
        v = Q.play(ok[:, :, 19:], s[:, :, 19:], th[..., None, None])
        v = np.concatenate([v, np.where(v[..., 1:] == 64, 13, v[..., 1:] / 4)], -1)
        r.append((v * w[:, None, :, None]).sum(2).reshape(Q.g44.draws(g), -1, 2, runs, 3).mean((0, 1, 3)))
    return np.array(r)


for m in ("net", "gp"):
    runs = 3 if m == "net" else 1
    lam, tow, _ = X.levels(X.curve(P2 / ("G37/trace_net4_sim.npz" if m == "net" else "G39/trace_ei4_sim.npz"), runs, Q.CUT[m]), runs)
    L.append(f"{m}: thresholds copied, by run " + "; ".join(f"{100 * a:.0f}%: {np.round(lam[a], 3).tolist()} (simulated misses {100 * t.mean():.1f}%, worst tower {100 * t.max():.1f}%)" for a, t in tow.items()))
    a, b = np.load(P2 / f"G61/mixed_{m}.npz"), np.load(H / "mixed_net.npz") if m == "net" else None
    old = np.array([a[g].mean((0, 1)) for g in S])  # site x rule x 3
    new = old.copy()
    for i, g in ((5, "C1"), (6, "C2")):
        new[i] = b[g].mean((0, 1)) if m == "net" else cpu[f"gp_{g}"].mean(0)[:5]
    za, zb = np.load(P2 / f"G61/{m}.npz"), np.load(H / "order_net.npz") if m == "net" else cpu
    ro = np.array([recorded(m, g, za, "", lam, runs) for g in S])  # site x rule x arm x 3
    rn = np.concatenate([ro[:5], [recorded(m, g, zb, "" if m == "net" else "order_", lam, runs) for g in M.C]])
    o |= {f"{m}_mixed": new, f"{m}_order": rn, f"{m}_order_old": ro}
    for t, u, v in (("mixed", old, new), ("recorded, first sweeps", ro[:, :, 0], rn[:, :, 0]), ("recorded, renewed", ro[:, :, 1], rn[:, :, 1])):
        for i in range(u.shape[1]):
            p, q = six(u[:, i]), six(v[:, i])
            L.append(f"{m} {t:23s}{RULE[i]:16s} Site 6 {100 * p[5, 0]:.1f} / {p[5, 1]:.2f} -> {100 * q[5, 0]:.1f} / {q[5, 1]:.2f} | six sites {100 * p[:, 0].mean():.1f} ({100 * p[:, 0].max():.1f}) / {p[:, 1].mean():.2f} -> {100 * q[:, 0].mean():.1f} ({100 * q[:, 0].max():.1f}) / {q[:, 1].mean():.2f}, rounds {q[:, 2].mean():.2f}, above 10% at {(q[:, 0] > .1).sum()}")
rl = np.load(P2 / "G46/rounds.npz")["R"]  # new, old settings x site x (climb, one round) x 3
rn = rl.copy()
for i, k in enumerate(("new", "old")):
    rn[i, 5] = np.mean([cpu[f"{k}_{g}"].mean(0) for g in M.C], 0)
    for j, w in enumerate(("best list", "one-round list")):
        L.append(f"{w}, {k} settings, mixed: Site 6 {rl[i, 5, j].round(3)} -> {rn[i, 5, j].round(3)} | mean {rl[i, :, j].mean(0).round(3)} -> {rn[i, :, j].mean(0).round(3)}")
o["lists"] = rn
roll, r22 = np.load(H / "roll.npz"), np.load(P2 / "G22/results.npz")
for i, n in ((1, "best list"), (2, "fixed search")):
    for k in ("roll0", "roll1"):
        u = [r22[f"{k}_{g}"][:, :, i].mean((0, 1)) for g in S]
        v = u[:5] + [roll[f"{k}_{g}"][:, :, i].mean((0, 1)) for g in M.C]
        o[f"{n}_{k}"] = six(np.array(v))
        L.append(f"{n} recorded, {'first sweeps' if k == 'roll0' else 'renewed'}: misses {(100 * o[f'{n}_{k}'][:, 0]).round(1)} mean {100 * six(np.array(u))[:, 0].mean():.1f} -> {100 * o[f'{n}_{k}'][:, 0].mean():.1f}, readings {six(np.array(u))[:, 1].mean():.2f} -> {o[f'{n}_{k}'][:, 1].mean():.2f}")
# costs with chosen batches, one-round rivals
old57 = [np.load(P2 / f"G57/{k}.npz") for k in ("net", "gp")]
c = {"network, batches for 14": [old57[0][f"{g}_14"].mean((0, 1))[:7] for g in S[:5]] + [np.load(H / "batch_net.npz")[f"{g}_14"].mean((0, 1))[:7] for g in M.C],
     "GP-EI, batches for 14": [old57[1][f"{g}_14"].mean((0, 1))[:7] for g in S[:5]] + [cpu[f"batchgp_{g}"].mean(0)[:7] for g in M.C]}
import csv, gzip  # noqa: E402,E401
print(P2 / "G51", next(csv.reader(gzip.open(P2 / "G51/results.csv.gz", "rt"))))
fz = np.load(P2 / "G55/frozen.npz")
L.append("cost at 14 per round")
for k, i in (("trees, own length", 1), ("trees, common length", 2)):
    c[k] = [None] * 3 + [fz[g][:, i].mean(0)[:7] for g in "FH"] + [cpu[f"trees_{g}"][:, i].mean(0)[:7] for g in M.C]
c["tuned list"] = [None] * 3 + [fz[g][:, 3].mean(0)[:7] for g in "FH"] + [cpu[f"tuned_{g}"].mean(0)[:7] for g in M.C]
ABE = {"trees, own length": ([19.7, 27.2, 19.4], [9.7, 9.1, 9.8]), "trees, common length": ([20.3, 28.2, 21.7], [8.2, 8.4, 8.5]), "tuned list": ([21.5, 23.6, 23.4], [7.7, 8.4, 8.2])}  # G57/summary.txt
for k, v in c.items():
    x, y = [a for a in v if a is not None], ABE.get(k)
    cost = [a[5] for a in x] if y is None else [*y[0], *(a[5] for a in x)]
    miss = [a[2] for a in x] if y is None else [*y[1], *(a[2] for a in x)]
    cost, miss = six(np.array(cost)), six(np.array(miss))
    o[f"cost_{k}"] = np.c_[cost, miss]
    L.append(f"  {k:24s} cost {cost.round(1)} mean {cost.mean():.2f} | misses {miss.round(1)} mean {miss.mean():.1f}")
d = o["cost_network, batches for 14"][:, 0] - o["cost_tuned list"][:, 0]
i = np.random.default_rng(57).integers(0, 6, (20000, 6))
L.append(f"  network minus tuned list {d.round(1)} mean {d.mean():.2f}, sites redrawn {np.percentile(d[i].mean(1), [2.5, 97.5]).round(1)}")
Z0, Z1 = np.load(P2 / "G61/lists.npz"), cpu
for i, nm in enumerate(("tuned list", "trees")):
    v = six(np.array([Z0[g][:, :, 0, i].mean((0, 1)) for g in S[:5]] + [cpu[f"lists_{g}"][:, :, 0, i].mean((0, 1)) for g in M.C]))
    n = int(np.argmax((v <= .1).all(0))) + 1
    L.append(f"  {nm}, recorded order: shortest common length that holds {n}, misses {(100 * v[:, n - 1]).round(1)} mean {100 * v[:, n - 1].mean():.1f}")
# savings, mixed, local
f = lambda v: six(v[:, 0, 1:2].copy() if v.ndim == 3 else v)  # noqa: E731
a, b, l = six(o["net_mixed"][:, 0])[:, 1], six(o["gp_mixed"][:, 0])[:, 1], min((rn[i, :, 0, 1] for i in (0, 1)), key=np.mean)
from scipy.stats import t  # noqa: E402
for nm, r in (("GP-EI", b), ("best list", l)):
    x = np.log(a / r)
    e = t.ppf(.975, 5) * x.std(ddof=1) / 6 ** .5
    L.append(f"network fewer readings than {nm}: by site {(100 * (1 - a / r)).round(0)}, of means {100 * (1 - a.mean() / r.mean()):.1f}%, geometric {100 * (1 - np.exp(x.mean())):.1f}% [{100 * (1 - np.exp(x.mean() + e)):.0f}, {100 * (1 - np.exp(x.mean() - e)):.0f}]")
# scenario 41, stored traces, local threshold as the smallest of 19
for tag in ("main", "flip"):
    for m in ("net", "gp"):
        runs = 3 if m == "net" else 1
        lam = X.levels(X.curve(P2 / ("G37/trace_net4_sim.npz" if m == "net" else "G39/trace_ei4_sim.npz"), runs, Q.CUT[m]), runs)[0]
        Q.g44.draws = lambda g: 10
        r = recorded(m, "S41", np.load(P2 / f"G62/{tag}/{m}.npz"), "", lam, runs)[:, 0]
        o[f"s41_{tag}_{m}"] = r
        L.append(f"scenario 41 {tag} {m}: " + "; ".join(f"{n} {100 * v[0]:.1f} / {v[1]:.2f}" for n, v in zip(RULE, r)))
np.savez(H / "table.npz", **o)
(H / "summary.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))

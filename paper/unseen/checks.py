"""Recompute draft 13 checks from public summaries. Use --raw to rebuild
first-round and rate inputs from the original local G37/G39/G48 traces.
Run --verify to compare with the tracked checks.txt without writing it.
G64 and G65 are separate pending validation.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parents[2] / "Paper2"
sys.dont_write_bytecode = True
sys.path.insert(1, str(P / "G48"))
import g48 as G  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--raw", action="store_true")
parser.add_argument("--verify", action="store_true")
args = parser.parse_args()
six = G.six
cache = P / "G65/check_inputs.npz"
L = ["Added 2026-12-29 after the results. Mean of six sites (site 6: mean of its two towers), 100 splits, drives count the same."]

# loss of the served beam, split into misses and the other users
t = np.load(P / "G48/table.npz")
for k in ("net4", "list", "ei4", "oneround", "fixed"):
    m = t[f"loss_{k}"]  # mean loss, .., part from misses, share of misses
    h = m[:, 0] - m[:, 2]
    L.append(f"MEASURED loss, {G.NAMES[k]}: mean {m[:, 0].mean():.3f} dB = {m[:, 2].mean():.3f} from misses + {h.mean():.3f} from other users; per other user {(h / (1 - m[:, 3])).mean():.4f} dB")


def auc(p, bad, w):
    """Chance that a miss has the larger p than a user without miss, ties count half; users weighted."""
    if bad.all() or not bad.any():
        return np.nan
    i = np.unique(p, return_inverse=True)[1]
    g, h = np.bincount(i, w * ~bad), np.bincount(i, w * bad)
    return (h * (np.cumsum(g) - g / 2)).sum() / (h.sum() * g.sum())


RHO = np.array([0, 7, 14, 28.])

def raw_inputs():
    W, arrays, Y = G.weights(), {}, {}
    for k, f in (("net4", "G37/trace_net4_"), ("ei4", "G39/trace_ei4_")):
        M, A = [], []
        for g in G.SITES:
            z, m, a = np.load(P / f"{f}{g}.npz"), [], []
            for j in range(G.NS):
                ok, p = (np.atleast_3d(v) if v.ndim == 3 else v[None] for v in (z[f"ok{j}"], z[f"p{j}"]))
                for r in range(len(ok)):
                    bad = ~ok[r, 19:, 0]
                    m.append((W[g][j] * bad).sum()), a.append(auc(p[r, 19:, 0].astype(float), bad, W[g][j]))
            M.append(np.mean(m)), A.append(np.nanmean(a))
        M, A = np.array(M), np.array(A)
        arrays["first_"+k] = np.stack([M,A])
    for k in G.KEYS:
        Q = []
        for g in G.SITES:
            z, c = np.load(P / f"G48/play_{k}_{g}.npz"), []
            for j in range(G.NS):
                for v in z[str(j)].astype(float):
                    time_ = np.maximum(1 - np.array(G.SHARE)[:, None, None] * (v[1] + RHO[:, None] * v[2]) / G.B, 0)  # share, cost, user
                    c.append([[(time_ * np.log2(1 + s * 10 ** (-a * v[0] / 10)) * W[g][j]).sum(-1) for s in G.SNR] for a in G.READ])
            Q.append(np.mean(c, 0))
        Y[k] = six(np.array(Q))
        assert np.allclose(Y[k][..., [0, 2]], t[f"rate_{k}"], atol=1e-9), k  # same as the stored rates at 0 and 14
        arrays["rate_"+k] = Y[k]
    return arrays

if args.raw:
    arrays = raw_inputs()
    if not cache.exists():
        np.savez_compressed(cache, **arrays)
else:
    arrays = np.load(cache, allow_pickle=False)
for k in ("net4","ei4"):
    M,A=arrays["first_"+k]
    L.append(f"MEASURED first round, {G.NAMES[k]}: served beam would be a miss for {100 * six(M).mean():.1f}% | area under ROC of p {six(A).mean():.3f}, by tower {A.round(2)}")

Y = {k: arrays["rate_"+k] for k in G.KEYS}
for k in G.KEYS:
    np.testing.assert_allclose(Y[k][...,[0,2]], t["rate_"+k], atol=1e-9)
Y["full"] = np.tile(np.maximum(1 - np.array(G.SHARE)[:, None] * (G.B + RHO) / G.B, 0) * np.log2(1 + np.array(G.SNR))[None, :, None, None], (6, 2, 1, 1, 1))
for r, rho in enumerate(RHO):
    o = np.array([[Y["net4"][:, a, q, x, r].mean() / max(Y[k][:, a, q, x, r].mean() for k in Y if k != "net4") - 1 for a in (0, 1) for q in (0, 1)] for x in range(3)]) * 100
    L.append(f"MODEL rate, network 4 against the best other search, a round costs {rho:.0f} readings: more in {(o > 0).sum()} of 12 cases; x 5% {o[0].round(2)}, 20% {o[1].round(2)}, 50% {o[2].round(2)}")

# added after the review of 2026-12-29: towers, t intervals, best list
S7 = list("ABEFH") + ["C1", "C2"]  # tower C1 = scenarios 32 and 33, C2 = scenario 34
T975 = {4: 3.1824, 5: 2.7764, 6: 2.5706}  # Student t, 97.5%, by number of units


def tint(a, b):
    """Saving of a over b in %, paired t interval on the log ratio."""
    x = np.log(np.asarray(a) / np.asarray(b))
    m, h = x.mean(), T975[len(x)] * x.std(ddof=1) / len(x) ** .5
    return "{:.1f}% [{:.1f}, {:.1f}]".format(*(100 * (1 - np.exp(v)) for v in (m, m + h, m - h)))


# recorded order by tower
o = {n: np.load(P / f) for n, f in (("network", "G44/net.npz"), ("GP-EI", "G44/gp.npz"), ("BeamCount", "G48/order.npz"))}
D = {}
for n, z in o.items():
    for i, a in ((0, "never"), (1, "calibration only"), (2, "every drive")):
        d = [100 * z[g][:, :, :, i, 0].mean((0, 1)) for g in S7]
        m, se = np.array([x.mean() for x in d]), np.array([x.std(ddof=1) / len(x) ** .5 for x in d])
        D[n, a] = six(m)
        L.append(f"MEASURED recorded order, {n}, {a}: misses by tower {m.round(2)} SE {se.round(1)}, within 12% at {(m <= 12).sum()} of 7 towers, {(six(m) <= 12).sum()} of 6 sites")
z = np.load(P / "G22/results.npz")
for k, a in (("roll0", "never"), ("roll1", "every drive")):
    m = np.array([100 * z[f"{k}_{g}"][:, :, 2, 0].mean() for g in S7])
    L.append(f"MEASURED recorded order, fixed search, {a}: misses by tower {m.round(1)}, within 12% at {(m <= 12).sum()} of 7 towers")
for a in ("never", "every drive"):
    d = D["network", a] - D["GP-EI", a]
    h = T975[6] * d.std(ddof=1) / 6 ** .5
    L.append(f"MEASURED recorded order, {a}: network minus GP-EI {d.mean():.2f} points, t interval over six sites [{d.mean() - h:.2f}, {d.mean() + h:.2f}]")
# t intervals of the savings
n4 = np.load(P / "G37/table.npz")
net = n4["net4"][:, :, 0, 1].mean(1)
L.append(f"MEASURED t interval over six sites, 4 per round: saving over GP-EI {tint(net, np.load(P / 'G39/table64.npz')['ei4'][:, 0, :, 1].mean(1))}, over the best list {tint(net, n4['old'][:, :, 1].mean(1))}")
I = dict(dev=[np.arange(3 * i, 3 * i + 3) for i in range(5)], nepal=[np.arange(9), np.arange(9, 12), np.arange(12, 15), np.arange(15, 18)])
dv, ne, jo = np.load(P / "G39/table_dev.npz"), np.load(P / "G39/table_nepal.npz"), np.load(P / "G47/table.npz")["A"]
for w, X, J in (("development cities, 4 joint, 0.5 dB", dv["0.5_4"], "dev"), ("Nepal, 4 joint, 0.5 dB", jo[0], "nepal"), ("development cities, 1, 0 dB", dv["0.0_1"], "dev"), ("development cities, 1, 0.5 dB", dv["0.5_1"], "dev"), ("Nepal, 1, 0 dB", ne["0.0_1"], "nepal"), ("Nepal, 1, 0.5 dB", ne["0.5_1"], "nepal")):
    c = int(np.mean([X[i].mean(0) for i in I[J]], 0)[1, :, 0].argmin())  # best price of GP-EI, as in G39
    cm = lambda y: [y[i, 0].mean() for i in I[J]]  # noqa: E731
    L.append(f"SIMULATED t interval over cities, {w} per round: saving over GP-EI {tint(cm(X[:, 2:, 3].mean(1)), cm(X[:, 1, c]))}")
# rate against the best list, free rounds, sites redrawn as in g48.py
ix = np.random.default_rng(0).integers(0, 6, (4000, 6))
c = np.array([[np.percentile(t["rate_net4"][:, a, q, x, 0][ix].mean(1) / t["rate_list"][:, a, q, x, 0][ix].mean(1) - 1, [2.5, 97.5]) for a in (0, 1) for q in (0, 1)] for x in range(3)]) * 100
L.append(f"MODEL rate, network 4 against the best list, free rounds, 95% intervals: below zero in {(c[..., 1] < 0).sum()}, above zero in {(c[..., 0] > 0).sum()} of 12; x 5, 20, 50%: {c.round(2).tolist()}")

output = Path(__file__).with_name("checks.txt")
report = "\n".join(L)+"\n"
if args.verify:
    if report != output.read_text():
        raise SystemExit("Computed values differ from checks.txt")
    if args.raw:
        with np.load(cache) as stored:
            for key,value in arrays.items():
                np.testing.assert_allclose(value,stored[key],atol=1e-9)
    print("All",len(L)-1,"draft 13 checks matched.")
else:
    output.write_text(report)
    print(report,end="")

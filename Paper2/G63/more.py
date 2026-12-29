"""Numbers of the paper's text that depend on Site 6. python3 more.py"""
from pathlib import Path

import numpy as np
from scipy.stats import t

H = Path(__file__).resolve().parent
Z, L = np.load(H / "table.npz"), []
six = lambda v: np.array([*v[:5], (v[5] + v[6]) / 2])  # noqa: E731
n, g = Z["net_order"], Z["gp_order"]
for arm, nm in ((0, "first sweeps"), (1, "renewed")):
    a, b = 100 * six(n[:, 0, arm, 0]), 100 * six(g[:, 0, arm, 0])
    d = a - b
    e = t.ppf(.975, 5) * d.std(ddof=1) / 6 ** .5
    c = 100 * six(n[:, 1, arm, 0])
    L.append(f"{nm}: network {a.round(1)}, GP-EI {b.round(1)}; difference {d.mean():.1f} [{d.mean() - e:.1f}, {d.mean() + e:.1f}], without Site 4 {np.delete(d, 3).mean():.1f}; towers C1 C2 network {(100 * n[5:, 0, arm, 0]).round(1)} GP-EI {(100 * g[5:, 0, arm, 0]).round(1)}; within 12% network {(a <= 12).sum()} GP-EI {(b <= 12).sum()}; at most 10% {(a <= 10).sum()} {(b <= 10).sum()}; local below copied 10% at {(a < c).sum()}")
for i, k in ((1, "10%"), (2, "5%"), (3, "2%"), (4, "1%"), (5, "smallest of 19"), (0, "local")):
    a, b = six(n[:, i, 0]), six(g[:, i, 0])
    L.append(f"first sweeps, {k}: mean without Site 4, network {100 * np.delete(a[:, 0], 3).mean():.1f}, GP-EI {100 * np.delete(b[:, 0], 3).mean():.1f}; five towers with 37 or more drives {100 * a[[0, 1, 2, 4], 0].mean():.1f}")
m, e, o = six(Z["net_mixed"][:, 0]), six(Z["gp_mixed"][:, 0]), Z["lists"][1]
s = lambda i: 100 * (1 - m[i, 1].mean() / e[i, 1].mean())  # noqa: E731
L.append(f"saving over GP-EI sites 1-3 {s([0, 1, 2]):.0f}%, 4-6 {s([3, 4, 5]):.0f}%")
c = m[:, 1] + 14 * m[:, 2]
q = o[:, 1, 1] + 14
L.append(f"network, 4 per round, cost at 14 {c.round(1)}: sites 1-3 {c[:3].mean():.1f}, 4-6 {c[3:].mean():.1f}, all {c.mean():.1f}, misses 4-6 {100 * m[3:, 0].mean():.1f}; one-round list {q.round(1)}: network cheaper at {(c < q).sum()} at 14, at 28 {(c + 14 * m[:, 2] < q + 14).sum()}, means {(c + 14 * m[:, 2]).mean():.1f} {(q + 14).mean():.1f}")
# scenario 41 by recorded run
import sys  # noqa: E402
sys.path[1:1] = [str(H.parent / "G61")]
import extra2 as X  # noqa: E402
import g61 as Q  # noqa: E402
lam = X.levels(X.curve(H.parent / "G37/trace_net4_sim.npz", 3, .05), 3)[0]
W = np.load(H.parent / "G62/main/net.npz")
ok, sc, k = W["ok_S41"], Q.score_(W["p_S41"], .05), W["n_S41"]
w = np.arange(10)[None] < k[:, None]
w = w / w.sum(1, keepdims=True)
for a in (.05, .02):
    v = Q.play(ok[:, :, 19:], sc[:, :, 19:], np.array(lam[a])[None, :, None, None])[..., 0]
    v = 100 * (v * w[:, None]).sum(2).reshape(10, 23, 2, 3)[:, :, 0]
    L.append(f"scenario 41, copied {100 * a:.0f}%: run 3 (9 passes) {v[:, :9].mean():.1f}, run 4 (14 passes) {v[:, 9:].mean():.1f}")
(H / "more.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))

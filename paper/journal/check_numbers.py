"""Recomputes the numbers quoted in the text of main.tex. python3 paper/journal/check_numbers.py"""
import re
from pathlib import Path

import numpy as np

import figures as F

T = re.sub(r"\s+", " ", (F.H / "main.tex").read_text())
n = 0


def say(phrase, *v):
    """The phrase with the computed values filled in must stand in the paper."""
    global n
    s = phrase.format(*v)
    assert s in T, f"not in the paper: {s}"
    n += 1


M, (N, En), (R, Er), r = F.m15(), F.m17(0), F.m17(1), F.rival17()
rd = M[..., 1]
best = rd[:, [0, 1, 2, 3, 4]].min(1)
assert (best == rd[:, 3]).all() and M[..., 0][:, [0, 3, 4, 6, 7]].max() < .1
sv = 100 * (1 - rd[:, 6] / best)
say(r"needs {:.1f} to {:.1f} readings per request", rd[:, 6].min(), rd[:, 6].max())
say(r"This is {:.0f} to {:.0f}\% fewer", np.sort(sv)[1], sv.max())
say(r"at five sites, and {:.0f}\% more at one", -sv.min())
say(r"Lookup needs {:.1f} readings on average, against {:.1f} with position and {:.1f} for", *rd.mean(0)[[0, 6, 4]])
say(r"The kernel has the lowest mean ({:.1f})", rd.mean(0)[7])
be = np.sort(2816 / (best - rd[:, 6])[best > rd[:, 6]])
assert 540 < be[0] < 555 and 1640 < be[-1] < 1655 and len(be) == 5
say(r"misses reach {:.0f}\% at one site", 100 * N[:, 0, 0].max())
say(r"fall from {:.1f}\% to {:.1f}\%, and five sites", 100 * N[1, 0, 0], 100 * R[1, 0, 0])
ok = R[:, 0, 0] <= .1 + 2 * Er[:, 0]
assert list(ok) == [True, True, True, False, True, True]
q = 100 * (1 - R[ok, 0, 1] / r[ok])
say(r"Lookup needs {:.0f} to {:.0f}\% fewer readings than the best rival", q.min(), q.max())
u = 64 / (r[ok] - R[ok, 0, 1])
say(r"only if at least {:.0f} to {:.0f} requests", u.min(), u.max())
say(r"Site~4 stays at {:.1f}\%", 100 * R[3, 0, 0])
c = np.array([F.m17(k)[0][:, 2, 0] for k in (0, 1, 2, 4)])
assert .03 < c.min() and c.max() < .09
g16 = np.load(F.P / "G16/results_0.npz")
O = np.array([np.mean([g16[f"T_25_19_0_{t}"].mean(0) for t in v], 0) for v in F.SITE.values()])
say(r"Lookup missed {:.1f}\%, {:.1f}\%, and {:.1f}\% at Sites 1, 2, and 4, and the kernel up to {:.0f}\%", *(100 * O[[0, 1, 3], 0, 0]), 100 * O[:, 1, 0].max())
say(r"stayed within {:.1f}\% everywhere", 100 * O[:, 2:, 0].max())
z = np.load(F.P / "G16/results_0.5.npz")
Q = np.array([np.mean([z[f"N_25_19_0.5_{t}"].mean(0) for t in v], 0) for v in F.SITE.values()])[..., 1].mean(0)
say(r"Lookup needs {:.1f} readings and the chosen fixed search {:.1f}", Q[0], Q[2])
b = np.load(F.P / "G14/results.npz")["B"].mean(0)
say(r"gives {:.1f}\% misses at Site~2", 100 * b[0, 1, 0])
for a, t, k in (("0.05", "1", 4), ("0.1", "0.5", 5), ("0.1", "3", 3)):
    assert f"shorter at {k} of 6" in (F.P / f"G19/tol_{a}_{t}.txt").read_text()
W = np.load(F.P / "G19/refresh.npz")["B"].mean((0, 1))[:, 1]
say(r"({:.1f} and {:.1f} readings instead of {:.1f}, 30 draws)", W[1], W[2], W[3])
g11 = "".join(x.read_text() for x in (F.P / "G11").glob("REPORT.md"))
for x in ("27.5", "52.1", "36.9", "61.1", "27.7", "35.2"):
    assert x in g11 and x in T
print(n, "phrases recomputed and found in the paper, other checks passed")

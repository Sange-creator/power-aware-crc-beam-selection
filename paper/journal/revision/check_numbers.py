"""Recomputes the numbers quoted in the text of main.tex. python3 paper/journal/revision/check_numbers.py"""
import re
from pathlib import Path

import numpy as np

import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import figures as F

T = re.sub(r"\s+", " ", (HERE / "main.tex").read_text())
P, n = F.P, 0


def say(phrase, *v):
    """The phrase with the computed values filled in must stand in the paper."""
    global n
    s = phrase.format(*v)
    assert s in T, f"not in the paper: {s}"
    n += 1


def site(f, k):
    return np.array([np.mean([f[k.format(t)].mean(0) for t in v], 0) for v in F.SITE.values()])


# savings
M, raw, (N, En), (R, Er), r = F.m15(), F.m15(F.g15raw), F.m17(0), F.m17(1), F.rival17()
rd = M[..., 1]
best = rd[:, :5].min(1)
assert (best == rd[:, 3]).all() and M[..., 0][:, [0, 3, 4, 6, 7]].max() < .1
sv = 100 * (1 - rd[:, 6] / best)
say(r"needs {:.1f} to {:.1f} readings per request, {:.0f} to {:.0f}\% fewer", rd[:, 6].min(), rd[:, 6].max(), sv.min(), sv.max())
say(r"position saves {:.0f} to {:.0f}\% of the readings", sv.min(), sv.max())
say(r"Lookup needs {:.0f} to {:.0f}\% fewer readings than the best rival", sv.min(), sv.max())
say(r"calibrated beam search by {:.0f} to {:.0f}\%", sv.min(), sv.max())
say(r"as recorded Lookup needs {:.0f}\% more", 100 * (raw[1, 6, 1] / raw[1, :5, 1].min() - 1))
say(r"({:.1f} and {:.1f}\%)", 100 * M[1, 6, 0], 100 * raw[1, 6, 0])
say(r"needs {:.1f} readings on average, against {:.1f} with position and {:.1f} for", *rd.mean(0)[[0, 6, 4]])
say(r"lower mean ({:.1f})", rd.mean(0)[7])
z = np.array(F.LOO["split"]).mean(0)
say(r"This needs {:.1f} readings instead of {:.1f}, with {:.1f}\% misses", z[0], rd.mean(0)[6], 100 * z[1])
be = 2816 / (best - rd[:, 6])
assert 610 < be.min() < 625 and 2300 < be.max() < 2315
x = (P / "G22/rerun_alllags.txt").read_text()
q = [float(v) for v in re.findall(r"saving \+(\S+)%", x.split("split: ")[0])]
say(r"the savings are {:.0f} to {:.0f}\% (100 splits), and the numbers of sites", min(q), max(q))
assert len(q) == 6 and "roll1: Lookup within the limit at 5" in x and "roll0: Lookup within the limit at 4" in x
# parts
Z = np.array([np.mean([F.g25[f"parts_{t}"].mean(0) for t in v], 0) for v in F.SITE.values()])[..., 1].mean(0).reshape(2, 3, 2, 2)
Z = np.array([Z[1, 0], Z[1, 1], Z[0, 0]])
say(r"needs {:.0f} to {:.0f} readings: \emph{{more}} than the {:.1f}", Z[:, 1, 1].min(), Z[:, 1, 1].max(), rd.mean(0)[3])
one = np.r_[Z[:, 1, 0], Z[:, 0, 1]]
say(r"to between {:.0f} and {:.0f}. Together they reach {:.1f} to {:.1f}", one.min(), one.max(), Z[:, 0, 0].min(), Z[:, 0, 0].max())
assert np.ptp(Z[:, 0, 0]) < .3
# other tests with the lag removed
txt = {k: (P / f"G22/rerun_{k}.txt").read_text() for k in ("noise", "sweeps", "targets", "refresh", "borrowed")}
q = re.search(r"noise 0\.5 dB.*?mean readings Lookup (\S+), Kernel \S+, Chosen fixed search (\S+),", txt["noise"], re.S)
say(r"Lookup needs {:.2f} readings and the chosen fixed search {:.2f}", *map(float, q.groups()))
short = lambda s: [int(x) for x in re.findall(r"shorter at (\d) of", s)]  # noqa: E731
assert short(txt["noise"])[-1] == 5 and short(txt["targets"]) == [4, 6, 3]
k = dict(zip(re.findall(r"(\d+ \+ \d+) sweeps", txt["sweeps"]), short(txt["sweeps"])))
assert k["12 + 19"] == 4 and k["6 + 19"] == k["6 + 9"] == 0
say(r"gives {:.1f}\% misses at Site~2 ({:.1f}\% as recorded)", 100 * np.load(P / "G22/borrowed.npz")["B"].mean(0)[0, 1, 0], 100 * np.load(P / "G14/results.npz")["B"].mean(0)[0, 1, 0])
assert "Lookup fails at: local 0, copied 1," in txt["borrowed"]
# order in time
O = site(F.g22, "order_{}")
say(r"Lookup missed {:.1f}\%, {:.1f}\%, and {:.1f}\% at Sites 1, 2, and 4, and the kernel up to {:.0f}\%", *(100 * O[[0, 1, 3], 0, 0]), 100 * O[:, 1, 0].max())
say(r"stayed within {:.1f}\% everywhere", 100 * O[:, 2:, 0].max())
assert list(N[:, 0, 0] <= .1 + 2 * En[:, 0]) == [True, False, True, False, True, True]
ok = R[:, 0, 0] <= .1 + 2 * Er[:, 0]
assert list(ok) == [True, True, True, False, True, True]
say(r"fall from {:.1f}\% to {:.1f}\%, and five sites", 100 * N[1, 0, 0], 100 * R[1, 0, 0])
q = 100 * (1 - R[ok, 0, 1] / r[ok])
say(r"Lookup needs {:.0f} to {:.0f}\% fewer readings than the best rival", q.min(), q.max())
u = 64 / (r[ok] - R[ok, 0, 1])
say(r"roughly {:.0f} to {:.0f} requests per sweep. \end{{abstract}}", u.min(), u.max())
say(r"only if at least {:.0f} to {:.0f} requests", u.min(), u.max())
say(r"Site~4 stays at {:.1f}\%", 100 * R[3, 0, 0])
a, b = (100 * F.g17raw[f"B_{k}"].mean((0, 1))[0, 0] for k in (0, 1))
say(r"misses reach {:.1f}\%", a)
say(r"brought the misses to {:.1f}\%", b)
assert len(re.findall(r"within the limit: Lookup 5,", txt["refresh"])) == 2 and "calibration only 5, map only 5, both 5 of 6" in txt["refresh"]
c = np.load(P / "G22/partc.npz")
c = np.r_[[N[:, 2, 0], R[:, 2, 0]], [np.array([np.mean([c[f"roll{k}_{t}"].mean((0, 1))[2, 0] for t in v]) for v in F.SITE.values()]) for k in (2, 4)]]
assert .03 < c.min() and c.max() < .09
q = re.search(r"roll: mean readings (\S+) against (\S+) ", (P / "G23/summary.txt").read_text())
say(r"needs {} readings instead of {}," if "needs 6.45" in T else r"Leave-one-out with a window of 44 sweeps is the shortest option", *q.groups())
g = np.load(P / "G24/results.npz")
g = np.array([np.mean([g[t].mean((0, 1)) for t in v], 0) for v in F.SITE.values()])
say(r"needs {:.0f}\% fewer readings than the window", 100 * (1 - g[:, 1, 1].mean() / g[:, 0, 1].mean()))
say(r"at {:.1f}\% misses with four vehicles", 100 * g[3, 3, 0])
assert float(q[1]) < g[:, :, 1].mean(0).min()
s = [float(x) for x in re.findall(r"^   \S+ +\d+ later drives: never refreshed (\S+)", (P / "G21/summary.txt").read_text().split("2. one")[1].split("3. const")[0], re.M)]
say(r"never-refreshed misses are {:.0f} to {:.0f}\%", 100 * min(s), 100 * max(s))
z, B = np.random.default_rng(22), []
for v in F.SITE.values():
    num = den = 0
    for t in v:
        x = F.g22[f"roll1_{t}"].mean(0)[..., 1]
        i = ((z.integers(0, len(x), (10000, -(-len(x) // 5)))[..., None] + np.arange(5)) % len(x)).reshape(10000, -1)[:, :len(x)]
        num, den = num + x[:, 0][i].mean(1), den + x[:, 2][i].mean(1)
    B.append(100 * np.percentile(1 - num / den, [2.5, 97.5]))
say(r"savings of {:.0f} to {:.0f}\% at Site~2", *B[1])
say(r"at least {:.0f}\% at Sites 1, 3, 5, and 6", min(B[i][0] for i in (0, 2, 4, 5)))
z = np.load(P / "G26/results.npz")["raw"]
q = [int(v) for v in re.findall(r"groups; saving (\d+)%", (P / "G26/rehearsal.txt").read_text())]
say(r"medians of {} to {}\%", min(q), max(q))
m, sv = z.mean(0), 100 * (1 - z[:, 0, 1].mean() / z[:, 1, 1].mean())
i = np.random.default_rng(26).integers(0, 12, (10000, 12))
q = np.percentile(100 * (1 - z[i, 0, 1].mean(1) / z[i, 1, 1].mean(1)), [2.5, 97.5])
say(r"the lookup needed {:.0f}\% fewer readings, with {:.1f}\% misses", sv, 100 * m[0, 0])
say(r"position saved {:.0f}\%", sv)
say(r"needed {:.1f} readings against {:.1f}, a saving of {:.0f}\% ({:.0f} to {:.0f}\% in a bootstrap over drives), with {:.1f}\% misses", m[0, 1], m[1, 1], sv, *q, 100 * m[0, 0])
say(r"needed {:.1f} readings, with {:.1f}\% misses", m[3, 1], 100 * m[3, 0])
say(r"by {:.0f}\% in one test at a fresh site", sv)
say(r"still needed {:.1f} readings", float(re.search(r"at most 10.0% misses: (\S+) readings", (P / "G26/audit.txt").read_text())[1]))
CI = (P / "G27/intervals.txt").read_text()
lo = [float(v) for v in re.findall(r"% \[(\S+)%, \S+%\]", CI)[:6]]
assert min(lo) == lo[1] > 0
say(r"at Site~2 the interval starts at {:.0f}\%", lo[1])
gm = re.search(r"six sites (\S+)% .*df\): \[(\S+)%, (\S+)%\]", CI)
say(r"geometric mean of the six Lookup-to-fixed cost ratios is {:.0f}\%", float(gm[1]))
say(r"its interval is {:.0f} to {:.0f}\%", float(gm[2]), float(gm[3]))
kn = [float(v) for v in re.findall(r" (\d+\.\d+) \(", (P / "G27/learned.txt").read_text().split("mean:")[1])]
lk = float(re.search(r"Lookup (\S+),", (P / "G27/learned.txt").read_text())[1])
say(r"As calibrated lists they need {:.1f} and {:.1f} readings", kn[0], kn[2])
say(r"grid and climb they need {:.1f} and {:.1f}, against {:.1f} for Lookup", kn[1], kn[3], lk)
Y = np.load(P / "G27/link.npz")
Y = np.mean([np.mean([Y[t].mean(0) for t in v], 0) for v in F.SITE.values()], 0)
say(r"({:.2f}~dB against {:.2f}~dB)", Y[0], Y[9])
say(r"the 95\% point is {:.1f}~dB against {:.1f}~dB", Y[27], Y[28])
gain = np.array([[100 * (Y[3 + 3 * i + j] / Y[12 + 3 * i + j] - 1) for j in range(3)] for i in (0, 1)])
rd = (P / "G27/rounds.txt").read_text()
q = re.search(r"mean: Lookup (\S+) rounds, chosen fixed (\S+) rounds; equal time if a round costs (\S+)", rd).groups()
say(r"rounds (3.3 against {:.1f})", float(q[1]))
say(r"Lookup needs {:.1f} rounds on average, the chosen fixed search {:.1f}", float(q[0]), float(q[1]))
e = [float(v) for v in re.findall(r"if a round costs (\S+) readings", rd)[:6]]
assert e.index(min(e)) == 1 and e.index(max(e)) == 4
say(r"as much time as {} readings", q[2])
say(r"({} at Site~2, up to {} at Site~5)", min(e), max(e))
W = np.load(P / "G27/link.npz")
W = np.array([np.mean([W[t].mean(0) for t in v], 0) for v in F.SITE.values()])
say(r"at most {:.1f}\% at a single site", max(100 * (W[:, 5 + 3 * i] / W[:, 14 + 3 * i] - 1).max() for i in (0, 1)))
assert gain[:, 1].max() < 1.25
assert gain[:, :2].max() < 1.5 and 2.5 < gain[:, 2].min() and gain[:, 2].max() < 3.1
say(r"already saves {:.0f}\%, and Lookup {:.0f}\%", *(100 * (1 - M.mean(0)[j, 1] / 64) for j in (3, 6))) if "M" in globals() else None
q = [float(v) for v in re.findall(r"differs by (\S+) on average", (P / "G26/why.txt").read_text())]
say(r"moves by {:.1f} beams on average, against {:.1f} to {:.1f}", q[0], min(q[1:]), max(q[1:]))
g11 = (P / "G11/REPORT.md").read_text()
for x in ("27.5", "52.1", "36.9", "61.1", "27.7", "35.2"):
    assert x in g11 and x in T
# Original and revised rates, including violations obscured by the two-SE screen.
assert list(N[:, 0, 0] > .1) == [True, True, False, True, False, False]
assert list(R[:, 0, 0] > .1) == [False, False, False, True, False, False]
noise = txt["noise"].split("noise 0.5 dB")[1]
misses = np.array([float(v) for v in re.findall(r": Lookup [0-9.]+ \(([0-9.]+)", noise)])
assert len(misses)==6 and np.flatnonzero(misses > .1).tolist()==[2]
say(r"Lookup misses {:.1f} to {:.1f}\% across sites", 100*misses.min(), 100*misses.max())
with np.load(P / "G22/borrowed.npz") as borrowed:
    rates = np.array([np.mean([borrowed[t][:,0,1,0].mean() for t in v]) for v in F.SITE.values()])
assert np.flatnonzero(rates > .1).tolist() == [1, 2]
say(r"as recorded) and {:.1f}\% at Site~3", 100*rates[2])
say(r"although Site~2 reaches {:.1f}\%", 100*g[1,1,0])
assert 150 <= len(T.split(r"\begin{abstract}")[1].split(r"\end{abstract}")[0].split()) <= 250
for src in ["IEEEoj.cls","ojcoms.png","refs.bib", *[x.name for x in HERE.parent.glob("tab_*.tex")], *[x.name for x in HERE.parent.glob("fig_*.pdf")]]:
    assert (HERE/src).read_bytes() == (HERE.parent/src).read_bytes(), src
print(n, "phrases recomputed and found in the paper, other checks passed")

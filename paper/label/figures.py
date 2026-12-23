"""Figures and tables of the letter, read from the result files. Run: python3 paper/label/figures.py"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
BM = H.parents[1] / "BM"
S = [1, 2, 3, 4, 7, 5, 8, 9, 32, 33, 34]
D = pd.read_csv(BM / "E17/results.csv")
T = "".join((BM / f"E11/stage2_{x}.txt").read_text() for x in ("dev", "frozen"))
E11 = {}
for b in re.split(r"(?=^scenario )", T, flags=re.M)[1:]:
    s = int(re.match(r"scenario (\d+)", b)[1])
    v = re.search(r"r=0.25 PRIMARY.*?R2 (\S+) \[.*?top-1 limit (\S+) \[(\S+),(\S+)\]; 90% named-beam set floor (\S+) \[(\S+),(\S+)\]", b)
    E11[s] = dict(zip(("R2", "top", "tlo", "thi", "fl", "flo", "fhi"), map(float, v.groups())),
                  model=float(re.search(r"held out\): top-1 ([\d.]+)", b)[1]), drives=int(re.search(r"(\d+) drives", b)[1]))
E12 = {int(b.split()[1]): {int(m): (float(c), float(f)) for m, c, f in re.findall(r"(\d+) beams: .*?ceiling (\S+) .*?set floor ([\d.]+)", b)}
       for b in re.split(r"(?=^scenario )", (BM / "E12/e12.txt").read_text(), flags=re.M)[1:]}

plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .6,
                     "axes.edgecolor": "#666666", "xtick.color": "#191919", "ytick.color": "#191919", "pdf.fonttype": 42})


def fig1():
    f, a = plt.subplots(figsize=(7.1, 2.25))
    x = np.arange(len(S))
    B = D[D.setting == "base"].set_index(["method", "scenario"])
    for i, (k, n, c, h) in enumerate((("N-APS", "must contain the named best beam", "#257de0", ""), ("P-named", "accepts a beam within 1 dB", "#f47230", "////"))):
        v = B.loc[k].loc[S]
        a.bar(x + (i - .5) * .38, v["size"], .34, color=c, hatch=h, edgecolor="white", lw=0, label=f"List that {n}", zorder=2)
        for q, z in zip(x + (i - .5) * .38, v["size"]):
            a.text(q, .3 if i else z + .2, f"{z:.1f}", ha="center", fontsize=6.5, color="#191919", bbox=dict(fc="white", ec="none", pad=.6) if i else None, zorder=5)
    for q, s in zip(x, S):
        e = E11[s]
        a.fill_between([q - .4, q + .4], e["flo"], e["fhi"], color="#191919", alpha=.22, lw=0, zorder=3, label="95% interval of the floor" if q == 0 else None)
        a.plot([q - .4, q + .4], [e["fl"]] * 2, color="#191919", lw=1.4, zorder=4, label="Floor for any list with the named beam" if q == 0 else None)
    a.set_xticks(x, [str(s) for s in S])
    a.set_xlabel("DeepSense scenario")
    a.set_ylabel("Average list length (beams)")
    a.set_ylim(0, 14)
    a.yaxis.grid(True, color="#e5e5e5", lw=.5, zorder=0)
    a.tick_params(length=0)
    a.legend(frameon=False, ncol=1, loc="upper right", fontsize=7)
    f.tight_layout(pad=.3)
    f.savefig(H / "fig_lists.pdf")
    f.savefig(H / "fig_lists.png", dpi=200)


def fig2():
    f, ax = plt.subplots(1, 2, figsize=(3.45, 1.75))
    m = [8, 16, 32, 64]
    for a, j, n in ((ax[0], 0, "Top-1 ceiling"), (ax[1], 1, "Floor on list length")):
        V = np.array([[E12[s][k][j] for k in m] for s in S])
        V = np.maximum(V, 1) if j else V
        a.plot(range(4), V.T, color="#b8b8b8", lw=.7, zorder=2)
        a.plot(range(4), np.median(V, 0), color="#257de0", lw=2, marker="o", ms=4, zorder=3)
        a.set_xticks(range(4), m)
        a.set_xlabel("Beams in the codebook")
        a.set_title(n, fontsize=8, loc="left")
        a.yaxis.grid(True, color="#e5e5e5", lw=.5)
        a.tick_params(length=0)
    ax[0].set_ylim(0, 1)
    ax[1].set_ylim(0, 5)
    f.tight_layout(pad=.3, w_pad=1)
    f.savefig(H / "fig_beams.pdf")
    f.savefig(H / "fig_beams.png", dpi=200)


def tables():
    B = D[D.setting == "base"].set_index(["method", "scenario"])
    L = []
    for s in S:
        e, p, q, n = E11[s], B.loc["P-named", s], B.loc["P-skip1", s], B.loc["N-APS", s]
        L.append(f"{s} & {e['drives']} & {e['R2']:.2f} & {e['model']:.2f} & {e['top']:.2f} ({e['tlo']:.2f}--{e['thi']:.2f}) & {n.ratio:.2f} & "
                 + (r"\textbf{%s}" if p.ratio_hi < 1 else "%s") % f"{p.ratio:.2f} ({p.ratio_lo:.2f}--{p.ratio_hi:.2f})" + f" & {p.loss_db:.2f} \\\\")
    (H / "tab_main.tex").write_text("\n".join(L) + "\n\\bottomrule\n")
    L = []
    for k, n in (("base", "Base setting"), ("r=0.1", "$r=0.1$~m"), ("r=0.5", "$r=0.5$~m"), ("miss=0.05", "5\\% miss"), ("miss=0.2", "20\\% miss"), ("tol=0.5", "0.5~dB"), ("tol=2", "2~dB")):
        d = D[D.setting == k].pivot(index="scenario", columns="method")
        r = d["size"]["N-APS"] / d["size"]["P-named"]
        L.append(f"{n} & {(d['ratio_hi']['P-named'] < 1).sum()} & {(d['ratio_hi']['P-skip1'] < 1).sum()} & {(d['ratio_hi']['N-APS'] < 1).sum()} & {r.median():.1f} ({r.min():.1f}--{r.max():.1f}) \\\\")
    (H / "tab_robust.tex").write_text("\n".join(L) + "\n\\bottomrule\n")
    X = "".join((BM / f"E16/{x}.txt").read_text() for x in ("dev", "frozen"))
    L = []
    for g, k, n in (("Named", "N-topK", "Fixed length"), ("Named", "N-LAC", "Threshold set"), ("Named", "N-APS", "Adaptive set"), ("Named", "N-LAC/net", "Threshold, network"), ("Named", "N-APS/net", "Adaptive, network"),
                    ("1 dB", "P-topK", "Fixed length"), ("1 dB", "P-named", "Adaptive set"), ("1 dB", "P-skip1", "Adaptive, skip neighbors"), ("1 dB", "P-marg", "Threshold set"), ("1 dB", "P-cover", "Greedy cover (failed)")):
        v = np.array(re.findall(re.escape(k) + r" ([\d.]+) \(([\d.]+)\)", X), float)
        assert len(v) == 11, (k, len(v))
        L.append(("\\midrule\n" if k == "P-topK" else "") + f"{g} & {n} & {np.median(v[:, 0]):.1f} ({v[:, 0].min():.1f}--{v[:, 0].max():.1f}) & {v[:, 1].min():.2f}--{v[:, 1].max():.2f} \\\\")
    (H / "tab_methods.tex").write_text("\n".join(L) + "\n\\bottomrule\n")
    print((H / "tab_methods.tex").read_text())
    print((H / "tab_main.tex").read_text(), (H / "tab_robust.tex").read_text())


fig1()
fig2()
tables()

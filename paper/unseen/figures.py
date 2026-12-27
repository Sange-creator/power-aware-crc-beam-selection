"""Figures and tables of the draft from stored results. python3 paper/unseen/figures.py"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

H = Path(__file__).resolve().parent
P = H.parents[1] / "Paper2"
T = np.load(P / "G37/table.npz")
OR, BL, GR, INK = "#f47230", "#257de0", "#8a8a8a", "#191919"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .6,
                     "axes.edgecolor": "#666666", "xtick.color": INK, "ytick.color": INK, "pdf.fonttype": 42})
M = {k: T[k].mean(1) for k in ("net1", "net4", "count1", "gp1", "gp4")}  # site x (local, common, copied) x (miss, readings, rounds)
LIST = min((T[k].mean(1) for k in ("new", "old")), key=lambda v: v[:, 1].mean())  # the stronger of the two tuned versions
ROW = (("net4", "Network, 4 per round"), ("gp4", "GP-UCB, 4 per round"), ("net1", "Network, 1 per round"), ("count1", "BeamCount, 1 per round"), ("gp1", "GP-UCB, 1 per round"))


def save(f, name):
    f.savefig(H / f"{name}.pdf", bbox_inches="tight", pad_inches=.02)
    f.savefig(H / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=.02)
    plt.close(f)


def threshold():
    f, ax = plt.subplots(1, 2, figsize=(3.45, 1.85), sharey=True)
    for a, k, t in ((ax[0], "net4", "Network, 4 per round"), (ax[1], "gp4", "GP-UCB, 4 per round")):
        x = np.arange(6)
        a.vlines(x, 100 * M[k][:, 0, 0], 100 * M[k][:, 2, 0], color="#cccccc", lw=1.2, zorder=1)
        a.plot(x, 100 * M[k][:, 2, 0], "D", color=OR, ms=4.5, label="copied from simulation")
        a.plot(x, 100 * M[k][:, 0, 0], "o", color=BL, ms=4.5, label="19 local users")
        a.axhline(10, color=INK, lw=.7, ls=(0, (4, 3)))
        a.set_xticks(x, range(1, 7))
        a.set_xlabel("Measured site")
        a.set_title(t, fontsize=8)
        a.grid(axis="y", color="#eeeeee", lw=.6)
        a.set_axisbelow(True)
    ax[0].set_ylabel("Misses (%)")
    ax[0].set_ylim(0)
    f.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(.53, -.13), handletextpad=.2)
    f.tight_layout(w_pad=.8)
    save(f, "fig_threshold")


def cost():
    f, a = plt.subplots(figsize=(3.45, 1.9))
    c = np.linspace(0, 8, 50)
    S = (("Network, 4 per round", M["net4"], BL, "-"), ("GP-UCB, 4 per round", M["gp4"], OR, "-"), ("Network, 1 per round", M["net1"], BL, (0, (4, 2))), ("Best list, 1 round", None, INK, (0, (1, 1.2))))
    for t, m, col, ls in S:
        r, d = (LIST[:, 1].mean(), 1) if m is None else (m[:, 0, 1].mean(), m[:, 0, 2].mean())
        a.plot(c, r + c * d, color=col, ls=ls, lw=1.6, label=t)
    a.set(xlim=(0, 8), ylim=(0, 24), xlabel="Cost of one feedback round (in beam readings)", ylabel="Total cost (readings)")
    a.grid(color="#eeeeee", lw=.6)
    a.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(.47, -.24), ncol=2, handlelength=2.6)
    save(f, "fig_cost")


def table():
    pc = lambda v: f"{100 * v:.1f}"  # noqa: E731
    L = [r"\begin{tabular}{@{}lrrrrrrrr@{}}", r"\toprule", r"& \multicolumn{6}{c}{Readings at site} & & \\ \cmidrule(lr){2-7}", r"Search & 1 & 2 & 3 & 4 & 5 & 6 & Mean & Rounds \\", r"\midrule"]
    for k, n in ROW:
        m = M[k][:, 0]
        L.append(f"{n} & " + " & ".join(f"{v:.1f}" for v in m[:, 1]) + f" & {m[:, 1].mean():.1f} & {m[:, 2].mean():.1f} " + r"\\")
    L.append("Best list & " + " & ".join(f"{v:.1f}" for v in LIST[:, 1]) + f" & {LIST[:, 1].mean():.1f} & 1.0 " + r"\\")
    L += [r"\midrule", r"& \multicolumn{6}{c}{Misses at site (\%)} & & \\ \cmidrule(lr){2-7}"]
    for k, n in ROW:
        L.append(f"{n} & " + " & ".join(pc(v) for v in M[k][:, 0, 0]) + f" & {pc(M[k][:, 0, 0].mean())} & " + r"\\")
    L.append("Best list & " + " & ".join(pc(v) for v in LIST[:, 0]) + f" & {pc(LIST[:, 0].mean())} & " + r"\\")
    (H / "tab_real.tex").write_text("\n".join(L + [r"\bottomrule", r"\end{tabular}"]) + "\n")
    # simulated: G35 (one per round), G36 (four per round, joint picks, development only)
    Q = {}
    for f, kind in (("G35/summary_dev.txt", "dev"), ("G35/summary_nepal.txt", "nepal"), ("G36/summary.txt", "joint")):
        for b in re.split(r"\n(?=noise )", (P / f).read_text().split("\nMEASURED")[0])[1:]:
            s, n = re.match(r"noise ([\d.]+) dB, (\d)", b).groups()
            g = lambda t: tuple(map(float, re.search(rf"^{re.escape(t)} +([\d.]+) \(([\d.]+)\)", b, re.M).groups()))  # noqa: E731
            net = np.mean([g(f"net {i}") for i in range(3)], 0)
            q = re.search(r"against GP-UCB: ([+-][\d.]+)% \[(-?[\d.]+)%, (-?[\d.]+)%\]", b).groups()
            Q[kind, float(s), int(n)] = net, g("GP-UCB"), min(g("BeamCount"), g("BeamCount with noise")), q
    L = [r"\begin{tabular}{@{}llrrrr@{}}", r"\toprule", r"Beams per round & Noise & Network & GP-UCB & BeamCount & Saving over GP-UCB \\", r"\midrule"]

    def row(k, a):
        n, gp, bc, q = Q[k]
        L.append(f"{a} & {k[1]:g} dB & " + " & ".join(f"{v[0]:.1f} ({100 * v[1]:.1f})" for v in (n, gp, bc)) + f" & ${float(q[0]):.0f}$\\% [${float(q[1]):.0f}$, ${float(q[2]):.0f}$] " + r"\\")
    for kind, t in (("dev", "Five development cities"), ("nepal", "Four cities in Nepal")):
        L.append(rf"\multicolumn{{6}}{{@{{}}l}}{{\emph{{{t}}}}} \\")
        for s in (0., .5, 1.):
            row((kind, s, 1), "1")
        for s in (.5, 1.):
            row((kind, s, 4), "4, independent picks")
        if kind == "dev":
            for s in (.5, 1.):
                row(("joint", s, 4), "4, joint picks")
            L.append(r"\midrule")
    (H / "tab_sim.tex").write_text("\n".join(L + [r"\bottomrule", r"\end{tabular}"]) + "\n")


def numbers():
    """Numbers of the measured section as LaTeX commands."""
    mean, ix = lambda k, a=0, c=1: M[k][:, a, c].mean(), np.random.default_rng(0).integers(0, 6, (4000, 6))  # noqa: E731
    worst = lambda k: f"{100 * M[k][:, 2, 0].max():.1f}"  # noqa: E731

    def save_(a, b):
        return f"{100 * (1 - a.mean() / b.mean()):.0f}", "[" + ", ".join(f"{100 * v:.0f}" for v in np.percentile(1 - a[ix].mean(1) / b[ix].mean(1), [2.5, 97.5])) + "]"
    lead, li, gp = M["net4"][:, 0, 1], LIST[:, 1], M["gp4"][:, 0, 1]
    (sl, cl), (sg, cg) = save_(lead, li), save_(lead, gp)
    (sc, cc) = save_(M["net1"][:, 0, 1], M["count1"][:, 0, 1])
    by = (li - lead) / (M["net4"][:, 0, 2] - 1)
    N = dict(copyNet=worst("net4"), copyGP=worst("gp4"), copyNetOne=worst("net1"), copyCount=worst("count1"), copyGPOne=worst("gp1"), localMax=f"{100 * max(M[k][:, 0, 0].max() for k in M):.1f}",
             leadR=f"{lead.mean():.1f}", leadRounds=f"{mean('net4', 0, 2):.1f}", listR=f"{li.mean():.1f}", gpfR=f"{gp.mean():.1f}", saveList=sl, saveListCI=cl, saveGP=sg, saveGPCI=cg, netCount=sc, netCountCI=cc.replace('-', '$-$'),
             sitesFewer={6: "all six", 5: "five of six", 4: "four of six"}.get(int(((lead < li) & (lead < gp)).sum()), "some"), netOne=f"{mean('net1'):.1f}", countOne=f"{mean('count1'):.1f}", gpOne=f"{mean('gp1'):.1f}",
             commonR=f"{mean('net4', 1):.1f}", commonMiss=f"{100 * M['net4'][:, 1, 0].min():.0f} to {100 * M['net4'][:, 1, 0].max():.0f}", breakeven=f"{(li.mean() - lead.mean()) / (mean('net4', 0, 2) - 1):.1f}",
             breakRange=f"{by.min():.1f} to {by.max():.0f}", breakOne=f"{(li.mean() - mean('net1')) / (mean('net1', 0, 2) - 1):.1f}", payback=f"{44 * 64 / (64 - lead.mean()):.0f}")
    (H / "numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in N.items()))
    print((H / "numbers.tex").read_text())


if __name__ == "__main__":
    threshold(), cost(), table(), numbers()
    print((H / "tab_real.tex").read_text(), (H / "tab_sim.tex").read_text())

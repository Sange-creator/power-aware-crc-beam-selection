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
X = np.load(P / "G39/table64.npz")  # GP-EI, site x rule x split x 3
M |= {k: X[k].mean(2) for k in ("ei1", "ei4")}
_r = np.load(P / "G46/rounds.npz")["R"]  # settings x site x (with climb, one round) x (miss, readings, rounds)
S6 = np.load(P / "G63/table.npz")  # Site 6 with the right direction (E42); the other searches keep their old Site 6 values
_r = S6["lists"]
for _k, _m in (("net4", "net_mixed"), ("ei4", "gp_mixed")):
    for _j, _i in ((0, 0), (2, 1)):  # local, copied at 10%
        M[_k][5, _j] = S6[_m][5:, _i].mean(0)
LIST, ONE = [min(_r[:, :, i], key=lambda v: v[:, 1].mean()) for i in (0, 1)]  # the stronger of the two tuned versions
ROW = (("net4", "Network, 4 per round"), ("ei4", "GP-EI, 4 per round"), ("gp4", "GP-UCB, 4 per round"), ("net1", "Network, 1 per round"), ("count1", "BeamCount, 1 per round"), ("ei1", "GP-EI, 1 per round"), ("gp1", "GP-UCB, 1 per round"))


def save(f, name):
    f.savefig(H / f"{name}.pdf", bbox_inches="tight", pad_inches=.02)
    f.savefig(H / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=.02)
    plt.close(f)


def g61(m):
    """G61 with Site 6 from G63: site x rule (local, copied at 10, 5, 2, 1%, local strict) x (miss, readings, rounds) on mixed drives (no strict rule), and x miss % and mean readings in recorded order"""
    six = lambda v: np.concatenate([v[:5], v[5:].mean(0, keepdims=True)])  # noqa: E731
    r = six(S6[f"{m}_order"][:, :, 0])
    return six(S6[f"{m}_mixed"]), 100 * r[..., 0], r[..., 1].mean(0)


def threshold():
    x, r, _ = g61("net")
    f, ax = plt.subplots(1, 2, figsize=(3.45, 1.95), sharey=True)
    S = ((1, "copied, 10%", OR, "D"), (0, "19 local users", GR, "s"), (2, "copied, 5%", BL, "o"), (3, "copied, 2%", INK, "^"))
    for a, v, t in ((ax[0], 100 * x[:, :, 0], "Mixed drives"), (ax[1], r, "Recorded order")):
        for i, n, c, k in S:
            a.plot(np.arange(6), v[:, i], k, color=c, ms=4.5, label=n)
        a.axhline(10, color=INK, lw=.7, ls=(0, (4, 3)))
        a.set_xticks(range(6), range(1, 7))
        a.set_xlabel("Measured site")
        a.set_title(t, fontsize=8)
        a.grid(axis="y", color="#eeeeee", lw=.6)
        a.set_axisbelow(True)
    ax[0].set_ylabel("Misses (%)")
    ax[0].set_ylim(0, 32)
    f.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(.53, -.19), handletextpad=.1, columnspacing=.9)
    f.tight_layout(w_pad=.8)
    save(f, "fig_threshold")


def cost():
    f, a = plt.subplots(figsize=(3.45, 1.9))
    c = np.linspace(0, 30, 50)
    S = (("Network, 4 per round", M["net4"], BL, "-"), ("GP-EI, 4 per round", M["ei4"], OR, "-"), ("Network, 1 per round", M["net1"], BL, (0, (4, 2))), ("BeamCount, 1 per round", M["count1"], GR, (0, (4, 2))), ("Best list", LIST, INK, "-"), ("One-round list", ONE, INK, (0, (1, 1.2))))
    for t, m, col, ls in S:
        r, d = (m[:, 1].mean(), m[:, 2].mean()) if m.ndim == 2 else (m[:, 0, 1].mean(), m[:, 0, 2].mean())
        a.plot(c, r + c * d, color=col, ls=ls, lw=1.6, label=t)
    n = M["net4"][:, 0]
    x = (ONE[:, 1] - n[:, 1]) / (n[:, 2] - 1)  # crossing with the one-round list, by site; the axis ends at 30
    for q in (14, 28):
        a.axvline(q, color=GR, lw=.8, ls=(0, (1, 2)))
    a.plot([max(x.min(), 0), min(x.max(), 30)], [3, 3], color=GR, lw=3, solid_capstyle="butt", alpha=.6)
    a.plot((ONE[:, 1].mean() - n[:, 1].mean()) / (n[:, 2].mean() - 1), 3, "|", color=INK, ms=7)
    a.set(xlim=(0, 30), ylim=(0, 60), xlabel="Cost of one feedback round (in beam readings)", ylabel="Total cost (readings)")
    a.grid(color="#eeeeee", lw=.6)
    a.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(.47, -.24), ncol=2, handlelength=2.6)
    save(f, "fig_cost")


def method():
    """Overview, no data. Drawn at print size: 7.16 in wide, so font sizes are the printed ones."""
    f = plt.figure(figsize=(7.16, 1.86))
    a = f.add_axes([0, 0, 1, 1])
    a.set(xlim=(0, 7.16), ylim=(0, 1.86))
    a.axis("off")

    def box(x, y, w, h, t, col=INK, fill="white", lw=.8):
        a.add_patch(plt.Rectangle((x, y), w, h, fc=fill, ec=col, lw=lw))
        a.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=7.5, color=INK, linespacing=1.25)

    def arrow(*p, col=INK):  # through the points p, head at the last
        a.plot(*zip(*p[:-1]), color=col, lw=.9, solid_capstyle="butt")
        a.annotate("", p[-1], p[-2], arrowprops=dict(arrowstyle="-|>", color=col, lw=.9, shrinkA=0, shrinkB=0, mutation_scale=7))

    def word(x, y, t, **k):
        a.text(x, y, t, **{"fontsize": 7.5, "color": INK, "ha": "center", "va": "center"} | k)
    for x, w, t in ((.03, 1.42, "1  Simulated cities"), (1.67, 1.5, "2  New site, once"), (3.39, 3.74, "3  New site, each user")):
        a.add_patch(plt.Rectangle((x, .03), w, 1.58, fc="#f5f5f5", ec="none"))
        word(x, 1.74, t, ha="left", fontsize=8, weight="bold")
    box(.13, .93, 1.22, .55, "Train the search\nin 24 cities")
    word(.74, .48, "Not trained again\nat the new site", style="italic")
    box(1.77, .93, 1.3, .55, "25 context sweeps\ndescribe the site", BL)
    box(1.77, .16, 1.3, .55, "Threshold: copied, or\nset with 19 users", OR)
    box(3.49, .93, .92, .55, "Read\nfour beams", BL)
    box(4.72, .93, 1.02, .55, "Estimate the\nmiss chance", BL)
    box(6.05, .93, .98, .55, "Serve\none beam", lw=1.4)
    box(4.72, .16, 1.02, .55, "Below the\nthreshold?", OR)
    box(6.05, .16, .98, .55, "Fallback:\nscan the beams")
    arrow((1.35, 1.205), (1.77, 1.205))
    arrow((3.07, 1.205), (3.49, 1.205), col=BL)
    arrow((2.42, .93), (2.42, .71))
    arrow((3.07, .25), (4.72, .25), col=OR)
    arrow((4.41, 1.205), (4.72, 1.205))
    arrow((5.23, .93), (5.23, .71))
    arrow((4.72, .55), (3.95, .55), (3.95, .93))
    word(4.32, .64, "no: go on")
    arrow((5.74, .60), (5.895, .60), (5.895, 1.205), (6.05, 1.205))
    word(5.87, .80, "yes", ha="right")
    arrow((5.74, .30), (6.05, .30))
    word(5.895, .20, "limit", va="top")
    arrow((6.54, .71), (6.54, .93))
    save(f, "fig_method")


def sim():
    """SIMULATED, Nepal cities: the rows of tab_sim, from the same files (G39; joint picks G47)."""
    num = lambda t, b: float(re.search(rf"^{re.escape(t)} +([\d.]+) \(", b, re.M)[1])  # noqa: E731
    gain = lambda t, b: [float(v) for v in re.search(rf"{t} against GP-EI: ([+-][\d.]+)% \[(-?[\d.]+)%, (-?[\d.]+)%\]", b).groups()]  # noqa: E731
    parts = lambda p: re.split(r"\n(?=noise )", (P / p).read_text())[1:]  # noqa: E731
    J = {re.match(r"noise ([\d.]+)", b)[1]: b for b in parts("G47/summary.txt")}
    D = {"1": [], "4": []}  # noise, network, GP-EI, GP-UCB, saving and its interval
    for b in parts("G39/summary_nepal.txt"):
        s, n = re.match(r"noise ([\d.]+) dB, (\d)", b).groups()
        src, t, g = (b, "network", "network") if n == "1" else (J[s], "network, joint", "joint")
        D[n].append([float(s), num(t, src), num("GP-EI", b), num("GP-UCB", b), *gain(g, src)])
    f, ax = plt.subplots(2, 2, figsize=(3.45, 2.75), sharex=True, sharey="row", height_ratios=(1.5, 1))
    for j, (n, t) in enumerate((("4", "Four beams per round"), ("1", "One beam per round"))):
        d, a, b = np.array(D[n]).T, ax[0, j], ax[1, j]
        for y, l, col, m, ls, dx in ((d[3], "GP-UCB", GR, "^", (0, (1, 1.2)), 0), (d[2], "GP-EI", OR, "s", (0, (4, 2)), .04), (d[1], "Network", BL, "o", "-", -.04)):  # dx: markers side by side
            a.plot(d[0] + dx, y, color=col, marker=m, mfc="white" if l == "GP-EI" else col, ls=ls, ms=4.5, lw=1.4, label=l)
        b.errorbar(d[0], d[4], yerr=(d[4] - d[5], d[6] - d[4]), color=BL, fmt="o", ms=4.5, lw=1.2, capsize=2.5)
        b.axhline(0, color=INK, lw=.7)
        a.set_title(t, fontsize=8)
        b.set(xticks=(0, .5, 1), xticklabels=("0", "0.5", "1"), xlim=(-.12, 1.12), xlabel="Reading noise (dB)")
        for q in (a, b):
            q.grid(axis="y", color="#eeeeee", lw=.6)
            q.set_axisbelow(True)
    ax[0, 0].text(0, 14.6, "not\nrun", ha="center", va="center", fontsize=7.5, color="#666666")
    ax[0, 0].set(ylim=(0, 38), ylabel="Readings")
    ax[1, 0].set(ylim=(-16, 32), yticks=(-10, 0, 10, 20, 30), ylabel="Saving over\nGP-EI (%)")
    h, l = ax[0, 0].get_legend_handles_labels()
    f.tight_layout(w_pad=.8, h_pad=.6)
    f.legend(h[::-1], l[::-1], loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(.55, .02), handlelength=2.6)
    save(f, "fig_sim")


def table():
    pc = lambda v: f"{100 * v:.1f}"  # noqa: E731
    L = [r"\begin{tabular}{@{}lrrrrrrrr@{}}", r"\toprule", r"& \multicolumn{6}{c}{Readings at site} & & \\ \cmidrule(lr){2-7}", r"Search & 1 & 2 & 3 & 4 & 5 & 6 & Mean & Rounds \\", r"\midrule"]
    for k, n in ROW:
        m = M[k][:, 0]
        L.append(f"{n} & " + " & ".join(f"{v:.1f}" for v in m[:, 1]) + f" & {m[:, 1].mean():.1f} & {m[:, 2].mean():.1f} " + r"\\")
    for n, m in (("Best list", LIST), ("One-round list", ONE)):
        L.append(f"{n} & " + " & ".join(f"{v:.1f}" for v in m[:, 1]) + f" & {m[:, 1].mean():.1f} & {m[:, 2].mean():.1f} " + r"\\")
    F = np.load(P / "G48/table.npz")["loss_fixed"]  # G22 played again: site x (.., misses 3, .., readings 5, rounds 6)
    L.append("Fixed search & " + " & ".join(f"{v:.1f}" for v in F[:, 5]) + f" & {F[:, 5].mean():.1f} & {F[:, 6].mean():.1f} " + r"\\")
    L += [r"\midrule", r"& \multicolumn{6}{c}{Misses at site (\%)} & & \\ \cmidrule(lr){2-7}"]
    for k, n in ROW:
        L.append(f"{n} & " + " & ".join(pc(v) for v in M[k][:, 0, 0]) + f" & {pc(M[k][:, 0, 0].mean())} & " + r"\\")
    for n, m in (("Best list", LIST), ("One-round list", ONE)):
        L.append(f"{n} & " + " & ".join(pc(v) for v in m[:, 0]) + f" & {pc(m[:, 0].mean())} & " + r"\\")
    L.append("Fixed search & " + " & ".join(pc(v) for v in F[:, 3]) + f" & {pc(F[:, 3].mean())} & " + r"\\")
    (H / "tab_real.tex").write_text("\n".join(L + [r"\bottomrule", r"\end{tabular}"]) + "\n")
    # simulated: BeamCount from G35, the rest from G39 (development with 4 per round: joint picks)
    L = [r"\begin{tabular}{@{}llrrrrr@{}}", r"\toprule", r"Beams per round & Noise & Network & GP-EI & GP-UCB & BeamCount & Saving over GP-EI \\", r"\midrule"]
    for kind, t in (("dev", "Five development cities"), ("nepal", "Four cities in Nepal")):
        L.append(rf"\multicolumn{{7}}{{@{{}}l}}{{\emph{{{t}}}}} \\")
        B = {re.match(r"noise ([\d.]+) dB, (\d)", b).groups(): b for b in re.split(r"\n(?=noise )", (P / f"G35/summary_{kind}.txt").read_text())[1:]}
        for b in re.split(r"\n(?=noise )", (P / f"G39/summary_{kind}.txt").read_text())[1:]:
            s, n = key = re.match(r"noise ([\d.]+) dB, (\d)", b).groups()
            g = lambda t, b: tuple(map(float, re.search(rf"^{re.escape(t)} +([\d.]+) \(([\d.]+)\)", b, re.M).groups()))  # noqa: E731
            q = [float(v) for v in re.search(r"network against GP-EI: ([+-][\d.]+)% \[(-?[\d.]+)%, (-?[\d.]+)%\]", b).groups()]
            v = g("network", b), g("GP-EI", b), g("GP-UCB", b), min(g("BeamCount", B[key]), g("BeamCount with noise", B[key]))
            how = "" if n == "1" else ", joint picks" if kind == "dev" else ", independent picks"
            L.append(f"{n}{how} & {float(s):g} dB & " + " & ".join(f"{a:.1f} ({100 * m:.1f})" for a, m in v) + f" & ${q[0]:.0f}$\\% [${q[1]:.0f}$, ${q[2]:.0f}$] " + r"\\")
        if kind == "dev":
            L.append(r"\midrule")
        else:  # G47: joint picks, run once later
            A = np.load(P / "G47/table.npz")["A"][:, :, 2:, 3, 1].mean(2)
            miss = {x: np.mean([v[i].mean() for i in (slice(9), slice(9, 12), slice(12, 15), slice(15, 18))]) for x, v in zip((.5, 1.), A)}
            for b in re.split(r"\n(?=noise )", (P / "G47/summary.txt").read_text())[1:]:
                x = float(re.match(r"noise ([\d.]+) dB", b)[1])
                w = {n: re.search(rf"^{re.escape(n)} +([\d.]+) \(([\d.]+)\)", b, re.M).groups() for n in ("network, joint",)}
                q = [float(v) for v in re.search(r"joint against GP-EI: ([+-][\d.]+)% \[(-?[\d.]+)%, (-?[\d.]+)%\]", b).groups()]
                c = next(l for l in L if l.startswith(f"4, independent picks & {x:g} dB")).split(" & ")
                c = " & ".join(c[3:6])  # rivals as in the rows above
                L.append(f"4, joint picks & {x:g} dB & " + f"{float(w['network, joint'][0]):.1f} ({100 * miss[x]:.1f}) & {c} & ${q[0]:.0f}$\\% [${q[1]:.0f}$, ${q[2]:.0f}$] " + r"\\")
    (H / "tab_sim.tex").write_text("\n".join(L + [r"\bottomrule", r"\end{tabular}"]) + "\n")


def budget():
    """G40: local sweeps"""
    t, e = np.load(P / "G40/table.npz"), np.load(P / "G40/table_ei.npz")["ei"]
    sl = {9: slice(1, 11), 19: slice(0, 1)}
    f = {k: (lambda i, n, k=k: t[k][i][:, :, sl[n]].mean((1, 2))) for k in ("net", "gp", "list")} | {"ei": lambda i, n: e[i][:, :, :, sl[n]].mean((1, 2, 3))}
    L = [r"\begin{tabular}{@{}rrrrrrr@{}}", r"\toprule", r"Context & Calibr. & Total & Network & GP-EI & GP-UCB & Best list \\", r"\midrule"]
    for c, n in sorted(((c, n) for c in (3, 6, 12, 25) for n in (9, 19)), key=sum):
        i = (3, 6, 12, 25).index(c)
        L.append(f"{c} & {n} & {c + n} & " + " & ".join(f"{f[k](i, n)[:, 1].mean():.1f}" for k in ("net", "ei", "gp", "list")) + r" \\")
    (H / "tab_budget.tex").write_text("\n".join(L + [r"\bottomrule", r"\end{tabular}"]) + "\n")


def order():
    """G44: recorded order"""
    t = (P / "G44/summary.txt").read_text()
    L = [r"\begin{tabular}{@{}llrrrrrrrr@{}}", r"\toprule", r"& New & \multicolumn{6}{c}{Misses at site (\%)} & Sites & \\ \cmidrule(lr){3-8}", r"Search & sweeps & 1 & 2 & 3 & 4 & 5 & 6 & kept & Read. \\", r"\midrule"]
    for k, n in (("network", "Network"), ("GP-EI", "GP-EI"), ("list", "Best list"), ("fixed search", "Fixed search")):
        for a, w in (("never", "no"), ("every drive", "yes")):
            m, c, r = re.search(rf"^ +{k} +{a} +misses \[(.*?)\] kept at (\d) of 6 \| readings \[.*?\] mean ([\d.]+)", t, re.M).groups()
            v = [float(x) for x in m.split()]
            assert len(v) == 6 and sum(x <= 12 for x in v) == int(c)
            i = int(a != "never")
            if k in ("network", "GP-EI"):  # Site 6 from G63
                u = S6["net_order" if k == "network" else "gp_order"][:, 0, i]
                r, v[5] = np.r_[u[:5, 1], u[5:, 1].mean()].mean(), 100 * u[5:, 0].mean()
            if k == "list":
                r, v[5] = S6[f"best list_roll{i}"][:, 1].mean(), 100 * S6[f"best list_roll{i}"][5, 0]
            c = sum(x <= 12 for x in v)
            L.append(f"{n} & {w} & " + " & ".join(f"{x:.1f}" for x in v) + f" & {c} & {float(r):.1f} " + r"\\")
    z = np.load(P / "G48/order.npz")  # BeamCount, one beam per round: draw x run x drive x arm x (miss, readings, rounds, loss)
    q = {g: z[g].mean((0, 1, 2)) for g in z.files}
    v = np.array([q[g] for g in "ABEFH"] + [(q["C1"] + q["C2"]) / 2])
    L[9:9] = [f"BeamCount & {w} & " + " & ".join(f"{100 * x:.1f}" for x in v[:, i, 0]) + f" & {(v[:, i, 0] <= .12).sum()} & {v[:, i, 1].mean():.1f} " + r"\\" for i, w in ((0, "no"), (2, "yes"))]  # after GP-EI
    (H / "tab_order.tex").write_text("\n".join(L + [r"\bottomrule", r"\end{tabular}"]) + "\n")


def main_table():
    """The one table of the main text (G61, G37, G44, G46), the table of all copied levels, and the numbers of G61. After order()."""
    o = {}
    for line in (H / "tab_order.tex").read_text().splitlines():
        c = [x.strip(" \\") for x in line.split("&")]
        if len(c) == 10 and c[1] in ("no", "yes"):
            v = [float(x) for x in c[2:8]]
            o[c[0], c[1]] = f"{np.mean(v):.1f} ({max(v):.1f}) & {c[9]}"
    fx = [[float(x) for x in s.split("&") if x.strip()] for s in re.findall(r"Fixed search & (.*?) \\\\", (H / "tab_real.tex").read_text())]
    mw = lambda v: f"{np.mean(v):.1f} ({max(v):.1f})"  # noqa: E731
    L = [r"\begin{tabular}{@{}llrrrr@{}}", r"\toprule", r"& & \multicolumn{2}{c}{Mixed drives} & \multicolumn{2}{c}{Recorded order} \\ \cmidrule(lr){3-4}\cmidrule(l){5-6}", r"Search & Threshold & Misses (\%) & Read. & Misses (\%) & Read. \\", r"\midrule"]
    K, N = [r"\begin{tabular}{@{}llrrrrrrrr@{}}", r"\toprule", r"Search & Level & 1 & 2 & 3 & 4 & 5 & 6 & Mean & Read. \\"], []
    for m, n, pre in (("net", "Network", "c"), ("gp", "GP-EI", "g")):
        x, r, rd = g61(m)
        for i, w in ((1, r"copied, 10\%"), (2, r"copied, 5\%"), (3, r"copied, 2\%"), (4, r"copied, 1\%"), (0, "local")):
            if (m, i) != ("net", 4):
                L.append(f"{n} & {w} & {mw(100 * x[:, i, 0])} & {x[:, i, 1].mean():.1f} & {mw(r[:, i])} & {rd[i]:.1f} " + r"\\")
        L.append(f"{n} & local, strict & -- & -- & {mw(r[:, 5])} & {rd[5]:.1f} " + r"\\")
        L += [f"{n} & local, renewed & -- & -- & {o[n, 'yes']} " + r"\\", r"\midrule"]
        for t, v, q in (("Mixed", 100 * x[:, :, 0], x[:, :, 1].mean(0)), ("Order", r, rd)):
            K.append(r"\midrule")
            for i, a in ((1, 10), (2, 5), (3, 2), (4, 1)):
                K.append(f"{n if i == 1 else ''} & {t}, {a}\\% & " + " & ".join(f"{u:.1f}" for u in v[:, i]) + f" & {v[:, i].mean():.1f} & {q[i]:.1f} " + r"\\")
        for i, w in ((1, "Ten"), (2, "Five"), (3, "Two")):
            N += [f"\\newcommand{{\\{pre}{w}{k}}}{{{v:.1f}}}" for k, v in (("M", 100 * x[:, i, 0].mean()), ("W", 100 * x[:, i, 0].max()), ("R", x[:, i, 1].mean()))]
    b = LIST
    L.append(f"Best list & local & {mw(100 * b[:, 0])} & {b[:, 1].mean():.1f} & {o['Best list', 'no']} " + r"\\")
    L.append(f"Fixed search & local & {mw(fx[1][:6])} & {fx[0][6]:.1f} & {o['Fixed search', 'no']} " + r"\\")
    (H / "tab_main.tex").write_text("\n".join(L + [r"\bottomrule", r"\end{tabular}"]) + "\n")
    C = [r"\begin{tabular}{@{}llrrrr@{}}", r"\toprule", r"& & \multicolumn{2}{c}{Mirrored} & \multicolumn{2}{c}{Right direction} \\ \cmidrule(lr){3-4}\cmidrule(l){5-6}", r"Search & Drives, threshold & Misses (\%) & Read. & Misses (\%) & Read. \\", r"\midrule"]
    for m, n in (("net", "Network"), ("gp", "GP-EI")):
        a = np.load(P / f"G61/mixed_{m}.npz")
        for d, u, v in (("mixed", np.array([a[g].mean((0, 1)) for g in ("C1", "C2")]), S6[f"{m}_mixed"][5:]), ("order", S6[f"{m}_order_old"][5:, :, 0], S6[f"{m}_order"][5:, :, 0])):
            for i, w in ((0, "local"), (2, r"5\%"), (3, r"2\%")):
                x, y = u[:, i].mean(0), v[:, i].mean(0)
                C.append(f"{n} & {d}, {w} & {100 * x[0]:.1f} & {x[1]:.1f} & {100 * y[0]:.1f} & {y[1]:.1f} " + r"\\")
    old = np.load(P / "G46/rounds.npz")["R"][1, 5]
    for i, n in enumerate(("Best list", "One-round list")):
        x, y = old[i], S6["lists"][1, 5, i]
        C.append(f"{n} & mixed, local & {100 * x[0]:.1f} & {x[1]:.1f} & {100 * y[0]:.1f} & {y[1]:.1f} " + r"\\")
    (H / "tab_six.tex").write_text("\n".join(C + [r"\bottomrule", r"\end{tabular}"]) + "\n")
    (H / "tab_copy.tex").write_text("\n".join(K + [r"\bottomrule", r"\end{tabular}"]) + "\n")
    with open(H / "numbers.tex", "a") as f:
        f.write("\n".join(N) + "\n")


def ranges():
    """MODEL of G48: smallest and largest change of the rate of the network over the four cases, from its stored table; the row for 28 readings from checks.txt"""
    z = np.load(P / "G48/table.npz")
    Y = {k[5:]: z[k].mean(0) for k in z.files if k.startswith("rate_")}  # dB meaning x SNR x share x cost of a round (0, 14)
    best = np.max([v for k, v in Y.items() if k != "net4"], 0)
    L = [r"\begin{tabular}{@{}llrrr@{}}", r"\toprule", r"Against & Round & $x=5\%$ & $x=20\%$ & $x=50\%$ \\", r"\midrule"]
    for ref, n in ((best, ("Best other", "search")), (Y["oneround"], ("One-round", "list")), (Y["full"], ("Full scan", ""))):
        for r in (0, 1):
            c = 100 * (Y["net4"] / ref - 1)[..., r].reshape(4, 3)
            f = lambda v: f"${v:+.0f}$" if abs(v) >= 50 else f"${v:+.1f}$"  # noqa: E731
            L.append(f"{n[r]} & {(0, 14)[r]} & " + " & ".join(f"{f(a)} to {f(b)}" for a, b in zip(c.min(0), c.max(0))) + r" \\")
        if ref is best:  # 28 readings: only in checks.txt
            t = re.search(r"best other search, a round costs 28 readings: .*?; x 5% \[(.*?)\], 20% \[(.*?)\], 50% \[(.*?)\]", (H / "checks.txt").read_text()).groups()
            L.append(" & 28 & " + " & ".join(f"{f(min(v))} to {f(max(v))}" for v in ([float(x) for x in s.split()] for s in t)) + r" \\")
    (H / "tab_range.tex").write_text("\n".join(L + [r"\bottomrule", r"\end{tabular}"]) + "\n")


def ablation():
    """G38"""
    a, b = (P / "G38/summary64.txt").read_text(), (P / "G38/summary256.txt").read_text()
    L = [r"\begin{tabular}{@{}lrr@{}}", r"\toprule", r"Left out & Readings & Change \\", r"\midrule", r"\multicolumn{3}{@{}l}{\emph{MEASURED, 64 beams, three runs each}} \\"]
    q = float(re.search(r"^full +readings ([\d.]+)", a, re.M)[1])
    L.append(rf"Nothing & {q:.1f} & \\")
    pm = lambda x: f"${100 * float(x) + 1e-6:.0f}$"  # noqa: E731
    for v, t in (("plain", "Varied signals in training"), ("noattn", "Exchange between beam groups"), ("nomatch", "Matching readings to context")):
        c = re.search(rf"^{v} against full: ([+-][\d.]+)% \[ *(-?[\d.]+) +(-?[\d.]+) *\]", a, re.M).groups()
        L.append(f"{t} & {float(re.search(rf'^{v} +readings ([\d.]+)', a, re.M)[1]):.1f} & ${float(c[0]):+.0f}$\\% [{pm(c[1])}, {pm(c[2])}] " + r"\\")
    for s in ("1.0", "0.5"):
        z = re.split(r"\n(?=noise )", b)[1 if s == "1.0" else 2]
        assert z.startswith(f"noise {s}")
        mean = lambda v: np.mean([float(x) for x in re.findall(rf"^{v} \d: +([\d.]+)", z, re.M)])  # noqa: E731
        n = {v: re.search(rf"^ +{v} \((\d) run", z, re.M)[1] for v in ("clean", "strongest", "withheld")}
        w = {"1": "one run each", "3": "three runs each"}[max(n.values())] if len(set(n.values())) == 1 else "runs " + str(n)
        L += [r"\midrule", rf"\multicolumn{{3}}{{@{{}}l}}{{\emph{{SIMULATED, 256 beams, {float(s):g} dB noise, {w}}}}} \\", rf"Nothing & {mean('full'):.1f} & \\"]
        for v, t in (("clean", "Noise in training"), ("strongest", "Learned choice of served beam"), ("withheld", "Telling the noise level")):
            c = [float(x) for x in re.search(rf"^ +{v} \(\d runs?\) against full: ([+-][\d.]+)% \[(-?[\d.]+)%, (-?[\d.]+)%\]", z, re.M).groups()]
            L.append(f"{t} & {mean(v):.1f} & ${c[0]:+.0f}$\\% [${c[1]:.0f}$, ${c[2]:.0f}$] " + r"\\")
    (H / "tab_abl.tex").write_text("\n".join(L + [r"\bottomrule", r"\end{tabular}"]) + "\n")


def numbers():
    """Numbers of the measured section as LaTeX commands."""
    mean, ix = lambda k, a=0, c=1: M[k][:, a, c].mean(), np.random.default_rng(0).integers(0, 6, (4000, 6))  # noqa: E731
    worst = lambda k: f"{100 * M[k][:, 2, 0].max():.1f}"  # noqa: E731

    def save_(a, b):
        return f"{100 * (1 - a.mean() / b.mean()):.0f}", "[" + ", ".join(f"{100 * v:.0f}" for v in np.percentile(1 - a[ix].mean(1) / b[ix].mean(1), [2.5, 97.5])) + "]"
    lead, li, gp = M["net4"][:, 0, 1], LIST[:, 1], M["ei4"][:, 0, 1]  # gp: the stronger Bayesian rival, GP-EI
    (sl, cl), (sg, cg) = save_(lead, li), save_(lead, gp)
    (sc, cc) = save_(M["net1"][:, 0, 1], M["count1"][:, 0, 1])
    by = (ONE[:, 1] - lead) / (M["net4"][:, 0, 2] - 1)
    rd = M["net4"][:, 0, 2]
    be = np.percentile((ONE[:, 1][ix].mean(1) - lead[ix].mean(1)) / (rd[ix].mean(1) - 1), [2.5, 97.5])  # sites redrawn; added 2026-12-29, after the results
    N = dict(copyNet=worst("net4"), copyGP=worst("ei4"), copyNetOne=worst("net1"), copyCount=worst("count1"), copyGPOne=worst("ei1"), localMax=f"{100 * max(M[k][:, 0, 0].max() for k in M):.1f}",
             leadR=f"{lead.mean():.1f}", leadRounds=f"{mean('net4', 0, 2):.1f}", listR=f"{li.mean():.1f}", gpfR=f"{gp.mean():.1f}", saveList=sl, saveListCI=cl, saveGP=sg, saveGPCI=cg, netCount=sc, netCountCI=cc.replace('-', '$-$'),
             sitesFewer={6: "all six", 5: "five of six", 4: "four of six"}.get(int(((lead < li) & (lead < gp)).sum()), "some"), netOne=f"{mean('net1'):.1f}", countOne=f"{mean('count1'):.1f}", gpOne=f"{mean('ei1'):.1f}", ucbR=f"{mean('gp4'):.1f}", ucbOne=f"{mean('gp1'):.1f}", saveUCB=save_(lead, M["gp4"][:, 0, 1])[0],
             commonR=f"{mean('net4', 1):.1f}", commonMiss=f"{100 * M['net4'][:, 1, 0].min():.0f} to {100 * M['net4'][:, 1, 0].max():.0f}", breakeven=f"{(ONE[:, 1].mean() - lead.mean()) / (mean('net4', 0, 2) - 1):.0f}",
             breakCI=f"[{be[0]:.0f}, {be[1]:.0f}]", breakRange=f"{by.min():.0f} to {by.max():.0f}", breakOne=f"{(ONE[:, 1].mean() - mean('net1')) / (mean('net1', 0, 2) - 1):.1f}", noTempe=f"{np.load(P / 'G45/table64.npz')['c23'][:, :, 0, 1].mean():.1f}", listRounds=f"{LIST[:, 2].mean():.1f}", oneR=f"{ONE[:, 1].mean():.1f}", saveOne=save_(lead, ONE[:, 1])[0], saveOneCI=save_(lead, ONE[:, 1])[1], compMax=f"{(ONE[:, 1].mean() - lead.mean()) / mean('net4', 0, 2):.1f}", compFirst=f"{(ONE[:, 1].mean() - lead.mean()) / (mean('net4', 0, 2) + 1):.1f}", payback=f"{44 * 64 / (64 - lead.mean()):.0f}")
    # sites 1, 4, 5 (A, F, H) have towers 38 to 153 m apart on one street: count them as one place, leaving four (added 2026-12-29, after the results)
    pl = lambda v: np.array([v[[0, 3, 4]].mean(), v[1], v[2], v[5]])  # noqa: E731
    f = lambda b: (f"{100 * (1 - pl(lead).mean() / pl(b).mean()):.0f}", "{:.0f} to {:.0f}".format(*(100 * np.sort(1 - pl(lead) / pl(b))[[0, -1]])))  # noqa: E731
    (N["placeList"], N["placeListR"]), (N["placeGP"], N["placeGPR"]) = f(li), f(gp)
    (H / "numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in N.items()))
    print((H / "numbers.tex").read_text())


if __name__ == "__main__":
    threshold(), cost(), method(), sim(), table(), budget(), order(), ranges(), ablation(), numbers(), main_table()
    print(*((H / f"tab_{k}.tex").read_text() for k in ("main", "real", "sim", "budget", "order", "range", "abl")))

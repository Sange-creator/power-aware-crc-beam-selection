"""Figures and tables of the journal draft, read from the result files. python3 paper/journal/figures.py"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

H = Path(__file__).resolve().parent
P = H.parents[1] / "Paper2"
SITE = {"A": ["A"], "B": ["B"], "E": ["E"], "F": ["F"], "H": ["H"], "C": ["C1", "C2"]}
LAB = dict(zip(SITE, ("1", "2", "3", "4", "5", "6")))  # numbering used in the paper
OR, BL, GR, INK = "#f47230", "#257de0", "#8a8a8a", "#191919"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .6,
                     "axes.edgecolor": "#666666", "xtick.color": INK, "ytick.color": INK, "pdf.fonttype": 42})
g22, g25, g17raw = (np.load(P / f) for f in ("G22/results.npz", "G25/more.npz", "G17/results.npz"))
g15raw = {"B": np.load(P / "G25/recorded.npz")["split_B"]}
LOO = {"roll": [(float(a), float(b)) for a, b in re.findall(r"leave-one-out (\S+) \((\d\.\d+)", (P / "G23/summary.txt").read_text().split("split: mean")[1])]}

LOO["split"] = [tuple(np.mean([g25[f"loo_{t}"].mean(0) for t in v], 0)[::-1]) for v in SITE.values()]


def m15(g15=None):
    """site x method x (miss, readings): 3 chosen fixed, 4 free, 6 lookup, 0 local average, 7 kernel"""
    get = (lambda t: g25[f"split_{t}"]) if g15 is None else (lambda t: g15.get(t, np.full((1, 8, 2), np.nan)))  # noqa: E731
    return np.array([np.mean([get(t).mean(0) for t in v], 0) for v in SITE.values()])


def m17(k):
    """site x method x 2 and SE of the miss over drives; 0 lookup, 1 kernel, 2 chosen fixed, 3 free"""
    M, E = [], []
    for v in SITE.values():
        D = [g22[f"roll{k}_{t}"].mean(0) for t in v]
        M.append(np.mean([d.mean(0) for d in D], 0))
        E.append(np.sqrt(np.sum([d[..., 0].var(0, ddof=1) / len(d) for d in D], 0)) / len(v))
    return np.array(M), np.array(E)


def rival17():
    """Best search without position, refreshed or not, within 10% + 2 SE."""
    out = []
    R = {k: m17(k) for k in (1, 0)}
    for i in range(6):
        out.append(min(M[i, j, 1] for M, E in R.values() for j in (2, 3) if M[i, j, 0] <= .1 + 2 * E[i, j]))
    return np.array(out)


def fig_main():
    M = m15()
    f, a = plt.subplots(figsize=(3.45, 2.3))
    y = np.arange(6)[::-1]
    for i in range(6):
        a.plot([M[i, 6, 1], M[i, 4, 1]], [y[i]] * 2, color="#dddddd", lw=1.2, zorder=1)
    for j, c, mk, n in ((6, OR, "o", "Position (Lookup)"), (3, BL, "s", "Chosen fixed search"), (4, GR, "D", "Fixed order")):
        a.scatter(M[:, j, 1], y, s=30, c=c, marker=mk, edgecolor="white", lw=.6, zorder=3, label=n)
    for i in range(6):
        a.text(M[i, 6, 1] + (.45 if M[i, 6, 1] > M[i, 3, 1] else -.45), y[i] + (.28 if M[i, 6, 1] > M[i, 3, 1] else 0), f"{M[i, 6, 1]:.1f}", ha="left" if M[i, 6, 1] > M[i, 3, 1] else "right", va="center", fontsize=7, color=INK)
    a.set_yticks(y, [f"Site {LAB[s]}" for s in SITE])
    a.set_xlim(4, 18)
    a.set_xlabel("Mean readings per request (of 64)")
    a.legend(loc="lower center", bbox_to_anchor=(.45, 1), ncol=3, frameon=False, fontsize=7, handletextpad=.2, columnspacing=1)
    f.savefig(H / "fig_main.pdf", bbox_inches="tight")
    f.savefig(H / "fig_main.png", dpi=200, bbox_inches="tight")


def fig_drift():
    f, ax = plt.subplots(1, 2, figsize=(7.1, 2.2), width_ratios=(1, 1.25))
    (N, En), (R, Er) = m17(0), m17(1)
    a = ax[0]
    x = np.arange(6)
    for d, M, E, c, mk, n in ((-.13, N, En, GR, "D", "never refreshed"), (.13, R, Er, OR, "o", "one sweep per vehicle")):
        a.errorbar(x + d, 100 * M[:, 0, 0], 200 * E[:, 0], fmt=mk, ms=5, color=c, mec="white", mew=.6, elinewidth=1, label=n)
    a.axhline(10, color=INK, lw=.8, ls=(0, (4, 2)))
    a.text(4.45, 10.8, "target", ha="left", fontsize=7)
    a.set_xticks(x, [LAB[s] for s in SITE])
    a.set(xlabel="Site", ylabel="Misses of Lookup (%)", ylim=(0, 34))
    a.legend(frameon=False, fontsize=7, loc="lower center", bbox_to_anchor=(.55, 1), ncol=2, handletextpad=.2, columnspacing=1)
    a = ax[1]
    w = 11
    for v, c, st, n in ((g17raw["B_0"], GR, ":", "never refreshed, as recorded"), (g22["roll0_B"], GR, "-", "never refreshed"), (g22["roll1_B"], OR, "-", "one sweep per vehicle")):
        v = 100 * v.mean(0)[:, 0, 0]
        i = np.arange(26, 26 + len(v))
        a.plot(i[w // 2:-(w // 2)], np.convolve(v, np.ones(w) / w, "valid"), color=c, ls=st, lw=1.8, label=n)
    a.axhline(10, color=INK, lw=.8, ls=(0, (4, 2)))
    a.set(xlabel="Vehicle pass at Site 2, in order", ylabel="Misses (%)", ylim=(0, 62), xlim=(26, 124))
    a.axvline(52.5, ymax=.6, color=INK, lw=.6)
    a.text(53.5, 1.5, "second session starts", fontsize=7)
    a.legend(frameon=False, fontsize=7, loc="upper left")
    for q, s in zip(ax, "ab"):
        q.set_title(f"({s})", loc="left", fontsize=8)
    f.tight_layout(w_pad=2)
    f.savefig(H / "fig_drift.pdf", bbox_inches="tight")
    f.savefig(H / "fig_drift.png", dpi=200, bbox_inches="tight")



def fig_example(name="fig_example", size=(3.45, 2.7), dpi=200):
    e = np.load(P / "G27/example.npz")
    f, ax = plt.subplots(2, 1, figsize=size, sharex=True, height_ratios=(1, 1.9), gridspec_kw={"hspace": .12})
    b = np.arange(1, 65)
    ax[0].bar(b, e["score"], width=.8, color="#dddddd")
    g = np.arange(0, 64, 4)
    ax[0].bar(b[g], e["score"][g], width=.8, color=GR)
    ax[0].set_ylabel("Score")
    ax[0].set_yticks([0, 1])
    ax[0].set_ylim(0, 1.45)
    ax[0].text(1, 1.4, "from nearby sweeps; dark: first grid", fontsize=7, va="top")
    a = ax[1]
    a.plot(b, e["db"], color="#bbbbbb", lw=1, zorder=1)
    a.axhspan(-1, 0, color=OR, alpha=.15, lw=0)
    a.text(64, -1.4, "within 1 dB of the best", ha="right", va="top", fontsize=7)
    a.scatter(b[e["first"]], e["db"][e["first"]], s=26, c=BL, marker="s", edgecolor="white", lw=.6, zorder=3, label=f"list, {int(e['k'])} readings")
    a.scatter(b[e["extra"]], e["db"][e["extra"]], s=30, c=OR, marker="o", edgecolor="white", lw=.6, zorder=4, label=f"climb, {len(e['extra'])} readings")
    a.set(xlabel="Beam", ylabel="Power (dB)", xlim=(0, 65))
    a.legend(frameon=False, fontsize=7, loc="upper right", bbox_to_anchor=(1.01, .76), ncol=2, columnspacing=1, handletextpad=.2)
    f.savefig(H / f"{name}.pdf", bbox_inches="tight")
    f.savefig(H / f"{name}.png", dpi=dpi, bbox_inches="tight")


def tables():
    M = m15()
    L = [r"\begin{tabular}{lccccccc}\toprule", r"Site & Lookup & Lookup, & Kernel & Chosen & Fixed & No-position & Saving of Lookup \\", r" & & leave-one-out & & fixed & order & Lookup & [95\% interval] \\ \midrule"]
    CI = re.findall(r"% \[(\S+)%, (\S+)%\]", (P / "G27/intervals.txt").read_text())[:6]
    for i, s in enumerate(SITE):
        c = [f"{M[i, j, 1]:.1f} ({100 * M[i, j, 0]:.1f})" for j in (6, 7, 3, 4, 0)]
        c.insert(1, f"{LOO['split'][i][0]:.1f} ({100 * LOO['split'][i][1]:.1f})")
        L.append(f"{LAB[s]} & " + " & ".join(c) + f" & {100 * (1 - M[i, 6, 1] / M[i, 3, 1]):.0f}\\% [{float(CI[i][0]):.0f}, {float(CI[i][1]):.0f}] \\\\")
        if s == "B":
            R = m15(g15raw)[i]
            c = [f"{R[j, 1]:.1f} ({100 * R[j, 0]:.1f})" for j in (6, 7, 3, 4, 0)]
            c.insert(1, "--")
            L.append(r"\quad as recorded & " + " & ".join(c) + f" & $-${-100 * (1 - R[6, 1] / R[3, 1]):.0f}\\% \\\\")
    m = M.mean(0)
    c = [f"{m[j, 1]:.1f} ({100 * m[j, 0]:.1f})" for j in (6, 7, 3, 4, 0)]
    c.insert(1, "{:.1f} ({:.1f})".format(np.mean([v[0] for v in LOO["split"]]), 100 * np.mean([v[1] for v in LOO["split"]])))
    L += [r"\midrule", "Mean & " + " & ".join(c) + r" & \\ \bottomrule\end{tabular}"]
    (H / "tab_main.tex").write_text("\n".join(L) + "\n")
    Z = np.array([np.mean([g25[f"parts_{t}"].mean(0) for t in v], 0) for v in SITE.values()])[..., 1].mean(0).reshape(2, 3, 2, 2)  # weights, order, grid, climb
    L = [r"\begin{tabular}{lcccc}\toprule", r"Order of the beams & List only & + climb & + grid & + both \\ \midrule"]
    for n, a, b in (("5 m bin, mean power~\\cite{va}", 1, 0), ("5 m bin, how often best~\\cite{va}", 1, 1), ("Soft weights (Lookup)", 0, 0)):
        L.append(f"{n} & {Z[a, b, 1, 1]:.1f} & {Z[a, b, 1, 0]:.1f} & {Z[a, b, 0, 1]:.1f} & {Z[a, b, 0, 0]:.1f} \\\\")
    L += [r"\midrule", rf"Chosen fixed search, no position & \multicolumn{{4}}{{c}}{{{m[3, 1]:.1f}}} \\ \bottomrule\end{{tabular}}"]
    (H / "tab_parts.tex").write_text("\n".join(L) + "\n")
    (N, En), (R, Er), r = m17(0), m17(1), rival17()
    L = [r"\begin{tabular}{lccccc}\toprule", r"Site & \multicolumn{2}{c}{Lookup misses (\%)} & Lookup & Rival & Requests \\", r" & never & rolling & readings & readings & per sweep \\ \midrule"]
    for i, s in enumerate(SITE):
        bad = R[i, 0, 0] > .1 + 2 * Er[i, 0]
        L.append(f"{LAB[s]} & {100 * N[i, 0, 0]:.1f}{'$^*$' if N[i, 0, 0] > .1 + 2 * En[i, 0] else ''} & {100 * R[i, 0, 0]:.1f}{'$^*$' if bad else ''} & {R[i, 0, 1]:.1f} & {r[i]:.1f} & " + ("--" if bad else f"{64 / (r[i] - R[i, 0, 1]):.0f}") + r" \\")
    L.append(r"\bottomrule\end{tabular}")
    (H / "tab_drift.tex").write_text("\n".join(L) + "\n")

    g24, loo = np.load(P / "G24/results.npz"), np.array(LOO["roll"])
    Z = np.array([np.mean([g24[t].mean((0, 1)) for t in v], 0) for v in SITE.values()])  # site x arm x (miss, readings)
    ok = [int(x) for x in re.findall(r"within the limit at (\d) of 6", (P / "G24/summary.txt").read_text())]
    k = int(re.search(r"roll: .*within the limit at (\d) against", (P / "G23/summary.txt").read_text())[1])
    L = [r"\begin{tabular}{lcccc}\toprule", r"Database / calibration & Readings & Misses & Site 2 & Sites \\ \midrule",
         f"Never renewed & {N[:, 0, 1].mean():.1f} & {100 * N[:, 0, 0].mean():.1f} & {100 * N[1, 0, 0]:.1f} & {(N[:, 0, 0] <= .1 + 2 * En[:, 0]).sum()} \\\\"]
    for n, i in (("Window: 25 / newest 19", 0), ("All older / newest 19", 1), ("All, in turn / all, in turn", 2), ("Window, ACI", 3), ("Never renewed, ACI", 5)):
        L.append(f"{n} & {Z[:, i, 1].mean():.1f} & {100 * Z[:, i, 0].mean():.1f} & {100 * Z[1, i, 0]:.1f} & {ok[i]} \\\\")
    L += [f"Newest 44, leave-one-out & {loo[:, 0].mean():.1f} & {100 * loo[:, 1].mean():.1f} & {100 * loo[1, 1]:.1f} & {k} \\\\", r"\bottomrule\end{tabular}"]
    Z = np.load(P / "G26/results.npz")["raw"]  # drive x arm x (miss, readings)
    Y = np.load(P / "G27/link.npz")
    Y = np.mean([np.mean([Y[t].mean(0) for t in v], 0) for v in SITE.values()], 0)
    K = [r"\begin{tabular}{lcccc}\toprule", r"Share of the interval & \multicolumn{2}{c}{Against full scan} & \multicolumn{2}{c}{Against chosen fixed} \\", r"for 64 readings & 0 dB & 20 dB & 0 dB & 20 dB \\ \midrule"]
    for j, x in enumerate((5, 20, 50)):
        K.append(f"{x}\\% & " + " & ".join(f"+{100 * (Y[3 + 3 * i + j] / Y[o + 3 * i + j] - 1):.1f}\\%" for o in (21, 12) for i in (0, 1)) + r" \\")
    (H / "tab_link.tex").write_text("\n".join(K + [r"\bottomrule\end{tabular}"]) + "\n")
    K = [r"\begin{tabular}{lccc}\toprule", r"Method & Readings & Misses (\%) & Guarantee \\ \midrule"]
    for i, n, y in ((0, "Lookup, leave-one-out (primary)", "no"), (3, "Lookup, 24 map + 9 calibration", "yes"), (4, "Kernel, leave-one-out", "no"), (1, "Chosen fixed search", "no"), (2, "Fixed order", "yes")):
        K.append(f"{n} & {Z[:, i, 1].mean():.1f} & {100 * Z[:, i, 0].mean():.1f} & {y} \\\\")
    (H / "tab_fresh.tex").write_text("\n".join(K + [r"\bottomrule\end{tabular}"]) + "\n")
    (H / "tab_upkeep.tex").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    fig_main(), fig_drift(), fig_example(), fig_example("submission/graphical_abstract", (6.6, 3.0), 300), tables()
    for t in ("main", "parts", "drift", "upkeep", "fresh", "link"):
        print((H / f"tab_{t}.tex").read_text())

"""Paper figures, built only from committed result files (measured DeepSense data).
Run from the project root: python3 paper/figures.py
"""
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper/figs"
OUT.mkdir(parents=True, exist_ok=True)
OURS, FIXED, OTHER = "#257de0", "#f47230", "#9c9c9c"  # validated slots 1, 2; neutral gray
INK, INK2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 8, "font.family": "serif", "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.5, "axes.axisbelow": True})
GROUPS = {"A": "Sites 1–2", "B": "Sites 3–4", "E": "Site 7"}


def bars(ax, labels, series, ylabel, target=None):
    x = np.arange(len(labels))
    wdt = 0.8 / len(series)
    for j, (name, vals, errs, col) in enumerate(series):
        ax.bar(x + (j - (len(series) - 1) / 2) * wdt, vals, wdt * 0.92, yerr=errs, color=col, label=name,
               error_kw=dict(ecolor=INK2, lw=0.6, capsize=1.5))
    if target is not None:
        ax.axhline(target, color=INK, lw=0.8, ls="--", label="Target 10%")
    ax.set_xticks(x, labels)
    ax.set_ylabel(ylabel)


def mc(v):
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


def fig_shift():
    """Week 5: local vs borrowed cutoff miss rate, transfer ranker, 5 fit + 10 calibration."""
    df = pd.read_csv(ROOT / "history/Week5/results.csv.gz")
    d = df[(df.budget == 15) & (df.fit == 5) & (df.ranker == "transfer")]
    g = d.groupby(["group", "split", "rule"]).failure.mean().reset_index()
    series = []
    for rule, name, col in (("power_cp", "Calibrated at new site", OURS), ("source_cp", "Borrowed from other sites", FIXED)):
        st = [mc(g[(g.group == k) & (g.rule == rule)].failure) for k in GROUPS]
        series.append((name, [100 * s[0] for s in st], [200 * s[1] for s in st], col))
    fig, ax = plt.subplots(figsize=(3.4, 2.3))
    bars(ax, list(GROUPS.values()), series, "Miss rate (%)", target=10)
    ax.legend(frameon=False, fontsize=6.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1.2, columnspacing=0.8)
    fig.tight_layout()
    fig.savefig(OUT / "shift.pdf")


def fig_hard():
    """Week 7: miss rate on the hardest third of requests, lookup ranker, 6 + 9."""
    df = pd.read_csv(ROOT / "history/Week7/results.csv.gz")
    d = df[(df.budget == 15) & (df.ranker == "lookup") & (df.stratum == "far")]
    g = d.groupby(["group", "split", "method"]).miss.mean().reset_index()
    series = []
    for m, name, col in (("power_cp", "One fixed length", FIXED), ("norm_cp", "Difficulty-aware (ours)", OURS)):
        st = [mc(g[(g.group == k) & (g.method == m)].miss) for k in GROUPS]
        series.append((name, [100 * s[0] for s in st], [200 * s[1] for s in st], col))
    fig, ax = plt.subplots(figsize=(3.4, 2.3))
    bars(ax, list(GROUPS.values()), series, "Miss rate, hardest third (%)", target=10)
    ax.legend(frameon=False, fontsize=6.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1.2, columnspacing=0.8)
    ax.set_ylim(0, 22)
    fig.tight_layout()
    fig.savefig(OUT / "hard.pdf")


def fig_confirm():
    """Week 8: locked site 8/9. List size and hardest-third miss, fixed length vs ours."""
    df = pd.read_csv(ROOT / "history/Week8/results.csv.gz")
    d = df[df.group == "8/9"]
    g = d.groupby(["split", "budget", "ranker", "method"])[["size", "far_miss", "miss"]].mean().reset_index()
    cells = [(15, "lookup"), (15, "transfer"), (25, "lookup"), (25, "transfer")]
    labels = [f"{b} sweeps\n{r}" for b, r in cells]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.2))
    for ax, col_name, ylabel, target in ((axs[0], "size", "Mean list size (beams of 64)", None),
                                         (axs[1], "far_miss", "Miss rate, hardest third (%)", 10)):
        series = []
        for m, name, col in (("power_cp", "One fixed length", FIXED), ("norm_cp", "Difficulty-aware (ours)", OURS)):
            st = [mc(g[(g.budget == b) & (g.ranker == r) & (g.method == m)][col_name]) for b, r in cells]
            k = 100 if col_name == "far_miss" else 1
            series.append((name, [k * s[0] for s in st], [2 * k * s[1] for s in st], col))
        bars(ax, labels, series, ylabel, target=target)
    axs[0].legend(frameon=False, fontsize=7, loc="upper right")
    axs[1].legend(frameon=False, fontsize=7, loc="upper right", handles=axs[1].get_legend_handles_labels()[0][:1])
    fig.tight_layout()
    fig.savefig(OUT / "confirm.pdf")


if __name__ == "__main__":
    fig_shift()
    fig_hard()
    fig_confirm()
    print("figures written to", OUT)

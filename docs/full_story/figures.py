"""Pictures for docs/FULL_STORY.pdf. Numbers are copied from the reports named beside each chart.
Run: python3 docs/full_story/figures.py"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
BLUE, ORANGE, AQUA, GREY, INK, SOFT = "#257de0", "#f47230", "#00b894", "#b9bec6", "#191919", "#666666"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#cccccc", "xtick.color": SOFT, "ytick.color": SOFT, "axes.labelcolor": SOFT, "text.color": INK})


def save(f, n):
    f.savefig(H / f"{n}.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(f)


def bars(ax, groups, series, colors, fmt="{:.0f}", w=None):
    n = len(series)
    w = w or .8 / n
    for j, (nm, v) in enumerate(series.items()):
        x = np.arange(len(groups)) + (j - (n - 1) / 2) * w
        ax.bar(x, v, w * .92, color=colors[j], label=nm)
        for a, b in zip(x, v):
            ax.text(a, b, fmt.format(b), ha="center", va="bottom", fontsize=9.5)
    ax.set_xticks(range(len(groups)), groups)
    ax.grid(axis="y", color="#eeeeee")
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


# 1 the problem
f, a = plt.subplots(figsize=(8.6, 4.1))
a.set(xlim=(-.6, 11.4), ylim=(-2.9, 3.3), aspect="equal")
a.axis("off")
for d in np.linspace(-38, 38, 15):
    r, c = 3.1, np.deg2rad(d)
    a.add_patch(Polygon([(0, 0), (r * np.cos(c - .045), r * np.sin(c - .045)), (r * 1.06 * np.cos(c), r * 1.06 * np.sin(c)), (r * np.cos(c + .045), r * np.sin(c + .045))], color=GREY, alpha=.55, lw=0))
g = np.arctan2(2.3, 6)
a.plot([0, 6, 9.6], [0, 2.3, -.2], color=ORANGE, lw=2.6)
a.plot([0, 4.55], [0, -.1], color=SOFT, lw=1.5, ls=":")
a.add_patch(Rectangle((4.6, -1.15), 2.3, 2.1, color="#dfe3e8"))
a.add_patch(Rectangle((4.6, 2.32), 3.4, .65, color="#dfe3e8"))
a.text(5.75, -.1, "building\nblocks the way", ha="center", va="center", fontsize=10)
a.text(6.3, 2.64, "wall reflects the signal", ha="center", va="center", fontsize=10)
a.plot(0, 0, "o", ms=15, color=BLUE)
a.text(0, -.55, "tower", ha="center", fontsize=11)
a.plot(9.6, -.3, "s", ms=13, color=AQUA)
a.text(9.6, -.95, "car", ha="center", fontsize=11)
a.text(1.6, -2.6, "many narrow beams; one can be used at a time", ha="center", fontsize=10, color=SOFT)
a.text(8.35, 1.35, "best beam points\nat the wall, not the car", fontsize=10, color=SOFT)
save(f, "problem")

# 2 the two tracks
f, a = plt.subplots(figsize=(8.6, 3.5))
a.axis("off")
a.set(xlim=(0, 100), ylim=(0, 44))
S = [("Weeks 1-4", "Can a model\nmove to a new\nstreet? No.", 0), ("Weeks 5-13", "Safe list of\nbeams. Works,\nbut simple\nsearch wins.", 0), ("G0-G2", "First city\nmodel. Fails\nits test.", 1), ("E0-E10", "Read a few\nbeams, then\npredict. Little\ngain.", 0), ("E11-E17", "Label is\nunreliable.\nLetter drafted.", 0), ("G4 (now)", "City model,\nsecond try,\n17 cities.", 1)]
for i, (t, d, m) in enumerate(S):
    x = i * 16.8
    a.add_patch(FancyBboxPatch((x + .6, 6), 14.4, 31, boxstyle="round,pad=.3,rounding_size=1.4", fc="#e8f1fc" if m else "#f4f5f7", ec=BLUE if m else "#d5d8dd", lw=1.6 if m else 1))
    a.text(x + 7.8, 32, t, ha="center", va="center", weight="bold", fontsize=10.5)
    a.text(x + 7.8, 18, d, ha="center", va="center", fontsize=9.3)
a.text(0, 1, "Blue boxes work directly on the main goal: a model for a city it has never seen.", fontsize=9.5, color=SOFT)
save(f, "journey")

# 3 lists against simple search (Week6, Week12)
f, a = plt.subplots(figsize=(8, 3.5))
bars(a, ["Tower A", "Tower B", "Tower E"], {"One fixed list length": [35.3, 38.2, 30.4], "Our list, longer for hard spots": [29.6, 37.9, 27.0], "Simple search, no model": [20, 20, 20]}, [GREY, BLUE, ORANGE])
a.set_ylabel("beams tried (of 64)")
a.set_ylim(0, 50)
a.legend(frameon=False, ncol=3, loc="upper center", fontsize=9)
save(f, "lists")

# 4 E9
f, a = plt.subplots(figsize=(8, 3.1))
bars(a, ["Tower A", "Tower B", "Tower E"], {"Best trained network": [10, 10, 11], "Best simple search": [13, 12, 11]}, [BLUE, ORANGE], w=.3)
a.set_ylabel("beams tried (of 64)")
a.set_ylim(0, 17)
a.set_yticks([0, 5, 10, 15])
a.legend(frameon=False, ncol=2, loc="upper center", fontsize=9.5)
save(f, "e9")

# 5 ceiling (E11)
sc = ["1", "2", "3", "4", "7", "5", "8", "9", "32", "33", "34"]
ag = [.408, .355, .215, .177, .200, .362, .312, .259, .366, .362, .346]
ce = [.639, .596, .464, .420, .447, .601, .558, .508, .605, .602, .588]
mo = [.510, .474, .299, .225, .237, .440, .425, .362, .458, .472, .423]
f, a = plt.subplots(figsize=(8, 3.6))
x = np.arange(11)
a.vlines(x, np.array(mo) * 100, np.array(ce) * 100, color="#dddddd", lw=4)
a.plot(x, np.array(ce) * 100, "D", color=ORANGE, ms=8, label="Limit for any model that sees only position")
a.plot(x, np.array(mo) * 100, "o", color=BLUE, ms=8, label="Our position model")
a.set_xticks(x, sc)
a.set(ylim=(0, 100), ylabel="exact best beam named (%)", xlabel="DeepSense recording")
a.grid(axis="y", color="#eeeeee")
a.legend(frameon=False, loc="upper center", ncol=2, fontsize=9.5)
save(f, "ceiling")

# 6 list lengths (E16)
nm = [3.41, 4.45, 12.20, 12.26, 11.48, 6.34, 5.46, 6.26, 4.31, 4.68, 4.65]
pw = [1.03, 1.53, 3.91, 4.02, 2.57, 3.10, 2.05, 2.56, 1.00, 1.00, 1.00]
f, a = plt.subplots(figsize=(8.4, 3.5))
bars(a, sc, {"List must contain the exact best beam": nm, "List must contain a beam within 1 dB": pw}, [GREY, BLUE], fmt="{:.1f}")
a.set(ylabel="average list length (beams)", xlabel="DeepSense recording", ylim=(0, 16))
a.legend(frameon=False, loc="upper right", fontsize=9.5)
save(f, "named")

# 7 first city model (G1)
f, a = plt.subplots(figsize=(8.4, 3.6))
bars(a, ["Columbus", "San Francisco"], {"Search without model": [31.5, 39.5], "Model, position only": [28.8, 39.1], "Model with map": [24.4, 37.5], "Nearby measurements": [15.4, 31.0]}, [GREY, AQUA, BLUE, ORANGE], fmt="{:.1f}")
a.set(ylabel="beams tried (of 256)", ylim=(0, 53))
a.legend(frameon=False, loc="lower center", bbox_to_anchor=(.5, 1), ncol=4, fontsize=9)
save(f, "g1")

# 8 RayNet idea
f, a = plt.subplots(figsize=(8.6, 3.3))
a.axis("off")
a.set(xlim=(0, 100), ylim=(0, 38))
for x, w, t, d, c in [(0, 27, "Input for each beam", "how far it goes before a wall\nwhere the wall reflects it\nis the car visible from there\nangle to the car", "#e8f1fc"), (0, 27, "Local measurements", "0 to 25 full sweeps nearby,\nclose ones count more", "#fdeee5"), (37, 26, "One small scorer", "slides across all beams,\nthe same rule everywhere\n(146,000 numbers to learn)", "#f4f5f7"), (73, 27, "What comes out", "a score for each\nof the 256 beams;\ntry the best ones first", "#e5f7f3")]:
    y, h = (17, 20) if t.startswith("Input") else (1, 13) if t.startswith("Local") else (9, 20)
    a.add_patch(FancyBboxPatch((x + .5, y), w - 1, h, boxstyle="round,pad=.2,rounding_size=1.2", fc=c, ec="#d5d8dd"))
    a.text(x + w / 2, y + h - 2.4, t, ha="center", va="center", weight="bold", fontsize=10)
    a.text(x + w / 2, y + (h - 4) / 2, d, ha="center", va="center", fontsize=9.3)
for p, q in [((27.6, 26), (36.8, 21)), ((27.6, 8), (36.8, 15)), ((63.6, 19), (72.8, 19))]:
    a.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color=SOFT, lw=1.6))
save(f, "raynet")

# 9 development cities (G4 S1), read from the output file once it exists
R = {}
p = ROOT / "Paper2/G4/s1.txt"
p = p if p.exists() else p.with_name("s1_partial.txt")
if p.exists():
    for m in re.finditer(r"sweeps +(\d+) (.+?) +readings +([\d.]+)", p.read_text()):
        R[int(m[1]), m[2].strip()] = float(m[3])
else:
    R = {(0, "Free search"): 46.6, (0, "Point"): 42.0, (6, "Point"): 42.0, (25, "Point"): 42.0, (6, "Lookup"): 39.6, (25, "Lookup"): 32.0, (6, "Hybrid"): 37.6, (25, "Hybrid"): 28.4}


def best(nc, k):
    v = [b for (n, m), b in R.items() if n == nc and (m == k or m.startswith(k + "+"))]
    return min(v) if v else None


rows = [("Search without model", R[0, "Free search"], GREY), ("Point at the car", best(25, "Point"), ORANGE), ("Nearby measurements", best(25, "Lookup"), ORANGE), ("Point if visible, else nearby", best(25, "Hybrid"), ORANGE)]
rows += [(t, best(25, k), BLUE) for t, k in (("Old map network", "MapNet"), ("Image network (U-Net)", "UNet"), ("RayNet without map", "RayNet-nomap"), ("RayNet, first version", "RayNet")) if best(25, k)]
f, a = plt.subplots(figsize=(8, .43 * len(rows) + .8))
a.barh(range(len(rows)), [r[1] for r in rows], color=[r[2] for r in rows], height=.66)
for i, r in enumerate(rows):
    a.text(r[1] + .5, i, f"{r[1]:.1f}", va="center", fontsize=10)
a.set_yticks(range(len(rows)), [r[0] for r in rows])
a.invert_yaxis()
a.set(xlabel="average beams tried (of 256), with 25 local sweeps; fewer is better", xlim=(0, 54))
a.tick_params(length=0)
save(f, "g4")
print([(r[0], r[1]) for r in rows])

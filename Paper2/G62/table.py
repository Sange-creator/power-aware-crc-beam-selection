"""tab_fresh.tex for the paper from main.txt and flip.txt. python3 Paper2/G62/table.py"""
import re
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
def get(f):
    return {(m, k.strip()): (a, r) for m, k, a, r in re.findall(r"^(net|gp) +(local|copied \d+%) +first sweeps +misses ([\d.]+) .*?readings ([\d.]+)", (H / f).read_text(), re.M)}
a, b = get("main.txt"), get("flip.txt")
L = [r"\begin{tabular}{@{}llrrrr@{}}", r"\toprule", r"& & \multicolumn{2}{c}{Frozen} & \multicolumn{2}{c}{Direction corrected} \\ \cmidrule(lr){3-4}\cmidrule(l){5-6}", r"Search & Threshold & Misses (\%) & Read. & Misses (\%) & Read. \\", r"\midrule"]
for m, n in (("net", "Network"), ("gp", "GP-EI")):
    for k in ("copied 10%", "copied 5%", "copied 2%", "copied 1%", "local"):
        v = a[m, k] + b[m, k]
        L.append(f"{n} & {k.replace('copied ', 'copied, ').replace('%', chr(92) + '%')} & " + " & ".join(f"{float(x):.1f}" for x in v) + r" \\")
    s = [np.load(H.parent / "G63/table.npz")[f"s41_{k}_{m}"][5] for k in ("main", "flip")]
    L.append(f"{n} & local, strict$^*$ & " + " & ".join(f"{100 * v[0]:.1f} & {v[1]:.1f}" for v in s) + r" \\")
    L.append(r"\midrule")
f = [re.findall(r"(best list|fixed search) +misses ([\d.]+) readings ([\d.]+)", (H.parent / f"G63/fresh_{k}.txt").read_text()) for k in "ab"]
for x, y in zip(*f):
    L.append(f"{x[0].capitalize()}$^*$ & local & {float(x[1]):.1f} & {float(x[2]):.1f} & {float(y[1]):.1f} & {float(y[2]):.1f} " + r"\\")
L.append(r"\bottomrule")
(H.parents[1] / "paper/unseen/tab_fresh.tex").write_text("\n".join(L + [r"\end{tabular}"]) + "\n")

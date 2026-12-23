"""Recomputes the numbers quoted in main.tex from the result files, and checks Table I/II wording. Run: python3 paper/label/check_numbers.py"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
BM = H.parents[1] / "BM"
D = pd.read_csv(BM / "E17/results.csv")
b = D[D.setting == "base"].pivot(index="scenario", columns="method")
T = "".join((BM / f"E11/stage2_{x}.txt").read_text() for x in ("dev", "frozen"))
g = lambda p, t=T: [float(x) for x in re.findall(p, t)]  # noqa: E731
e12, gaps, e16 = (BM / "E12/e12.txt").read_text(), (BM / "E16/gaps.txt").read_text(), "".join((BM / f"E16/{x}.txt").read_text() for x in ("dev", "frozen"))
rg = lambda v, d=2: f"{min(v):.{d}f}-{max(v):.{d}f} (n={len(v)})"  # noqa: E731
print("R2", rg(g(r"PRIMARY.*?R2 (\S+)")), "ceiling", rg(g(r"PRIMARY.*?limit (\S+)")), "floor", rg(g(r"PRIMARY.*?set floor (\S+)"), 1))
print("mean R2", np.mean(g(r"PRIMARY.*?R2 (\S+)")), "median", np.median(g(r"PRIMARY.*?R2 (\S+)")))
print("stopped", re.findall(r"same beam (\S+) .*?any sensor (\S+) .*?next sweep (\S+)", T))
for k in ("N-APS", "P-named", "P-skip1"):
    print(k, "size", rg(b["size"][k], 1), "loss", rg(b["loss_db"][k]), "coverage", rg(b["coverage"][k], 3), "below", (b["ratio_hi"][k] < 1).sum())
r = b["size"]["N-APS"] / b["size"]["P-named"]
print("ratio", rg(r, 1), "smallest ratio in any setting", min((lambda d: (d["size"]["N-APS"] / d["size"]["P-named"]).min())(D[D.setting == s].pivot(index="scenario", columns="method")) for s in D.setting.unique()))
print("runner-up gap 64", rg(g(r"64 beams.*?gap median (\S+)", e12)), "between drives within 1 dB", rg(g(r"64 beams.*?another drive ([\d.]+)", e12)))
print("16 beams ceiling", rg(g(r"16 beams.*?ceiling (\S+)", e12)), "floor", rg(g(r"16 beams.*?set floor ([\d.]+)", e12), 1))
print(re.findall(r"start \d: .*", gaps), re.findall(r"pair floor is.*", gaps))
N = re.findall(r"(N-\w+(?:/net)?) ([\d.]+) \(([\d.]+)\)", e16)
fl = g(r"floor for named-beam lists (\S+)", e16)
per = [re.findall(r"N-\w+(?:/net)? ([\d.]+) \(([\d.]+)\)", l) for l in e16.splitlines() if l.startswith("   N-")]
print("named-beam methods at or above floor (coverage any):", all(float(s) >= f for f, p in zip(fl, per) for s, _ in p), len(N), "min size/floor", min(float(s) / f for f, p in zip(fl, per) for s, _ in p))
print("P-cover scenario 5", re.findall(r"scenario 5:.*?P-cover ([\d.]+)", e16, flags=re.S)[0])

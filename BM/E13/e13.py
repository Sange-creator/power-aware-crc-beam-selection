"""E13: gap between best and second-best beam, commercial 5G (Northeastern) and DeepSense. MEASURED. Run: python3 BM/E13/e13.py"""
import sys
from pathlib import Path

import numpy as np

from safe import load

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E11"))
import stage2 as s2  # noqa: E402


def gap(t1, t2):
    return np.where(t1 >= 0, t1, np.minimum(0, t2) - t1)


def line(n, g):
    return f"  {n:22s} n {len(g):6d}  median {np.median(g):5.2f} dB  below 0.25: {(g < .25).mean():.3f}  0.5: {(g < .5).mean():.3f}  1: {(g < 1).mean():.3f}  3: {(g < 3).mean():.3f}"


# toy check: serving s and three others, brute-force gap
r = np.random.default_rng(0).normal(0, 5, (1000, 4))
o = -np.sort(-r[:, 1:], 1)
q = -np.sort(-r, 1)
assert np.allclose(gap(r[:, 0] - o[:, 0], r[:, 0] - o[:, 1]), q[:, 0] - q[:, 1])

L, S = ["E13. MEASURED, descriptive.", "Commercial 5G, SSB beams, downlink"], []
for c, v in load("rsrp_s_b_top_diff.pkl")["Downlink"].items():
    g = np.concatenate([gap(np.array(x["Top_1"], float), np.array(x["Top_2"], float)) for x in v.values()])
    assert (g >= 0).all()
    S.append((g < 1).mean())
    L.append(line(c, g))
L.append(f"  below 1 dB at least 20% in {sum(x >= .2 for x in S)}/6; under 10% in {sum(x < .1 for x in S)}/6")
P = {s: s2.load(s)[1] for s in s2.DEV + s2.FROZEN}
for t in (1, 2, 4, 8):
    L.append(f"DeepSense, {64 // t} beams kept (raw power, noise floor included)")
    for s, p in P.items():
        L.append(line(f"scenario {s}", np.concatenate([np.diff(np.sort(10 * np.log10(p[:, k::t]), 1)[:, -2:], axis=1).ravel() for k in range(t)])))
(HERE / "e13.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))
